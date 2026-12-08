"""Resolve the mobile menu overlay colour and the close icon font."""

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
  const pts = [[360, 400], [360, 100], [200, 700]];
  out.hits = pts.map(([x, y]) => {
    const el = document.elementFromPoint(x, y);
    if (!el) return { x, y, el: null };
    const cs = getComputedStyle(el);
    const chain = [];
    let cur = el;
    while (cur && chain.length < 6) {
      const c = getComputedStyle(cur);
      chain.push({
        tag: cur.tagName.toLowerCase(),
        cls: cur.className,
        bg: c.backgroundColor,
        bgImage: c.backgroundImage,
        opacity: c.opacity,
        position: c.position,
        zIndex: c.zIndex,
        filter: c.filter,
        backdropFilter: c.backdropFilter,
      });
      cur = cur.parentElement;
    }
    return { x, y, el: el.tagName + '.' + el.className, chain };
  });
  const overlay = document.querySelector('.jeg_bg_overlay');
  if (overlay) {
    const cs = getComputedStyle(overlay);
    const before = getComputedStyle(overlay, '::before');
    const after = getComputedStyle(overlay, '::after');
    out.overlay = {
      cls: overlay.className,
      bg: cs.backgroundColor,
      bgImage: cs.backgroundImage,
      opacity: cs.opacity,
      display: cs.display,
      visibility: cs.visibility,
      zIndex: cs.zIndex,
      transition: cs.transition,
      before: { content: before.content, bg: before.backgroundColor, opacity: before.opacity, position: before.position, inset: [before.top, before.right, before.bottom, before.left] },
      after: { content: after.content, bg: after.backgroundColor, opacity: after.opacity, position: after.position, inset: [after.top, after.right, after.bottom, after.left] },
    };
  }
  out.allOverlays = Array.from(document.querySelectorAll('[class*="overlay"], [class*="backdrop"]')).map((el) => {
    const cs = getComputedStyle(el);
    const r = el.getBoundingClientRect();
    return { tag: el.tagName.toLowerCase(), cls: el.className, bg: cs.backgroundColor, opacity: cs.opacity, z: cs.zIndex, rect: { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height) } };
  });
  const close = document.querySelector('.jeg_menu_close');
  if (close) {
    const i = close.querySelector('i');
    const cs = getComputedStyle(close);
    const before = getComputedStyle(i || close, '::before');
    out.close = {
      html: close.outerHTML,
      rect: (() => { const r = close.getBoundingClientRect(); return { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height) }; })(),
      padding: cs.padding,
      fontSize: cs.fontSize,
      color: cs.color,
      opacity: cs.opacity,
      visibility: cs.visibility,
      iBefore: { content: before.content, fontFamily: before.fontFamily, fontSize: before.fontSize, color: before.color },
      iFamily: i ? getComputedStyle(i).fontFamily : null,
    };
  }
  out.bodyClass = document.body.className;
  out.wrapperRect = (() => { const w = document.querySelector('.jeg_mobile_wrapper'); const r = w.getBoundingClientRect(); return { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height) }; })();
  return out;
}
"""


async def main():
    def safe(v):
        return str(v).encode("ascii", "backslashreplace").decode("ascii")

    async with async_playwright() as p:
        browser = await p.chromium.launch(channel="chrome", headless=True)
        ctx = await browser.new_context(viewport={"width": 375, "height": 812}, user_agent=UA)
        page = await ctx.new_page()
        await page.goto("https://www.psypost.org/", wait_until="domcontentloaded", timeout=60000)
        for _ in range(40):
            t = await page.title()
            if t and "just a moment" not in t.lower():
                break
            await page.wait_for_timeout(1500)
        await page.wait_for_timeout(2500)
        await page.locator(".jeg_mobile_toggle:visible").first.click()
        await page.wait_for_timeout(1000)
        data = await page.evaluate(PROBE)
        (RES / "overlay-close.json").write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
        print(safe(json.dumps(data, ensure_ascii=False, indent=1))[:4000])
        await browser.close()


asyncio.run(main())
