"""CLI 端到端测试：离线命令 + 本地 mock 模型端点（不联网）。"""
import json
import os
import subprocess
import sys
import threading
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _env(extra=None):
    env = {k: v for k, v in os.environ.items() if not k.startswith(("FAFA_", "OPENAI_"))}
    env["PYTHONPATH"] = str(ROOT) + os.pathsep + env.get("PYTHONPATH", "")
    if extra:
        env.update(extra)
    return env


def run_cli(*args, stdin=None, env=None):
    return subprocess.run(
        [sys.executable, "-m", "fafa", *args],
        cwd=str(ROOT), input=stdin, capture_output=True, text=True, env=_env(env), timeout=60,
    )


@contextmanager
def mock_llm(reply="🐱@垫"):
    state = {"requests": []}

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):  # noqa: N802
            n = int(self.headers.get("Content-Length", 0) or 0)
            body = json.loads(self.rfile.read(n).decode("utf-8"))
            state["requests"].append({"path": self.path, "body": body})
            payload = {"choices": [{"message": {"role": "assistant", "content": reply}}]}
            data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *args):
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


# ---------------- 离线命令 ----------------
def test_version_and_help():
    r = run_cli("--version")
    assert r.returncode == 0 and "fafa 2.0.0" in r.stdout and "2.0" in r.stdout
    r = run_cli()
    assert r.returncode == 0 and "encode" in r.stdout and "decode" in r.stdout


def test_demo_offline():
    r = run_cli("demo")
    assert r.returncode == 0
    assert "🐱@垫" in r.stdout and "猫在垫子上。" in r.stdout
    assert "The cat is on the mat." in r.stdout

    r = run_cli("demo", "love", "-l", "en")
    assert r.returncode == 0 and "吾→爱→汝" in r.stdout and "I love you." in r.stdout

    r = run_cli("demo", "--all", "thanks")
    assert r.returncode == 0 and "ありがとう" in r.stdout and "Спасибо" in r.stdout

    r = run_cli("demo", "--json")
    payload = json.loads(r.stdout)
    assert payload[0]["fafa"] == "🐱@垫"

    r = run_cli("demo", "no-such-id")
    assert r.returncode == 1


def test_spec_offline():
    r = run_cli("spec")
    assert r.returncode == 0
    assert "→" in r.stdout and "施向" in r.stdout and "FaFa v2.0" in r.stdout

    r = run_cli("spec", "--v2")
    assert r.returncode == 0 and "↦" in r.stdout and "⟁" in r.stdout


def test_check_offline():
    r = run_cli("check", "🐱@垫")
    assert r.returncode == 0 and "合法 FaFa" in r.stdout and "3 个符号" in r.stdout

    r = run_cli("check", "«OpenAI")
    assert r.returncode == 1 and "不是合法 FaFa" in r.stdout and "配对" in r.stdout

    r = run_cli("check", "--json", "吾→爱→汝")
    data = json.loads(r.stdout)
    assert data["ok"] is True and data["symbols"] == 5

    r = run_cli("check", "-", stdin="𝕱 吾→爱→汝\n")
    assert r.returncode == 0


def test_missing_key_gives_friendly_error():
    r = run_cli("encode", "猫在垫子上。", "--engine", "llm", "--base-url", "https://api.openai.com/v1")
    assert r.returncode == 2
    assert "API Key" in r.stderr


# ---------------- 联网命令（mock 端点） ----------------
def test_encode_via_mock():
    with mock_llm("```\n🐱@垫\n```") as (url, state):
        r = run_cli("encode", "猫在垫子上。", "--engine", "llm", "--base-url", url, "--api-key", "k", "--model", "m")
        assert r.returncode == 0, r.stderr
        assert r.stdout.strip() == "🐱@垫"  # 代码围栏被清理
        req = state["requests"][0]["body"]
        assert req["model"] == "m"
        assert req["messages"][0]["role"] == "system" and "FaFa 编译器" in req["messages"][0]["content"]
        assert req["messages"][1]["content"] == "猫在垫子上。"


def test_decode_via_mock_with_lang():
    with mock_llm("The cat is on the mat.") as (url, state):
        r = run_cli("decode", "🐱@垫", "-l", "en", "--engine", "llm", "--base-url", url, "--api-key", "k")
        assert r.returncode == 0, r.stderr
        assert r.stdout.strip() == "The cat is on the mat."
        sysmsg = state["requests"][0]["body"]["messages"][0]["content"]
        assert "English" in sysmsg and "FaFa 译码器" in sysmsg


