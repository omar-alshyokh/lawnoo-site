# lawnoo.com

The Lawnoo website in English and Arabic: home, Plus, privacy, terms, delete account and support.

- Pages live in `src/en` and `src/ar`. Run `python3 build.py` to wrap them with the shared header and footer into `public/`.
- `python3 build.py serve` builds and serves on http://localhost:8000 with clean URLs.
- `public/` is what gets hosted. It is committed, so hosting needs no build step.
- The Delete account and Support forms post to lawnoo-api `POST /v1/requests` (dev API everywhere except lawnoo.com and www). On any failure they show a mailto link.
- Store links: set `APP_STORE_URL` and `GOOGLE_PLAY_URL` in `build.py` once the app is live.

The old `index.html`, `privacy.html`, `terms.html` and `style.css` at the top still serve omaralshyokh.com/lawnoo-site until the app links move to lawnoo.com. Remove them after that.
