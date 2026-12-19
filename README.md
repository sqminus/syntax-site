# syntax.fitness

Marketing site for **Syntax**: a fast workout logger for iOS, iPadOS and Android, built on an open-source Rust core. The core app is free; `Syntax Pro` is an optional paid upgrade. Every workout is saved as plain Markdown, so you can bring your own AI agent (Claude, ChatGPT, Codex, Cursor or any MCP client) as your coach.

Live at [syntax.fitness](https://syntax.fitness) (GitHub Pages).

## Structure

| Path | Purpose |
|---|---|
| `index.html`, `zh/index.html` | Home (English / 简体中文): hero + three quiet acts. No engineering jargon here; technical detail lives on the For Developers pages |
| `ai-coach.html` | For Developers · Bring Your Own AI Agent: vault, `syntax` CLI, `syntax mcp`, App Intents |
| `plain-text-fitness.html` | For Developers · The Markdown vault contract |
| `why-no-ai-chat.html` | Launch essay: why the in-app AI chat was removed in v2. Linked from the home page founder note and `plain-text-fitness.html#why` |
| `compare.html` | Syntax vs Strong, Hevy, Liftin', Fitbod, Notes |
| `faq.html` | FAQ with `FAQPage` JSON-LD |
| `support.html`, `privacy.html`, `terms.html` | Support and legal pages |
| `style.css` | Design tokens and components: Mono Light/Dark, Warm Paper, High Contrast |
| `site.js` | Theme cycle (auto → light → dark → paper → high-contrast), theme-aware images (`img.theme-shot` with `data-light` / `data-dark`, used for screenshots and the bionic-arm emblem) |
| `images/` | Da Vinci bionic-arm emblem (`davinci-bionic-arm-{light,dark}.png`, 760px; `syntax-bionic-arm-mark.svg`), favicons, optimized app screenshots, `og-image.png` |
| `sitemap.xml`, `robots.txt` | SEO |

Every page has an English version at the root and a Chinese version in `zh/` with the same filename. Both are linked with `hreflang` alternates.

## Do not modify

These files back app deep links, OAuth and the custom domain:

- `CNAME`, `.nojekyll`, `robots.txt`
- `.well-known/apple-app-site-association`, `.well-known/assetlinks.json`
- `strava/callback/index.html`, `share/index.html`

## Local preview

```sh
python3 -m http.server 8000
# open http://localhost:8000
```

## Brand emblem

The bionic-arm PNGs sit on a paper background. Always render them with the `.emblem` class: `mix-blend-mode: multiply` (light) or `screen` (dark), `filter: contrast(1.1)`, and a radial edge mask, so no square edge shows. The parent must not be an isolated group with a transparent background, or the blend has nothing to blend against.

## Screenshots

App screenshots come from `syntax-marketing-assets/snapshots`. They are resized with `sips --resampleWidth 720` (iPhone) or `1200` (iPad) before being committed.

## License

Site content © 2026 Syntax.

The Markdown file format, the shared Rust engine ([`syntax-workout-sdk`](https://github.com/sqminus/syntax-workout-sdk)), the `syntax` CLI, `syntax mcp`, and the agent skill files are open source under `MIT OR Apache-2.0`. The official iOS and Android apps run on that same Rust core. The core app is free (no account, no ads), and `Syntax Pro` is an optional in-app purchase ($1.99/month, $9.99/year, or $19.99 lifetime; same in GBP). The mobile app repository itself is private. The Syntax name, wordmark, bionic-arm emblem, and app icons are trademarks.
