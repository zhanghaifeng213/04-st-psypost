"""Measure container/grid geometry at intermediate viewport widths."""

import asyncio
import json
import sys
from pathlib import Path

from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "docs" / "research" / "psypost"

UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)

JS = """
() => {
  const rect = (el) => { if (!el) return null; const r = el.getBoundingClientRect(); return {x: r.x, y: r.y, w: r.width, h: r.height}; };
  const out = {};
  const c = document.querySelector('.jeg_main .container') || document.querySelector('.jeg_block_container').parentElement;
  out.container = rect(c);
  out.block = rect(document.querySelector('.jeg_block_container'));
  out.posts = rect(document.querySelector('.jeg_posts'));
  const posts = [...document.querySelectorAll('.jeg_posts .jeg_post')].slice(0, 4);
  out.posts4 = posts.map(rect);
  const first = posts[0];
  out.postStyle = first ? getComputedStyle(first).padding + ' | ' + getComputedStyle(first).margin : null;
  const pc = document.querySelector('.jeg_postblock_content');
  out.contentPad = pc ? getComputedStyle(pc).padding : null;
  const t = document.querySelector('.jeg_post_title');
  out.title = t ? getComputedStyle(t).fontSize : null;
  const m = document.querySelector('.jeg_post_meta');
  out.date = m ? getComputedStyle(m).fontSize : null;
  out.loadmore = rect(document.querySelector('.jeg_block_loadmore a'));
  out.footerCol = rect(document.querySelector('.footer_column'));
  const fp = document.querySelector('.jeg_footer_primary');
  out.footerPrimaryPad = fp ? getComputedStyle(fp).padding : null;
  const mn = document.querySelector('.jeg_main');
  out.mainPad = mn ? getComputedStyle(mn).padding : null;
  const tb = document.querySelector('.jeg_topbar');
  out.headerH = tb ? tb.getBoundingClientRect().height : null;
  const mb = document.querySelector('.jeg_mobile_bottombar');
  out.mobileH = mb ? mb.getBoundingClientRect().height : null;
  return out;
}
"""


async def main():
    widths = [int(a) for a in sys.argv[1:]] or [600, 700]
    results = []
    async with async_playwright() as p:
        browser = await p.chromium.launch(channel="chrome", headless=True)
        for vw in widths:
            ctx = await browser.new_context(viewport={"width": vw, "height": 900}, user_agent=UA)
            page = await ctx.new_page()
            await page.goto("https://www.psypost.org/", wait_until="domcontentloaded", timeout=60000)
            for _ in range(40):
                t = await page.title()
                if t and "just a moment" not in t.lower():
                    break
                await page.wait_for_timeout(1500)
            await page.wait_for_timeout(2000)
            results.append({"vw": vw, **(await page.evaluate(JS))})
            await ctx.close()
        await browser.close()
    (RES / "mid-viewports.json").write_text(json.dumps(results, indent=1), encoding="utf-8")
    for r in results:
        print(r["vw"], "container", r["container"]["w"], "block", r["block"]["w"],
              "post", r["posts4"][0]["w"], "pad", r["postStyle"], "content", r["contentPad"],
              "title", r["title"], "date", r["date"], "loadmore", round(r["loadmore"]["w"], 2),
              "footerCol", r["footerCol"]["w"], r["footerPrimaryPad"], "main", r["mainPad"],
              "hdr", r["headerH"], r["mobileH"])


asyncio.run(main())
