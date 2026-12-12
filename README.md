# Riemann Lab

Armenian-language experiments for the Riemann hypothesis: prime counts and logarithmic integral, the conditional error bound, ζ zeros, and an explorer for Lean source. Numerical experiments and news do not establish a proof. The source repository and Clay Mathematics Institute are linked in the app.

- **Publish:** Settings → Pages → Build and deployment → Source → GitHub Actions. Run **Riemann Lab news and Pages** from Actions if no publish is already running.
- **Schedule:** 13:03 UTC every day (17:03 in Yerevan). GitHub can queue scheduled jobs.
- **News:** `update_news.py` collects matching entries from public Nature, Terence Tao, Mathlib and arXiv feeds. Clay and Andrew Sutherland are linked for reference. Feed failures are logged and shown separately from successful feeds; old articles are preserved.
- **Editing:** Visitors can use the experiments but cannot change the published site. Update source in `main` using the repository owner's GitHub account. The scheduled workflow may update only `site/news.json`.
- **Local preview:** `python -m http.server 8000 --directory site`. Serve from HTTP rather than opening the HTML as a local file.
- **Lean verification:** The archive contains no independent local verification log. The app links to the upstream workflow results.
