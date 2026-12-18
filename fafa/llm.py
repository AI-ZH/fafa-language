"""极简 LLM 客户端：任何 OpenAI 兼容的 /chat/completions 端点都能用。

只依赖标准库。支持：
  OpenAI / DeepSeek / 通义千问(DashScope) / Kimi / 智谱 / 硅基流动 / OpenRouter /
  Ollama / LM Studio / vLLM ……

配置优先级（高 → 低）：显式参数 > FAFA_* 环境变量 > OPENAI_* 环境变量 > 默认值
环境变量：
  FAFA_API_KEY / OPENAI_API_KEY      密钥
  FAFA_BASE_URL / OPENAI_BASE_URL    端点（默认 https://api.openai.com/v1）
  FAFA_MODEL / OPENAI_MODEL          模型（默认 gpt-4o-mini）
  FAFA_PROVIDER                      ollama 时自动切到本地端点
"""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any, Dict, List, Optional
from urllib.parse import urlparse

DEFAULT_BASE_URL = "https://api.openai.com/v1"
DEFAULT_MODEL = "gpt-4o-mini"
OLLAMA_BASE_URL = "http://localhost:11434/v1"
OLLAMA_MODEL = "qwen2.5:7b"


class LLMError(RuntimeError):
    """模型调用失败（网络、鉴权、响应格式等）。"""


@dataclass
class Config:
    api_key: str = ""
    base_url: str = DEFAULT_BASE_URL
    model: str = DEFAULT_MODEL
    timeout: float = 120.0
    temperature: float = 0.2

    def with_overrides(self, **kw: Any) -> "Config":
        data = dict(self.__dict__)
        for k, v in kw.items():
            if v is not None:
                data[k] = v
        return Config(**data)


def resolve_config(
    api_key: Optional[str] = None,
    base_url: Optional[str] = None,
    model: Optional[str] = None,
    temperature: Optional[float] = None,
    timeout: Optional[float] = None,
    provider: Optional[str] = None,
) -> Config:
    """按「显式参数 > FAFA_* > OPENAI_* > 默认」组装配置。"""
    prov = (provider or os.environ.get("FAFA_PROVIDER") or "").strip().lower()

    env_key = os.environ.get("FAFA_API_KEY") or os.environ.get("OPENAI_API_KEY") or ""
    env_url = os.environ.get("FAFA_BASE_URL") or os.environ.get("OPENAI_BASE_URL") or ""
    env_model = os.environ.get("FAFA_MODEL") or os.environ.get("OPENAI_MODEL") or ""

    if prov == "ollama":
        # 显式选择本地 Ollama 时只认 FAFA_* 覆盖，不受 OPENAI_* 影响
        url = os.environ.get("FAFA_BASE_URL") or OLLAMA_BASE_URL
        key = os.environ.get("FAFA_API_KEY") or "ollama"
        mdl = os.environ.get("FAFA_MODEL") or OLLAMA_MODEL
    else:
        url = env_url or DEFAULT_BASE_URL
        key = env_key
        mdl = env_model or DEFAULT_MODEL

    cfg = Config(
        api_key=api_key if api_key is not None else key,
        base_url=(base_url if base_url is not None else url).rstrip("/"),
        model=model if model is not None else mdl,
        timeout=timeout if timeout is not None else 120.0,
        temperature=temperature if temperature is not None else 0.2,
    )
    return cfg


def _endpoint(base_url: str) -> str:
    base = base_url.rstrip("/")
    if base.endswith("/chat/completions"):
        return base
    return base + "/chat/completions"


def _host(base_url: str) -> str:
    try:
        return (urlparse(base_url).hostname or "").lower()
    except ValueError:
        return ""


def validate_config(cfg: Config) -> None:
    """在发请求前给出人话错误提示。本地端点允许空 key，官方端点必须带 key。"""
    host = _host(cfg.base_url)
    local = host in ("localhost", "127.0.0.1", "::1", "0.0.0.0") or host.startswith("192.168.") or host.endswith(".local")
    official = host in ("api.openai.com",)
    if official and not cfg.api_key:
        raise LLMError(
            "未检测到 API Key。\n"
            "  1) 设置环境变量：export FAFA_API_KEY=sk-...（或 OPENAI_API_KEY）\n"
            "  2) 或使用 --api-key 参数\n"
            "  3) 或指向任意 OpenAI 兼容端点：--base-url <URL>（本地 Ollama 可用 --provider ollama）\n"
            "  4) 不联网体验：fafa demo / fafa spec / fafa check"
        )
    if not local and not cfg.api_key and not official:
        raise LLMError(
            f"访问 {cfg.base_url} 需要 API Key：请设置 FAFA_API_KEY 或传 --api-key。\n"
            "（若是本地 / 内网端点，可省略 Key 并通过 --base-url 指向 localhost / 192.168.x.x）"
        )


def _post_json(url: str, payload: Dict[str, Any], headers: Dict[str, str], timeout: float) -> Dict[str, Any]:
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:  # 带上服务端错误说明
        detail = ""
        try:
            detail = e.read().decode("utf-8", errors="replace")[:500]
        except Exception:  # pragma: no cover
            pass
        raise LLMError(f"HTTP {e.code} {e.reason}: {detail}".strip()) from None
    except urllib.error.URLError as e:
        raise LLMError(f"网络错误：{e.reason}") from None
    except TimeoutError:
        raise LLMError(f"请求超时（{timeout:.0f}s）") from None
    try:
        return json.loads(body)
    except json.JSONDecodeError as e:
        raise LLMError(f"响应不是合法 JSON：{body[:300]}") from None


def _extract_content(data: Dict[str, Any]) -> str:
    try:
        msg = data["choices"][0]["message"]
    except (KeyError, IndexError, TypeError):
        raise LLMError(f"响应结构异常：{json.dumps(data, ensure_ascii=False)[:300]}") from None
    content = msg.get("content")
    if isinstance(content, list):  # 少数端点返回分段数组
        content = "".join(part.get("text", "") for part in content if isinstance(part, dict))
    if not isinstance(content, str) or not content.strip():
        raise LLMError("模型返回了空内容")
    return content.strip()


def chat(messages: List[Dict[str, str]], cfg: Config, temperature: Optional[float] = None) -> str:
    """调用 /chat/completions，返回助手文本。对 429 / 5xx 自动重试一次。"""
    validate_config(cfg)
    url = _endpoint(cfg.base_url)
    payload: Dict[str, Any] = {
        "model": cfg.model,
        "messages": messages,
        "temperature": cfg.temperature if temperature is None else temperature,
        "stream": False,
    }
    headers = {"Content-Type": "application/json", "Accept": "application/json"}
    if cfg.api_key:
        headers["Authorization"] = f"Bearer {cfg.api_key}"

    last_err: Optional[LLMError] = None
    for attempt in range(2):
        try:
            data = _post_json(url, payload, headers, cfg.timeout)
            return _extract_content(data)
        except LLMError as e:
            last_err = e
            msg = str(e)
            retryable = msg.startswith("HTTP 429") or any(
                msg.startswith(f"HTTP {code}") for code in (500, 502, 503, 504)
            ) or msg.startswith("网络错误") or msg.startswith("请求超时")
            if attempt == 0 and retryable:
                time.sleep(1.5)
                continue
            raise
    raise last_err or LLMError("未知错误")  # pragma: no cover