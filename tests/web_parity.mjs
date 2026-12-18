// 网页版 JS 引擎与 Python 规则引擎的逐条一致性校验（由 tests/test_web.py 调用）
import fs from "node:fs";
import path from "node:path";
import process from "node:process";

const args = process.argv.slice(2);
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const htmlPath = args[0] || path.join(root, "docs", "index.html");
const fixturePath = args[1];
if (!fixturePath) { console.error("usage: node tests/web_parity.mjs <fixture.json> [html]"); process.exit(2); }

const html = fs.readFileSync(htmlPath, "utf8");
const m = html.match(/<script>([\s\S]*)<\/script>\s*<\/body>/);
if (!m) { console.error("script block not found in " + htmlPath); process.exit(2); }
const module = { exports: {} };
new Function("module", "exports", m[1])(module, module.exports);
const api = module.exports;

const fx = JSON.parse(fs.readFileSync(fixturePath, "utf8"));
let bad = 0, total = 0;
function check(kind, got, want, ctx) {
  total++;
  if (got !== want) {
    bad++;
    if (bad <= 30) console.error(`MISMATCH ${kind} ${ctx}\n  py : ${JSON.stringify(want)}\n  js : ${JSON.stringify(got)}`);
  }
}
for (const [text, lang, want] of fx.encode) check("encode", api.encode(text, lang), want, `[${lang}] ${JSON.stringify(text)}`);
for (const [fa, lang, want] of fx.decode) check("decode", api.decode(fa, lang), want, `[${lang}] ${JSON.stringify(fa)}`);
for (const [text, want] of fx.seal) check("seal", api.seal(text), want, JSON.stringify(text));
for (const [text, want] of fx.unseal) check("unseal", api.unseal(text), want, JSON.stringify(text));
for (const [text, want] of fx.looks) check("looksLikeFafa", api.looksLikeFafa(text), want, JSON.stringify(text));
console.log(`parity: ${total - bad}/${total} ok`);
process.exit(bad ? 1 : 0);
