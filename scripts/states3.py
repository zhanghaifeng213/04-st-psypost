"""Mobile header structure, desktop search popup retry, and page-2/3 asset download."""

import asyncio
import json
import re
from pathlib import Path

from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "docs" / "research" / "psypost"
REF = ROOT / "docs" / "design-references" / "psypost"
PUBLIC = ROOT / "public" / "sites" / "psypost"
IMG_DIR = PUBLIC / "images"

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


ANCESTORS = """
() => {
  const burger = document.querySelector('.toggle_btn.jeg_mobile_toggle');
  if (!burger) return null;
  const chain = [];
  let el = burger;
  while (el && el !== document.documentElement) {
    const r = el.getBoundingClientRect();
    const cs = getComputedStyle(el);
    chain.push({
      tag: el.tagName.toLowerCase(),
      id: el.id || undefined,
      class: (typeof el.className === 'string' ? el.className : '').trim() || undefined,
      rect: { x: Math.round(r.x), y: Math.round(r.y + window.scrollY), w: Math.round(r.width), h: Math.round(r.height) },
      display: cs.display,
      position: cs.position,
      background: cs.backgroundColor,
      color: cs.color,
      padding: cs.padding,
      borderBottom: cs.borderBottom,
      zIndex: cs.zIndex,
      html: el.outerHTML.length < 4000 ? el.outerHTML : el.outerHTML.slice(0, 4000),
    });
    el = el.parentElement;
  }
  return chain;
}
"""

SEARCH_RETRY = """
() => {
  const wrap = Array.from(document.querySelectorAll('.jeg_search_wrapper')).find((e) => e.getBoundingClientRect().width > 0);
  const form = wrap ? wrap.querySelector('.jeg_search_form') : null;
  const input = wrap ? wrap.querySelector('.jeg_search_input') : null;
  const box = (el) => { if (!el) return null; const r = el.getBoundingClientRect(); const cs = getComputedStyle(el); return { x: Math.round(r.x), y: Math.round(r.y + window.scrollY), w: Math.round(r.width), h: Math.round(r.height), opacity: cs.opacity, display: cs.display, background: cs.backgroundColor, boxShadow: cs.boxShadow, border: cs.border, transition: cs.transition }; };
  return {
    wrapperClass: wrap ? wrap.className : null,
    bodyClass: document.body.className,
    form: box(form),
    input: box(input),
    inputStyle: input ? { fontSize: getComputedStyle(input).fontSize, padding: getComputedStyle(input).padding, color: getComputedStyle(input).color, border: getComputedStyle(input).border, boxShadow: getComputedStyle(input).boxShadow } : null,
  };
}
"""


async def mode_mobile_header():
    async with async_playwright() as p:
        browser, ctx, page = await open(p, 375, 812, True)
        chain = await page.evaluate(ANCESTORS)
        (RES / "mobile-header-chain.json").write_text(json.dumps(chain, indent=1, ensure_ascii=False), encoding="utf-8")
        for node in chain or []:
            print(f"{node['tag']}.{node.get('class') or ''}#{node.get('id') or ''} rect={node['rect']} bg={node['background']} color={node['color']} pos={node['position']} pad={node['padding']} borderBottom={node['borderBottom']}")
        if chain:
            print("--- burger parent html ---")
            print(chain[1]["html"][:2500] if len(chain) > 1 else chain[0]["html"][:2500])
        await browser.close()


async def mode_search_desktop():
    async with async_playwright() as p:
        browser, ctx, page = await open(p, 1440, 900)
        before = await page.evaluate(SEARCH_RETRY)
        print("before:", json.dumps(before, ensure_ascii=False))
        await page.locator(".jeg_search_toggle:visible").first.click()
        await page.wait_for_timeout(1500)
        after = await page.evaluate(SEARCH_RETRY)
        print("after :", json.dumps(after, ensure_ascii=False))
        await page.screenshot(path=str(REF / "state-search-open-desktop.png"))
        (RES / "search-desktop.json").write_text(json.dumps({"before": before, "after": after}, indent=1, ensure_ascii=False), encoding="utf-8")
        await browser.close()


async def mode_page_images():
    async with async_playwright() as p:
        browser, ctx, page = await open(p, 1440, 900)
        for n in (2, 3):
            url = f"https://www.psypost.org/page/{n}/"
            await page.goto(url, wait_until="domcontentloaded", timeout=60000)
            for _ in range(30):
                t = await page.title()
                if t and "just a moment" not in t.lower():
                    break
                await page.wait_for_timeout(1500)
            await page.wait_for_timeout(2000)
            await page.evaluate("""async () => {
              const step = Math.max(200, Math.floor(window.innerHeight * 0.6));
              const total = document.documentElement.scrollHeight;
              for (let y = 0; y < total + window.innerHeight; y += step) { window.scrollTo(0, y); await new Promise(r => setTimeout(r, 250)); }
              window.scrollTo(0, 0);
              await new Promise(r => setTimeout(r, 800));
            }""")
            cards = await page.evaluate("""() => Array.from(document.querySelectorAll('.jeg_post')).map((post) => {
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
            })""")
            if not cards:
                print(f"page {n}: no cards")
                continue
            (RES / f"content-page{n}.json").write_text(json.dumps(cards, indent=1, ensure_ascii=False), encoding="utf-8")
            print(f"page {n}: {len(cards)} cards")
            for i, c in enumerate(cards):
                src = c.get("image")
                if not src:
                    continue
                name = re.sub(r"\.(jpg|jpeg|png)$", ".jpg", src.split("/")[-1], flags=re.I)
                dest = IMG_DIR / f"p{n}-{i:02d}-{name}"
                ok = False
                for attempt in range(4):
                    try:
                        resp = await ctx.request.get(src, timeout=30000)
                        body = await resp.body()
                        if resp.status == 200:
                            dest.write_bytes(body)
                            c["localImage"] = str(dest.relative_to(ROOT)).replace("\\", "/")
                            c["contentType"] = resp.headers.get("content-type")
                            ok = True
                            break
                    except Exception as e:  # noqa: BLE001
                        await asyncio.sleep(1.5 * (attempt + 1))
                print(f"   {i:02d} {'ok' if ok else 'FAIL'} {dest.name}")
            (RES / f"content-page{n}.json").write_text(json.dumps(cards, indent=1, ensure_ascii=False), encoding="utf-8")
        await browser.close()


MODES = {
    "mobile-header": mode_mobile_header,
    "search-desktop": mode_search_desktop,
    "page-images": mode_page_images,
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
