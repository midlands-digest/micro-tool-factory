# Micro-tool factory

Weekly: find recurring "is there a tool for this?" problems, score them, build the best into a small installable tool.

1. `python pipeline/discover.py` writes `data/candidates.json`, ranked best first (also runs weekly via GitHub Actions).
2. You read the top few and pick one. Items marked `needs_human_review` (health, money, legal, safety) need extra care.
3. `python pipeline/build_tool.py 0` builds candidate 0 into `tools/<slug>/` (index.html, manifest, service worker, icons).
4. Open it, test it by hand, then deploy the folder to free static hosting (Cloudflare Pages). One folder per tool.
5. Before building, spend five minutes checking Google search results for the tool's keywords. If the first page is full of strong tools, skip it.

Notes: the discovery step uses Hacker News and Stack Exchange public APIs. Reddit needs credentials and acceptance of its API terms, so add it only if you register an app. Starter code is syntax-checked but has not been run against the live APIs.
