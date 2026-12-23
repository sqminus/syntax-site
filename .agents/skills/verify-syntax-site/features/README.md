# Journey coverage

- [Bilingual site](site.md) covers Chromium assertions and manual navigation checks.
- [App handoffs](handoffs.md) covers standalone endpoints and failure paths.

Drive runs the core journey at 1440×900 and 390×844 from each language.
CI explores navigation with Bombadil. The static gate checks all HTML links,
fragments, JSON-LD, sitemap entries, asset references and APK versions.
Use the printed preview origin for manual checks before cleanup.
