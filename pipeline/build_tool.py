"""Step 2: build one approved candidate into a single-page, phone-installable tool under tools/<slug>/.

Usage: python pipeline/build_tool.py <index in candidates.json>
Setup: pip install anthropic     Env: ANTHROPIC_API_KEY, MODEL (optional)
Nothing is published until you review tools/<slug>/index.html and deploy it.
"""
import json, os, re, sys, shutil, pathlib, anthropic

ROOT = pathlib.Path(__file__).resolve().parent.parent
MODEL = os.environ.get("MODEL", "claude-sonnet-5-5")
client = anthropic.Anthropic()

PROMPT = """Build ONE self-contained index.html (inline CSS and JS, no external libraries, no network calls) for this tool.
Problem: %(problem)s
Audience: %(audience)s
Tool idea: %(tool_idea)s
Requirements: works offline, mobile-first, large tap targets, clear labels, sensible defaults, input validation, light and dark mode.
Include <link rel="manifest" href="manifest.webmanifest"> in the head and register sw.js at the end of the body.
%(extra)s
Return only the HTML."""

def main():
    idx = int(sys.argv[1])
    c = json.loads((ROOT / "data" / "candidates.json").read_text())[idx]
    extra = "This topic can affect health, money, legal or safety decisions: add a visible plain-language notice that results are estimates, not professional advice." if c.get("needs_human_review") else ""
    msg = client.messages.create(model=MODEL, max_tokens=16000, thinking={"type": "disabled"}, messages=[{"role": "user", "content": PROMPT % {**c, "extra": extra}}])
    html = "".join(b.text for b in msg.content if b.type == "text").strip().removeprefix("```html").removesuffix("```").strip()
            if "<html" not in html.lower(): sys.exit("Model returned no HTML (stop_reason=%s). Nothing was built." % msg.stop_reason)
    slug = re.sub(r"[^a-z0-9]+", "-", c["tool_idea"].lower())[:40].strip("-")
    out = ROOT / "tools" / slug
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(html)
    name = (re.search(r"<title>(.*?)</title>", html, re.S) or [None, c["tool_idea"][:40]])[1].strip().replace('"', "")[:40]
    manifest = (ROOT / "template" / "manifest.webmanifest").read_text().replace("TOOL_NAME", name)
    (out / "manifest.webmanifest").write_text(manifest)
    shutil.copy(ROOT / "template" / "sw.js", out / "sw.js")
    (out / "icons").mkdir(exist_ok=True); [shutil.copy(next(q for q in (ROOT / "template" / "icons" / n, ROOT / n) if q.exists()), out / "icons") for n in ("icon-192.png", "icon-512.png")]
    print(f"built tools/{slug}/  <- open index.html, test it by hand, then deploy")

if __name__ == "__main__":
    main()
