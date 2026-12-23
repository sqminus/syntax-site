import json
import sys
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

origin, directory = sys.argv[1:]
output = Path(directory)
copy = {
    "en": ("/", "Syntax — A plain-text workout log", "A plain-text workout log.",
           "FAQ — Syntax", "Frequently asked questions"),
    "zh": ("/zh/", "Syntax — 纯文本训练日志", "一份纯文本的训练日志。",
           "常见问题 — Syntax", "常见问题"),
}
nav = ["ai-coach", "plain-text-fitness", "build", "compare", "faq", "support"]


def journey(browser, lang, mobile, result):
    prefix, title, heading, faq, question = copy[lang]
    other = "zh" if lang == "en" else "en"
    page = browser.new_page(viewport=result["viewport"], reduced_motion="reduce")
    page.set_default_timeout(6000)
    # Keep third-party font availability out of local verification.
    page.route("https://fonts.googleapis.com/**", lambda route: route.fulfill(
        status=200, content_type="text/css", body=""))
    errors = result["errors"]
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)

    def check(response, path, title, heading):
        result["pages"].append([response.url, response.status])
        if response.status != 200 or response.url != origin + path:
            raise RuntimeError(result["pages"])
        expect(page).to_have_title(title)
        expect(page.locator("h1")).to_have_text(heading)

    def follow(selector):
        if mobile:
            page.locator("#nav-burger").click()
            expect(page.locator("#nav-burger")).to_have_attribute("aria-expanded", "true")
        with page.expect_response(lambda r: r.request.is_navigation_request()) as response:
            page.locator(selector).click()
        return response.value

    try:
        check(page.goto(origin + prefix), prefix, title, heading)
        for slug in nav:
            expect(page.locator(f'#nav-links a[href="{slug}.html"]')).to_have_count(1)
        check(follow('#nav-links a[href="faq.html"]'), prefix + "faq.html", faq, question)
        page.locator("#pro summary").click()
        answer = page.locator("#pro .answer")
        expect(answer).to_be_visible()
        for price in ["$1.99", "$9.99", "$19.99"]:
            expect(answer).to_contain_text(price)
        answer.scroll_into_view_if_needed()
        page.screenshot(path=output / result["screenshot"])
        check(follow(".nav-lang" if mobile else ".lang-switch"),
              copy[other][0] + "faq.html", *copy[other][3:])
        page.wait_for_load_state()
        if errors:
            raise RuntimeError(errors)
    finally:
        page.close()


results = []
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    for size, width, height in [("desktop", 1440, 900), ("mobile", 390, 844)]:
        for lang in copy:
            result = dict(viewport=dict(width=width, height=height), pages=[], errors=[],
                          screenshot=f"{lang}-{size}.png")
            results.append(result)
            try:
                journey(browser, lang, size == "mobile", result)
            except Exception as error:
                result["errors"].append(str(error))
            print(lang, size, result["errors"] or "PASS")
    browser.close()
(output / "summary.json").write_text(json.dumps(results, indent=2) + "\n")
sys.exit(int(any(item["errors"] for item in results)))
