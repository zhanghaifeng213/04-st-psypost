"""Measure computed styles + layout for key selectors at a given viewport.

Usage: python scripts/measure.py [width] [height] [mobile]
Writes docs/research/psypost/styles-<w>.json and prints a condensed summary.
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

SELECTORS = [
    "html", "body",
    ".jeg_viewport", ".jeg_header_wrapper", ".jeg_header", ".jeg_topbar",
    ".jeg_topbar .container", ".jeg_nav_row", ".jeg_nav_left", ".jeg_nav_center", ".jeg_nav_right",
    ".jeg_logo", ".jeg_logo .site-title", ".jeg_logo .site-title a",
    ".jeg_main_menu", ".jeg_main_menu > li", ".jeg_main_menu > li > a",
    ".jeg_search_wrapper", ".jeg_search_toggle", ".jeg_search_toggle i",
    ".jeg_button_1", ".jeg_button_1 a", ".jeg_button_1 a i", ".jeg_button_2 a",
    ".jeg_main", ".jeg_container", ".jeg_content", ".jeg_section",
    ".jnews_block_11", ".jeg_block_container", ".jeg_posts", ".jeg_post",
    ".jeg_inner_post", ".jeg_thumb", ".jeg_thumb a", ".thumbnail-container", ".jeg_thumb img",
    ".jeg_postblock_content", ".jeg_post_category", ".jeg_post_category span", ".jeg_post_category a",
    ".jeg_post_title", ".jeg_post_title a", ".jeg_post_meta", ".jeg_meta_date", ".jeg_meta_date a",
    ".jeg_meta_date i",
    ".jeg_block_navigation", ".jeg_block_loadmore", ".jeg_block_loadmore a",
    "#footer", ".jeg_footer", ".jeg_footer_container", ".jeg_footer_content",
    ".jeg_footer_content .container", ".jeg_footer_primary", ".footer_column",
    ".jeg_about", ".jeg_about p", ".jeg_about a",
    ".widget_nav_menu ul", ".widget_nav_menu ul li", ".widget_nav_menu ul li a",
    ".jeg_footer_secondary", ".footer_right", ".footer_right .copyright",
    ".jeg_social_icon_block", ".jeg_social_icon_block a", ".jeg_social_icon_block a i",
    ".jeg_mobile_wrapper", ".jeg_menu_close", ".jeg_bg_overlay",
    ".jeg_search_form", ".jeg_search_input", ".jeg_search_button",
]

PROPS = [
    "display", "position", "top", "right", "bottom", "left", "zIndex",
    "width", "height", "maxWidth", "minHeight", "boxSizing",
    "margin", "padding", "gap", "rowGap", "columnGap",
    "gridTemplateColumns", "flexDirection", "flexWrap", "alignItems", "justifyContent", "flex",
    "fontFamily", "fontSize", "fontWeight", "fontStyle", "lineHeight", "letterSpacing",
    "textTransform", "textAlign", "textDecoration", "color", "backgroundColor", "backgroundImage",
    "borderTopWidth", "borderTopStyle", "borderTopColor",
    "borderBottomWidth", "borderBottomStyle", "borderBottomColor",
    "borderLeftWidth", "borderRightWidth", "borderRadius", "boxShadow", "outline",
    "opacity", "overflow", "cursor", "transition", "objectFit", "objectPosition",
    "float", "verticalAlign", "whiteSpace", "textOverflow", "listStyle",
]

MEASURE = """
({ selectors, props }) => {
  const round = (n) => Math.round(n * 100) / 100;
  const out = {};
  for (const sel of selectors) {
    const el = document.querySelector(sel);
    if (!el) { out[sel] = null; continue; }
    const cs = getComputedStyle(el);
    const r = el.getBoundingClientRect();
    const style = {};
    for (const p of props) style[p] = cs[p];
    out[sel] = {
      rect: { x: round(r.x), y: round(r.y + window.scrollY), w: round(r.width), h: round(r.height) },
      text: (el.innerText || '').replace(/\\s+/g, ' ').trim().slice(0, 120),
      childCount: el.children.length,
      style,
    };
  }
  return out;
}
"""

SUMMARY = """
() => {
  const round = (n) => Math.round(n * 100) / 100;
  const vis = (el) => !!el && el.getBoundingClientRect().width > 0 && getComputedStyle(el).visibility !== 'hidden' && getComputedStyle(el).display !== 'none';
  const rect = (el) => { const r = el.getBoundingClientRect(); return { x: round(r.x), y: round(r.y + window.scrollY), w: round(r.width), h: round(r.height) }; };
  const posts = Array.from(document.querySelectorAll('.jeg_post'));
  const grid = posts[0] ? posts[0].parentElement : null;
  const gcs = grid ? getComputedStyle(grid) : null;
  const cols = new Set(posts.map((p) => Math.round(p.getBoundingClientRect().x)));
  const menu = document.querySelector('.jeg_main_menu');
  const burger = document.querySelector('.jeg_mobile_wrapper, .jeg_nav_item.jeg_mobile_menu, .jeg_menu_toggle');
  const logo = document.querySelector('.jeg_logo .site-title a');
  const title = document.querySelector('.jeg_post_title a');
  const cat = document.querySelector('.jeg_post_category a');
  const date = document.querySelector('.jeg_meta_date a');
  const img = document.querySelector('.jeg_thumb img');
  const content = document.querySelector('.jeg_postblock_content');
  const container = document.querySelector('.jeg_topbar .container');
  const mainContainer = document.querySelector('.jeg_main .jeg_container');
  return {
    viewport: { w: window.innerWidth, h: window.innerHeight },
    scrollHeight: document.documentElement.scrollHeight,
    postCount: posts.length,
    distinctColumnX: Array.from(cols).sort((a, b) => a - b),
    gridClass: grid ? grid.className : null,
    gridTemplateColumns: gcs ? gcs.gridTemplateColumns : null,
    gridGap: gcs ? gcs.gap : null,
    gridDisplay: gcs ? gcs.display : null,
    headerRect: rect(document.querySelector('.jeg_header')),
    headerContainer: container ? rect(container) : null,
    mainContainer: mainContainer ? rect(mainContainer) : null,
    desktopMenuVisible: vis(menu),
    burgerCandidates: burger ? { class: burger.className, rect: rect(burger), visible: vis(burger) } : null,
    logo: logo ? { rect: rect(logo), fontSize: getComputedStyle(logo).fontSize, fontWeight: getComputedStyle(logo).fontWeight, fontFamily: getComputedStyle(logo).fontFamily } : null,
    cardImg: img ? { rect: rect(img), natural: { w: img.naturalWidth, h: img.naturalHeight } } : null,
    cardContent: content ? rect(content) : null,
    titleFont: title ? { size: getComputedStyle(title).fontSize, weight: getComputedStyle(title).fontWeight, family: getComputedStyle(title).fontFamily, lineHeight: getComputedStyle(title).lineHeight, color: getComputedStyle(title).color } : null,
    catFont: cat ? { size: getComputedStyle(cat).fontSize, weight: getComputedStyle(cat).fontWeight, family: getComputedStyle(cat).fontFamily, letterSpacing: getComputedStyle(cat).letterSpacing, color: getComputedStyle(cat).color, transform: getComputedStyle(cat).textTransform } : null,
    dateFont: date ? { size: getComputedStyle(date).fontSize, family: getComputedStyle(date).fontFamily, color: getComputedStyle(date).color, letterSpacing: getComputedStyle(date).letterSpacing } : null,
    firstPost: posts[0] ? rect(posts[0]) : null,
    secondPost: posts[1] ? rect(posts[1]) : null,
  };
}
"""


async def run(width, height, is_mobile):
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
        await page.evaluate("""async () => {
          const step = Math.max(200, Math.floor(window.innerHeight * 0.6));
          const total = document.documentElement.scrollHeight;
          for (let y = 0; y < total + window.innerHeight; y += step) { window.scrollTo(0, y); await new Promise(r => setTimeout(r, 250)); }
          window.scrollTo(0, 0);
          await new Promise(r => setTimeout(r, 800));
        }""")
        styles = await page.evaluate(MEASURE, {"selectors": SELECTORS, "props": PROPS})
        summary = await page.evaluate(SUMMARY)
        out = RES / f"styles-{width}.json"
        out.write_text(json.dumps({"summary": summary, "styles": styles}, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"--- {width}x{height} mobile={is_mobile} ---")
        print(json.dumps(summary, indent=1, ensure_ascii=False))
        await browser.close()


if __name__ == "__main__":
    w = int(sys.argv[1]) if len(sys.argv) > 1 else 1440
    h = int(sys.argv[2]) if len(sys.argv) > 2 else 900
    mobile = len(sys.argv) > 3 and sys.argv[3] == "mobile"
    asyncio.run(run(w, h, mobile))