def test_decode_bare_and_probe_strip_spec():
    with mock_llm("猫在垫子上。") as (url, state):
        r = run_cli("probe", "🐱@垫", "--base-url", url, "--api-key", "k")
        assert r.returncode == 0 and r.stdout.strip() == "猫在垫子上。"
        msgs = state["requests"][0]["body"]["messages"]
        assert len(msgs) == 1 and msgs[0]["role"] == "user"
        assert "三书" not in msgs[0]["content"] and "算符" not in msgs[0]["content"]

        r = run_cli("decode", "🐱@垫", "--bare", "--engine", "llm", "--base-url", url, "--api-key", "k")
        assert r.returncode == 0
        msgs2 = state["requests"][1]["body"]["messages"]
        assert len(msgs2) == 1


def test_auto_via_mock():
    with mock_llm("猫在垫子上。") as (url, state):
        r = run_cli("auto", "🐱@垫", "--engine", "llm", "--base-url", url, "--api-key", "k")
        assert r.returncode == 0 and r.stdout.strip() == "猫在垫子上。"
    with mock_llm("🐱@垫") as (url, state):
        r = run_cli("auto", "猫在垫子上。", "--engine", "llm", "--base-url", url, "--api-key", "k")
        assert r.returncode == 0 and r.stdout.strip() == "🐱@垫"


def test_encode_reads_stdin():
    with mock_llm("🐱@垫") as (url, state):
        r = run_cli("encode", "-", "--engine", "llm", "--base-url", url, "--api-key", "k", stdin="猫在垫子上。\n")
        assert r.returncode == 0 and r.stdout.strip() == "🐱@垫"
        assert state["requests"][0]["body"]["messages"][1]["content"] == "猫在垫子上。"

# ---------------- v2：规则引擎离线端到端 ----------------
def test_rule_engine_cli_no_key_needed():
    r = run_cli("encode", "猫在垫子上。")
    assert r.returncode == 0 and r.stdout.strip() == "🐱@垫"
    r = run_cli("encode", "猫在垫子上。", "--script", "v2")
    assert r.returncode == 0 and r.stdout.strip() == "貓@氈"
    r = run_cli("decode", "貓@氈", "-l", "en")
    assert r.returncode == 0 and r.stdout.strip() == "The cat is on the mat."
    r = run_cli("decode", "🐱@垫", "-l", "zh")
    assert r.returncode == 0 and "猫在垫子上" in r.stdout


def test_rule_engine_langs_offline():
    cases = [
        ("zh", "我爱你。"), ("en", "I love you."), ("fr", "Je t'aime."),
        ("de", "Ich liebe dich."), ("es", "Te amo."), ("ru", "Я тебя люблю."),
        ("ar", "أحبك."), ("ja", "愛してる。"), ("ko", "사랑해."),
    ]
    for lang, text in cases:
        r = run_cli("encode", text, "-l", lang)
        assert r.returncode == 0, (lang, r.stderr)
        assert r.stdout.strip() == "吾→爱→汝", (lang, r.stdout)
        d = run_cli("decode", "吾→爱→汝", "-l", lang)
        assert d.returncode == 0 and d.stdout.strip(), (lang, d.stderr)


def test_rule_engine_auto_offline():
    r = run_cli("auto", "🐱@垫", "-l", "en")
    assert r.returncode == 0 and r.stdout.strip() == "The cat is on the mat."
    r = run_cli("auto", "The cat is on the mat.")
    assert r.returncode == 0 and r.stdout.strip() == "🐱@垫"
    r = run_cli("auto", "今天天气很好。")
    assert r.returncode == 0 and r.stdout.strip()  # 不崩溃，未知词以 «…» 保留


def test_seal_unseal_cli():
    r = run_cli("seal", "吾→爱→汝")
    assert r.returncode == 0 and r.stdout.strip() == "卬↦慕↦爾"
    r = run_cli("seal", "吾→爱→汝", "--sigil")
    assert r.returncode == 0 and r.stdout.strip() == "⟁卬↦慕↦爾"
    r = run_cli("unseal", "卬↦慕↦爾")
    assert r.returncode == 0 and r.stdout.strip() == "吾→爱→汝"
    # check 接受 v2
    r = run_cli("check", "⟁卬↦慕↦爾")
    assert r.returncode == 0 and "合法 FaFa" in r.stdout


def test_decode_mixed_v1_v2_offline():
    fa = "今15@会议室 吾等→议«新项目»:进度"
    v2 = run_cli("seal", fa).stdout.strip()
    assert "⟪新企劃⟫" in v2
    r = run_cli("decode", v2, "-l", "zh")
    assert r.returncode == 0 and "新项目" in r.stdout and "会议室" in r.stdout
