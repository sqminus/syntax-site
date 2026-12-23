# Bilingual site

Drive starts at / and /zh/. Check localized titles and headings, the six
primary destinations and the mobile menu's expanded state. Follow FAQ, open
#pro, check monthly, annual and lifetime amounts and capture the disclosure.
Use the visible language control to reach the other FAQ with a localized
title and heading. Every navigation must return 200 without console errors.

Manual extensions for both languages

- Follow Download to #download. The free client section links to faq.html#pro.
  Confirm that the upgrade is optional and the three billing periods match.
- Open the mobile menu, press Escape and check that aria-expanded resets.
- Visit ai-coach.html, plain-text-fitness.html, build.html, compare.html,
  support.html and faq.html from primary navigation. Check privacy.html and
  terms.html from the footer and why-no-ai-chat.html from the sitemap.
  Switch languages twice on each page and keep the same filename.
- On AI Coach follow both raw skill links. Expect Markdown from
  /skill/SKILL.md and /skill/import-export/SKILL.md.
- Check robots.txt points to the production sitemap. A nonexistent local
  path should return HTTP 404. No custom 404 page is shipped.
