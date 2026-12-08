"""Card internals (desktop) + mobile header at tablet widths + load-more button internals."""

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

CARD = """
() => {
  const post = document.querySelector('.jeg_post');
  const out = { html: post ? post.outerHTML : null };
  const info = (el) => {
    if (!el) return null;
    const cs = getComputedStyle(el);
    const r = el.getBoundingClientRect();
    const before = getComputedStyle(el, '::before');
    const after = getComputedStyle(el, '::after');
    return {
      tag: el.tagName.toLowerCase(),
      cls: el.className,
      text: (el.textContent || '').trim().slice(0, 120),
      rect: { x: Math.round(r.x * 100) / 100, y: Math.round((r.y + window.scrollY) * 100) / 100, w: Math.round(r.width * 100) / 100, h: Math.round(r.height * 100) / 100 },
      font: cs.fontFamily + ' | ' + cs.fontSize + '/' + cs.lineHeight + ' ' + cs.fontWeight + ' ls=' + cs.letterSpacing,
      color: cs.color,
      bg: cs.backgroundColor,
      padding: cs.padding,
      margin: cs.margin,
      display: cs.display,
      textTransform: cs.textTransform,
      textDecoration: cs.textDecorationLine,
      transition: cs.transition,
      overflow: cs.overflow,
      whiteSpace: cs.whiteSpace,
      beforeContent: before.content,
      beforeColor: before.color,
      beforeBg: before.backgroundColor,
      beforeWidth: before.width,
      beforeHeight: before.height,
      beforeTop: before.top,
      beforeLeft: before.left,
      beforePosition: before.position,
      afterContent: after.content,
      afterWidth: after.width,
      afterLeft: after.left,
      afterBg: after.backgroundColor,
    };
  };
  out.category = info(post.querySelector('.jeg_post_category'));
  out.categoryA = info(post.querySelector('.jeg_post_category a'));
  out.title = info(post.querySelector('.jeg_post_title'));
  out.titleA = info(post.querySelector('.jeg_post_title a'));
  out.meta = info(post.querySelector('.jeg_post_meta'));
  out.metaChildren = Array.from(post.querySelectorAll('.jeg_post_meta *')).map(info);
  out.thumb = info(post.querySelector('.jeg_thumb'));
  out.thumbA = info(post.querySelector('.jeg_thumb a'));
  out.thumbImg = info(post.querySelector('.jeg_thumb img'));
  out.thumbContainer = info(post.querySelector('.thumbnail-container'));
  out.content = info(post.querySelector('.jeg_postblock_content'));
  out.contentChildren = Array.from(post.querySelector('.jeg_postblock_content').children).map(info);
  const lm = document.querySelector('.jeg_block_loadmore a');
  out.loadmore = info(lm);
  out.loadmoreHtml = lm ? lm.outerHTML : null;
  out.loadmoreParent = info(document.querySelector('.jeg_block_navigation'));
  return out;
}
"""

MOBILE_HEADER = """
() => {
  const rect = (el) => {
    if (!el) return null;
    const r = el.getBoundingClientRect();
    return { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height) };
  };
  const info = (sel) => {
    const el = document.querySelector(sel);
    if (!el) return null;
    const cs = getComputedStyle(el);
    return { sel, rect: rect(el), bg: cs.backgroundColor, font: cs.fontFamily + ' ' + cs.fontSize + '/' + cs.lineHeight + ' ' + cs.fontWeight, color: cs.color, padding: cs.padding, display: cs.display, justify: cs.justifyContent, align: cs.alignItems };
  };
  const out = {};
  for (const s of ['.jeg_navbar_mobile_wrapper', '.jeg_navbar_mobile', '.jeg_mobile_bottombar', '.jeg_mobile_bottombar .container', '.jeg_mobile_bottombar .jeg_nav_row', '.jeg_mobile_toggle', '.jeg_mobile_toggle i', '.jeg_mobile_logo', '.jeg_mobile_logo .site-title a', '.jeg_search_wrapper', '.jeg_search_toggle', '.jeg_search_toggle i', '.jeg_nav_col.jeg_nav_left', '.jeg_nav_col.jeg_nav_center', '.jeg_nav_col.jeg_nav_right']) {
    out[s] = info(s);
  }
  out.visibleSearchToggles = Array.from(document.querySelectorAll('.jeg_search_toggle')).map((el) => ({ rect: rect(el), visible: el.getBoundingClientRect().width > 0 }));
  out.rowChildren = Array.from(document.querySelectorAll('.jeg_mobile_bottombar .jeg_nav_row > *')).map((el) => ({ cls: el.className, rect: rect(el) }));
  return out;
}
"""


async def run(width, height, tag, script):
    async with async_playwright() as p:
        browser = await p.chromium.launch(channel="chrome", headless=True)
        ctx = await browser.new_context(viewport={"width": width, "height": height}, user_agent=UA)
        page = await ctx.new_page()
        await page.goto("https://www.psypost.org/", wait_until="domcontentloaded", timeout=60000)
        for _ in range(40):
            t = await page.title()
            if t and "just a moment" not in t.lower():
                break
            await page.wait_for_timeout(1500)
        await page.wait_for_timeout(2500)
        data = await page.evaluate(script)
        (RES / f"{tag}.json").write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
        await browser.close()
        return data


async def main():
    import sys

    def safe(v):
        return str(v).encode("ascii", "backslashreplace").decode("ascii")

    if "mh" not in sys.argv:
        card = await run(1440, 900, "card-internals", CARD)
        print("=== card html ===")
        print(safe(card["html"]))
        for key in ["thumb", "thumbA", "thumbImg", "thumbContainer", "content", "category", "categoryA", "title", "titleA", "meta", "loadmore", "loadmoreParent"]:
            print("==", key)
            print("   ", safe(json.dumps(card.get(key), ensure_ascii=False))[:900])
        print("== metaChildren")
        for c in card["metaChildren"]:
            print("   ", safe(json.dumps(c, ensure_ascii=False))[:600])
        print("== contentChildren")
        for c in card["contentChildren"]:
            print("   ", safe(json.dumps(c, ensure_ascii=False))[:600])
        print("== loadmoreHtml", safe(card["loadmoreHtml"]))

    for w in (1024, 768):
        mh = await run(w, 900, f"mobile-header-{w}", MOBILE_HEADER)
        print(f"=== mobile header @{w} ===")
        for k, v in mh.items():
            if k in ("visibleSearchToggles", "rowChildren"):
                print("  ", k, safe(json.dumps(v, ensure_ascii=False))[:400])
            elif v:
                print(f"  {k:44s} {safe(json.dumps(v, ensure_ascii=False))[:300]}")


asyncio.run(main())
