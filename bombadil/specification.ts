import { always } from "@antithesishq/bombadil";
import { extract } from "@antithesishq/bombadil/browser";

// Generate interactions and check HTTP errors, exceptions and promise rejections.
export * from "@antithesishq/bombadil/browser/defaults";

const page = extract(({ document, window }) => {
  const { pathname, origin } = window.location;
  // Raw skill downloads and the app handoff pages have no marketing navigation.
  if (document.readyState === "loading" || pathname.startsWith("/skill/") ||
      pathname.startsWith("/share/") || pathname.startsWith("/strava/")) {
    return null;
  }
  const path = pathname.replace(/\/$/, "/index.html");
  const zh = path.startsWith("/zh/");
  const mirror = zh ? path.slice(3) : "/zh" + path;
  const switches = [".lang-switch", ".nav-lang"].map(selector =>
    document.querySelector<HTMLAnchorElement>(selector));
  return {
    valid: document.title.includes("Syntax") && !!document.querySelector("h1") &&
      document.documentElement.lang === (zh ? "zh-CN" : "en"),
    parity: switches.every(link => link !== null && link.origin === origin &&
      link.pathname === mirror && link.hreflang === (zh ? "en" : "zh")),
    faq: !path.endsWith("/faq.html") || !!document.querySelector("details#pro summary"),
  };
});

export const localizedPage = always(() => page.current?.valid ?? true);
export const equivalentLanguageLinks = always(() => page.current?.parity ?? true);
export const proDisclosure = always(() => page.current?.faq ?? true);
