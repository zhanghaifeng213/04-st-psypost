"""Capture head metadata, html/body attributes, header nav and footer markup."""

import asyncio
import json
from pathlib import Path

from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "docs" / "research" / "psypost"

UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)

PROBE = """
() => {
  const out = {};
  out.title = document.title;
  out.htmlAttrs = {};
  for (const a of document.documentElement.attributes) out.htmlAttrs[a.name] = a.value;
  out.bodyAttrs = {};
  for (const a of document.body.attributes) out.bodyAttrs[a.name] = a.value;
  out.head = Array.from(document.head.children).map((el) => {
    const tag = el.tagName.toLowerCase();
    if (tag === 'script' || tag === 'style') return { tag, src: el.getAttribute('src') };
    const attrs = {};
    for (const a of el.attributes) attrs[a.name] = a.value;
    return { tag, attrs, text: (el.textContent || '').trim().slice(0, 200) };
  });
  out.nav = Array.from(document.querySelectorAll('.jeg_main_menu > li')).map((li) => {
    const a = li.querySelector('a');
    return {
      text: a.textContent.trim(),
      href: a.getAttribute('href'),
      aria: a.getAttribute('aria-label'),
      liClass: li.className,
      aClass: a.className,
      hasSub: !!li.querySelector('ul'),
    };
  });
  out.headerButtons = Array.from(document.querySelectorAll('.jeg_button_1 a, .jeg_button_2 a')).map((a) => ({
    text: a.textContent.trim(),
    href: a.getAttribute('href'),
    target: a.getAttribute('target'),
    rel: a.getAttribute('rel'),
    html: a.outerHTML,
    parentClass: a.parentElement.className,
  }));
  out.logo = (() => {
    const a = document.querySelector('.jeg_logo .site-title a');
    return a ? { text: a.textContent.trim(), href: a.getAttribute('href'), aria: a.getAttribute('aria-label'), html: a.outerHTML } : null;
  })();
  out.searchToggle = (() => {
    const a = document.querySelector('.jeg_search_toggle');
    return a ? { html: a.outerHTML, aria: a.getAttribute('aria-label') } : null;
  })();
  out.searchForm = (() => {
    const f = document.querySelector('.jeg_search_form');
    return f ? { html: f.outerHTML, action: f.getAttribute('action'), method: f.getAttribute('method') } : null;
  })();
  out.about = (() => {
    const el = document.querySelector('.jeg_about');
    return el ? el.innerHTML : null;
  })();
  out.footerColumns = Array.from(document.querySelectorAll('.jeg_footer_primary .footer_column')).map((col) => ({
    cls: col.className,
    html: col.innerHTML.trim().slice(0, 4000),
  }));
  out.footerSecondary = (() => {
    const el = document.querySelector('.jeg_footer_secondary');
    return el ? el.innerHTML.trim().slice(0, 6000) : null;
  })();
  out.footerSocials = Array.from(document.querySelectorAll('.jeg_social_icon_block a')).map((a) => ({
    cls: a.className,
    href: a.getAttribute('href'),
    target: a.getAttribute('target'),
    rel: a.getAttribute('rel'),
    aria: a.getAttribute('aria-label'),
  }));
  out.mainMenuHtml = (() => {
    const el = document.querySelector('.jeg_main_menu');
    return el ? el.outerHTML.slice(0, 3000) : null;
  })();
  out.mobileToggleHtml = (() => {
    const el = document.querySelector('.jeg_mobile_toggle');
    return el ? el.outerHTML : null;
  })();
  out.mobileSearchHtml = (() => {
    const el = document.querySelector('.jeg_navbar_mobile .jeg_search_wrapper');
    return el ? el.outerHTML.slice(0, 2500) : null;
  })();
  return out;
}
"""


async def main():
    def safe(v):
        return str(v).encode("ascii", "backslashreplace").decode("ascii")

    async with async_playwright() as p:
        browser = await p.chromium.launch(channel="chrome", headless=True)
        ctx = await browser.new_context(viewport={"width": 1440, "height": 900}, user_agent=UA)
        page = await ctx.new_page()
        await page.goto("https://www.psypost.org/", wait_until="domcontentloaded", timeout=60000)
        for _ in range(40):
            t = await page.title()
            if t and "just a moment" not in t.lower():
                break
            await page.wait_for_timeout(1500)
        await page.wait_for_timeout(2500)
        data = await page.evaluate(PROBE)
        (RES / "head-footer.json").write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")

        print("title:", safe(data["title"]))
        print("htmlAttrs:", safe(json.dumps(data["htmlAttrs"], ensure_ascii=False)))
        print("bodyAttrs:", safe(json.dumps(data["bodyAttrs"], ensure_ascii=False)))
        print("--- head ---")
        for el in data["head"]:
            print("  ", safe(json.dumps(el, ensure_ascii=False))[:260])
        print("--- nav ---")
        for n in data["nav"]:
            print("  ", safe(json.dumps(n, ensure_ascii=False)))
        print("--- buttons ---")
        for b in data["headerButtons"]:
            print("  ", safe(json.dumps(b, ensure_ascii=False))[:400])
        print("--- logo ---", safe(json.dumps(data["logo"], ensure_ascii=False))[:400])
        print("--- search toggle ---", safe(json.dumps(data["searchToggle"], ensure_ascii=False))[:400])
        print("--- search form ---", safe(json.dumps(data["searchForm"], ensure_ascii=False))[:1200])
        print("--- about ---", safe(data["about"]))
        print("--- footer cols ---")
        for c in data["footerColumns"]:
            print("  cls:", safe(c["cls"]))
            print("  ", safe(c["html"])[:2000])
        print("--- footer secondary ---", safe(data["footerSecondary"])[:3000])
        print("--- footer socials ---")
        for s in data["footerSocials"]:
            print("  ", safe(json.dumps(s, ensure_ascii=False)))
        print("--- main menu html ---", safe(data["mainMenuHtml"])[:1500])
        print("--- mobile toggle ---", safe(data["mobileToggleHtml"]))
        print("--- mobile search ---", safe(data["mobileSearchHtml"])[:1500])
        await browser.close()


asyncio.run(main())
