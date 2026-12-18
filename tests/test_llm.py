"""llm 配置解析与 HTTP 客户端测试（本地 mock 服务器，不联网）。"""
import json
import os
import sys
import threading
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from fafa import llm  # noqa: E402


@contextmanager
def mock_llm(reply="🐱@垫", status=200):
    state = {"requests": []}

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):  # noqa: N802
            n = int(self.headers.get("Content-Length", 0) or 0)
            raw = self.rfile.read(n).decode("utf-8")
            try:
                body = json.loads(raw)
            except json.JSONDecodeError:
                body = raw
            state["requests"].append({
                "path": self.path,
                "auth": self.headers.get("Authorization"),
                "body": body,
            })
            if status != 200:
                payload = {"error": {"message": "boom"}}
            else:
                payload = {"choices": [{"message": {"role": "assistant", "content": reply}}]}
            data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *args):  # 静音
            pass

    srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    try:
        yield f"http://127.0.0.1:{srv.server_address[1]}/v1", state
    finally:
        srv.shutdown()
        srv.server_close()
        t.join(timeout=2)


def test_resolve_config_precedence(monkeypatch):
    for k in list(os.environ):
        if k.startswith(("FAFA_", "OPENAI_")):
            monkeypatch.delenv(k, raising=False)
    c = llm.resolve_config()
    assert c.base_url == llm.DEFAULT_BASE_URL and c.model == llm.DEFAULT_MODEL and c.api_key == ""

    monkeypatch.setenv("OPENAI_API_KEY", "env-key")
    monkeypatch.setenv("OPENAI_BASE_URL", "https://example.com/v1/")
    monkeypatch.setenv("OPENAI_MODEL", "env-model")
    c = llm.resolve_config()
    assert c.api_key == "env-key" and c.base_url == "https://example.com/v1" and c.model == "env-model"

    monkeypatch.setenv("FAFA_API_KEY", "fafa-key")
    c = llm.resolve_config(model="cli-model")
    assert c.api_key == "fafa-key" and c.model == "cli-model"

    c = llm.resolve_config(provider="ollama")
    assert c.base_url == llm.OLLAMA_BASE_URL and c.api_key  # 本地端点 key 占位，无需真实密钥

    for k in list(os.environ):
        if k.startswith(("FAFA_", "OPENAI_")):
            monkeypatch.delenv(k, raising=False)
    c = llm.resolve_config(provider="ollama")
    assert c.base_url == llm.OLLAMA_BASE_URL and c.api_key == "ollama"
    assert c.model == llm.OLLAMA_MODEL


def test_validate_config_requires_key_for_openai():
    with pytest.raises(llm.LLMError, match="API Key"):
        llm.validate_config(llm.Config(api_key="", base_url="https://api.openai.com/v1"))
    # 本地端点允许空 key
    llm.validate_config(llm.Config(api_key="", base_url="http://127.0.0.1:11434/v1"))
    # 远程兼容端点需要 key
    with pytest.raises(llm.LLMError):
        llm.validate_config(llm.Config(api_key="", base_url="https://api.deepseek.com/v1"))


def test_chat_roundtrip_and_payload():
    with mock_llm("🐱@垫") as (url, state):
        cfg = llm.Config(api_key="sk-test", base_url=url, model="test-model")
        out = llm.chat([{"role": "system", "content": "s"}, {"role": "user", "content": "u"}], cfg)
        assert out == "🐱@垫"
        assert len(state["requests"]) == 1
        req = state["requests"][0]
        assert req["path"] == "/v1/chat/completions"
        assert req["auth"] == "Bearer sk-test"
        assert req["body"]["model"] == "test-model"
        assert req["body"]["messages"][1]["content"] == "u"
        assert req["body"]["stream"] is False


def test_chat_http_error_raises_llm_error():
    with mock_llm("x", status=400) as (url, state):
        cfg = llm.Config(api_key="k", base_url=url, model="m")
        with pytest.raises(llm.LLMError, match="HTTP 400"):
            llm.chat([{"role": "user", "content": "u"}], cfg)
        assert len(state["requests"]) == 1  # 4xx 不重试


def test_chat_retries_5xx_once():
    with mock_llm("x", status=503) as (url, state):
        cfg = llm.Config(api_key="k", base_url=url, model="m")
        # 把退避时间打掉，避免测试变慢
        orig = llm.time.sleep
        llm.time.sleep = lambda s: None
        try:
            with pytest.raises(llm.LLMError, match="HTTP 503"):
                llm.chat([{"role": "user", "content": "u"}], cfg)
        finally:
            llm.time.sleep = orig
        assert len(state["requests"]) == 2  # 5xx 重试一次


def test_chat_empty_content_raises():
    with mock_llm("   ") as (url, _):
        cfg = llm.Config(api_key="k", base_url=url, model="m")
        with pytest.raises(llm.LLMError, match="空内容"):
            llm.chat([{"role": "user", "content": "u"}], cfg)


def test_endpoint_normalization():
    assert llm._endpoint("https://x/v1") == "https://x/v1/chat/completions"
    assert llm._endpoint("https://x/v1/") == "https://x/v1/chat/completions"
    assert llm._endpoint("https://x/v1/chat/completions") == "https://x/v1/chat/completions"