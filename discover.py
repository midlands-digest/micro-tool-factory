"""Step 1: find recurring problems people ask about, score them, write data/candidates.json.

Uses free public APIs only (Hacker News search, Stack Exchange). Reddit needs OAuth credentials and
acceptance of its API terms, so it is left out of this starter on purpose.

Setup: pip install requests anthropic     Env: ANTHROPIC_API_KEY, MODEL (optional)
"""
import json, os, pathlib, requests, anthropic

ROOT = pathlib.Path(__file__).resolve().parent.parent
MODEL = os.environ.get("MODEL", "claude-sonnet-5-5")
client = anthropic.Anthropic()
PHRASES = ["is there a tool that", "is there an app that", "is there a website that", "i wish there was a calculator",
           "is there a free tool to", "how do i convert", "template generator for"]

def hacker_news():
    out = []
    for q in PHRASES:
        r = requests.get("https://hn.algolia.com/api/v1/search", params={"query": q, "tags": "ask_hn", "hitsPerPage": 15}, timeout=30)
        out += [{"source": "Hacker News", "text": h.get("title", ""), "url": f"https://news.ycombinator.com/item?id={h['objectID']}"} for h in r.json().get("hits", [])]
    return out

def stack_exchange():
    out = []
    for site in ["superuser", "money", "diy", "travel", "outdoors"]:
        r = requests.get("https://api.stackexchange.com/2.3/questions", params={"site": site, "order": "desc", "sort": "votes", "pagesize": 20, "filter": "default"}, timeout=30)
        out += [{"source": f"StackExchange/{site}", "text": q["title"], "url": q["link"]} for q in r.json().get("items", [])]
    return out

PROMPT = """You screen ideas for small single-purpose web tools (a calculator, checker, converter, generator, tracker).
From these posts, pick up to 8 that show a REAL recurring need a one-page tool could solve. For each return JSON:
{"problem": str, "audience": str, "tool_idea": str, "buildable_as_single_page": bool, "demand_1to5": int, "competition_1to5": int (5 = crowded),
 "needs_human_review": bool (true for medical, legal, tax, financial or safety topics), "evidence_urls": [str]}
Skip anything that needs accounts, live data feeds, or professional advice. Return only a JSON list.
Posts:
%s"""

def main():
    posts = hacker_news() + stack_exchange()
    text = "\n".join(f"- {p['text']} ({p['url']})" for p in posts[:150])
    msg = client.messages.create(model=MODEL, max_tokens=8000, messages=[{"role": "user", "content": PROMPT % text}])
    raw = "".join(b.text for b in msg.content if b.type == "text").strip().removeprefix("```json").removesuffix("```").strip()
    ideas = json.loads(raw)
    for i in ideas: i["score"] = i["demand_1to5"] * 2 - i["competition_1to5"] + (2 if i["buildable_as_single_page"] else -5)
    ideas.sort(key=lambda i: -i["score"])
    (ROOT / "data").mkdir(exist_ok=True)
    (ROOT / "data" / "candidates.json").write_text(json.dumps(ideas, indent=2))
    print(f"wrote {len(ideas)} candidates. Edit data/approved.json to build any of them.")

if __name__ == "__main__":
    main()
