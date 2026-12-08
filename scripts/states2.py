"""Remaining states: toast, search popup, load-more (incl. page 2 content), mobile header."""

import asyncio
import json
from pathlib import Path

from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "docs" / "research" / "psypost"
REF = ROOT / "docs" / "design-references" / "psypost"

UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)


async def open(p, width, height, mobile=False):
    browser = await p.chromium.launch(channel="chrome", headless=True)
    ctx = await browser.new_context(
        viewport={"width": width, "height": height},
        device_scale_factor=2 if mobile else 1,
        is_mobile=mobile,
        has_touch=mobile,
        user_agent=UA,
    )
    page = await ctx.new_page()
    await page.goto("https://www.psypost.org/", wait_until="domcontentloaded", timeout=60000)
    for _ in range(40):
        t = await page.title()
        if t and "just a moment" not in t.lower():
            break
        await page.wait_for_timeout(1500)
    await page.wait_for_timeout(2500)
    return browser, ctx, page


TOAST = """
() => {
  const el = document.querySelector('#paper_toast, .paper_toast, [id*="toast"]');
  if (!el) return null;
  const cs = getComputedStyle(el);
  const r = el.getBoundingClientRect();
  return {
    html: el.outerHTML.slice(0, 4000),
    text: (el.innerText || '').replace(/\\s+/g, ' ').trim(),
    rect: { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height) },
    position: cs.position, background: cs.backgroundColor, color: cs.color, zIndex: cs.zIndex,
    opacity: cs.opacity, display: cs.display, boxShadow: cs.boxShadow, borderRadius: cs.borderRadius,
    fontSize: cs.fontSize, fontFamily: cs.fontFamily, padding: cs.padding,
  };
}
"""

SEARCH = """
() => {
  const pick = (sel) => {
    const els = Array.from(document.querySelectorAll(sel)).filter((e) => {
      const r = e.getBoundingClientRect();
      return r.width > 0 && r.height > 0;
    });
    return els[0] || null;
  };
  const box = (el) => {
    if (!el) return null;
    const r = el.getBoundingClientRect();
    const cs = getComputedStyle(el);
    return { x: Math.round(r.x), y: Math.round(r.y + window.scrollY), w: Math.round(r.width), h: Math.round(r.height), opacity: cs.opacity, background: cs.backgroundColor, boxShadow: cs.boxShadow, border: cs.border, borderRadius: cs.borderRadius, fontSize: cs.fontSize, color: cs.color, padding: cs.padding };
  };
  const wrap = pick('.jeg_search_wrapper');
  return {
    wrapperClass: wrap ? wrap.className : null,
    form: box(pick('.jeg_search_form')),
    input: box(pick('.jeg_search_input')),
    button: box(pick('.jeg_search_button')),
    result: box(pick('.jeg_search_result')),
    placeholder: (pick('.jeg_search_input') || {}).placeholder || null,
  };
}
"""

MOBILE_HEADER = """
() => {
  const cands = ['.jeg_mobile_header', '.jeg_header_mobile', '.jeg_mobile_wrapper', '.jeg_header'];
  const out = {};
  for (const sel of cands) {
    const el = document.querySelector(sel);
    if (!el) continue;
    const r = el.getBoundingClientRect();
    const cs = getComputedStyle(el);
    out[sel] = {
      rect: { x: Math.round(r.x), y: Math.round(r.y + window.scrollY), w: Math.round(r.width), h: Math.round(r.height) },
      background: cs.backgroundColor, color: cs.color, display: cs.display, position: cs.position,
      borderBottom: cs.borderBottom, html: el.outerHTML.slice(0, 6000),
    };
  }
  const logo = document.querySelector('.jeg_mobile_logo .site-title a, .jeg_logo .site-title a');
  if (logo) {
    const cs = getComputedStyle(logo);
    out.logo = { text: (logo.innerText || '').trim(), fontSize: cs.fontSize, fontFamily: cs.fontFamily, fontWeight: cs.fontWeight, color: cs.color, letterSpacing: cs.letterSpacing, rect: (() => { const r = logo.getBoundingClientRect(); return { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height) }; })() };
  }
  const burger = document.querySelector('.toggle_btn.jeg_mobile_toggle');
  if (burger) {
    const cs = getComputedStyle(burger);
    const r = burger.getBoundingClientRect();
    out.burger = { html: burger.outerHTML, color: cs.color, fontSize: cs.fontSize, rect: { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height) } };
  }
  const search = Array.from(document.querySelectorAll('.jeg_search_toggle')).filter((e) => e.getBoundingClientRect().width > 0)[0];
  if (search) {
    const cs = getComputedStyle(search);
    const r = search.getBoundingClientRect();
    out.search = { html: search.outerHTML, color: cs.color, fontSize: cs.fontSize, rect: { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height) } };
  }
  return out;
}
"""

