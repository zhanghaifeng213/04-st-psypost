"""Deep structural dump: card markup, header/footer markup, deep trees.

Usage: python scripts/deep_inspect.py [desktop|mobile]
"""

import asyncio
import json
import sys
from pathlib import Path

from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "docs" / "research" / "psypost"
RES.mkdir(parents=True, exist_ok=True)

UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)

DEEP = """
(args) => {
  const { maxDepth, maxText } = args;
  const round = (n) => Math.round(n * 100) / 100;
  const rectOf = (el) => {
    const r = el.getBoundingClientRect();
    return { x: round(r.x), y: round(r.y + window.scrollY), w: round(r.width), h: round(r.height) };
  };
  const cls = (el) => (typeof el.className === 'string' ? el.className.trim() : '');
  const txt = (el) => (el.innerText || '').replace(/\\s+/g, ' ').trim();

  const tree = (el, depth) => {
    const node = { tag: el.tagName.toLowerCase() };
    if (el.id) node.id = el.id;
    if (cls(el)) node.class = cls(el);
    node.rect = rectOf(el);
    const direct = Array.from(el.childNodes)
      .filter((n) => n.nodeType === 3 && n.textContent.trim())
      .map((n) => n.textContent.replace(/\\s+/g, ' ').trim())
      .join(' ');
    if (direct) node.ownText = direct.slice(0, maxText);
    if (el.tagName === 'IMG') node.src = el.currentSrc || el.src;
    if (el.tagName === 'A') node.href = el.getAttribute('href');
    if (depth < maxDepth) {
      const kids = Array.from(el.children);
      if (kids.length) node.children = kids.map((c) => tree(c, depth + 1));
    } else if (el.children.length) {
      node.childCount = el.children.length;
    }
    return node;
  };

  const clip = (html, n) => (html.length > n ? html.slice(0, n) + '<!--truncated-->' : html);
  const first = (sel) => document.querySelector(sel);

  const section = first('.jeg_section') || first('.jeg_main');
  const footer = first('#footer') || first('.jeg_footer');
  const header = first('.jeg_header');

  const card = first('.jeg_post') || first('article');

  return {
    sectionTree: section ? tree(section, 0) : null,
    footerTree: footer ? tree(footer, 0) : null,
    headerTree: header ? tree(header, 0) : null,
    cardHTML: card ? clip(card.outerHTML, 6000) : null,
    headerHTML: header ? clip(header.outerHTML, 12000) : null,
    footerHTML: footer ? clip(footer.outerHTML, 12000) : null,
    sectionHTMLTail: section ? clip(section.innerHTML.slice(-4000), 4000) : null,
  };
}
"""


async def run(width, height, is_mobile, tag):
    async with async_playwright() as p:
        browser = await p.chromium.launch(channel="chrome", headless=True)
        ctx = await browser.new_context(
            viewport={"width": width, "height": height},
            device_scale_factor=2 if is_mobile else 1,
            is_mobile=is_mobile,
            has_touch=is_mobile,
            user_agent=UA,
        )
        page = await ctx.new_page()
        await page.goto("https://www.psypost.org/", wait_until="domcontentloaded", timeout=60000)
        for _ in range(30):
            if "just a moment" not in (await page.title()).lower():
                break
            await page.wait_for_timeout(2000)
        await page.wait_for_timeout(2500)
        data = await page.evaluate(DEEP, {"maxDepth": 14, "maxText": 140})
        out = RES / f"deep-{tag}.json"
        out.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
        print("wrote", out)
        await browser.close()


if __name__ == "__main__":
    tag = sys.argv[1] if len(sys.argv) > 1 else "desktop"
    if tag == "mobile":
        asyncio.run(run(375, 812, True, "mobile"))
    else:
        asyncio.run(run(1440, 900, False, "desktop"))