CARDS = """
() => Array.from(document.querySelectorAll('.jeg_post')).map((post) => {
  const img = post.querySelector('img');
  const titleA = post.querySelector('.jeg_post_title a');
  const catA = post.querySelector('.jeg_post_category a');
  const dateA = post.querySelector('.jeg_meta_date a');
  const thumbA = post.querySelector('.jeg_thumb a');
  return {
    title: (titleA ? titleA.innerText : '').replace(/\\s+/g, ' ').trim(),
    href: titleA ? titleA.getAttribute('href') : null,
    category: (catA ? catA.innerText : '').replace(/\\s+/g, ' ').trim(),
    categoryHref: catA ? catA.getAttribute('href') : null,
    date: (dateA ? dateA.innerText : '').replace(/\\s+/g, ' ').trim(),
    ariaLabel: thumbA ? thumbA.getAttribute('aria-label') : null,
    image: img ? (img.getAttribute('data-src') || img.currentSrc || img.src) : null,
    alt: img ? img.getAttribute('alt') : null,
  };
})
"""


async def mode_toast():
    async with async_playwright() as p:
        browser, ctx, page = await open(p, 1440, 900)
        before = await page.evaluate(TOAST)
        await page.evaluate("window.scrollTo(0, 1200)")
        await page.wait_for_timeout(4000)
        after = await page.evaluate(TOAST)
        await page.screenshot(path=str(REF / "state-toast-desktop.png"))
        (RES / "toast.json").write_text(json.dumps({"beforeScroll": before, "afterScroll": after}, indent=1, ensure_ascii=False), encoding="utf-8")
        print("before:", json.dumps(before, ensure_ascii=False)[:400] if before else None)
        print("after :", json.dumps(after, ensure_ascii=False)[:1200] if after else None)
        await browser.close()


async def mode_search():
    for tag, w, h, mobile in (("desktop", 1440, 900, False), ("mobile", 375, 812, True)):
        async with async_playwright() as p:
            browser, ctx, page = await open(p, w, h, mobile)
            await page.locator(".jeg_search_toggle:visible").first.click()
            await page.wait_for_timeout(1200)
            state = await page.evaluate(SEARCH)
            (RES / f"search-{tag}.json").write_text(json.dumps(state, indent=1, ensure_ascii=False), encoding="utf-8")
            await page.screenshot(path=str(REF / f"state-search-open-{tag}.png"))
            print(tag, json.dumps(state, ensure_ascii=False))
            await browser.close()


async def mode_mobile_header():
    async with async_playwright() as p:
        browser, ctx, page = await open(p, 375, 812, True)
        data = await page.evaluate(MOBILE_HEADER)
        (RES / "mobile-header.json").write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
        for k, v in data.items():
            if isinstance(v, dict) and "rect" in v:
                print(k, v["rect"], "bg=", v.get("background"), "color=", v.get("color"))
            else:
                print(k, json.dumps(v, ensure_ascii=False)[:400])
        await browser.close()


async def mode_loadmore():
    async with async_playwright() as p:
        browser, ctx, page = await open(p, 1440, 900)
        reqs = []
        page.on("request", lambda r: reqs.append({"url": r.url, "type": r.resource_type, "method": r.method}))
        page.on("response", lambda r: reqs.append({"url": r.url, "type": "response", "status": r.status}) if r.request.resource_type in ("xhr", "fetch") else None)
        before = await page.evaluate("document.querySelectorAll('.jeg_post').length")
        await page.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)")
        await page.wait_for_timeout(1000)
        await page.locator(".jeg_block_loadmore a").first.click()
        await page.wait_for_timeout(8000)
        after = await page.evaluate("document.querySelectorAll('.jeg_post').length")
        btn = await page.evaluate("(() => { const a = document.querySelector('.jeg_block_loadmore a'); return a ? { text: a.innerText, cls: a.className, dataLoad: a.getAttribute('data-load') } : null; })()")
        print("posts before/after:", before, after)
        print("button:", json.dumps(btn, ensure_ascii=False))
        print("xhr/fetch during click:")
        for r in reqs:
            if r.get("type") in ("xhr", "fetch", "response"):
                print("   ", json.dumps(r, ensure_ascii=False)[:220])
        (RES / "loadmore-network.json").write_text(json.dumps(reqs, indent=1, ensure_ascii=False), encoding="utf-8")
        await browser.close()


async def mode_page2():
    async with async_playwright() as p:
        browser, ctx, page = await open(p, 1440, 900)
        for url in ("https://www.psypost.org/page/2/", "https://www.psypost.org/page/3/"):
            await page.goto(url, wait_until="domcontentloaded", timeout=60000)
            for _ in range(30):
                t = await page.title()
                if t and "just a moment" not in t.lower():
                    break
                await page.wait_for_timeout(1500)
            await page.wait_for_timeout(2000)
            cards = await page.evaluate(CARDS)
            name = url.rstrip("/").split("/")[-1]
            (RES / f"content-{name}.json").write_text(json.dumps(cards, indent=1, ensure_ascii=False), encoding="utf-8")
            print(url, "cards:", len(cards))
            for c in cards[:3]:
                print("   ", c["category"], "|", c["title"][:60], "|", c["date"])
        await browser.close()


MODES = {
    "toast": mode_toast,
    "search": mode_search,
    "mobile-header": mode_mobile_header,
    "loadmore": mode_loadmore,
    "page2": mode_page2,
}

if __name__ == "__main__":
    import sys

    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode == "all":
        for name in MODES:
            print(f"\n########## {name} ##########")
            asyncio.run(MODES[name]())
    else:
        asyncio.run(MODES[mode]())
