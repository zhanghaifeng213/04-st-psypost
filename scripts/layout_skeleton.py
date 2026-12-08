"""Layout skeleton (desktop + mobile) and social icon colour resolution."""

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

SKELETON = """
() => {
  const rect = (el) => {
    if (!el) return null;
    const r = el.getBoundingClientRect();
    return { x: Math.round(r.x * 100) / 100, y: Math.round((r.y + window.scrollY) * 100) / 100, w: Math.round(r.width * 100) / 100, h: Math.round(r.height * 100) / 100 };
  };
  const info = (el) => {
    if (!el) return null;
    const cs = getComputedStyle(el);
    return {
      rect: rect(el),
      padding: cs.padding,
      margin: cs.margin,
      bg: cs.backgroundColor,
      border: cs.borderTopWidth + ' ' + cs.borderBottomWidth + ' ' + cs.borderBottomColor,
      font: cs.fontFamily + ' | ' + cs.fontSize + '/' + cs.lineHeight + ' ' + cs.fontWeight,
      color: cs.color,
      display: cs.display,
      float: cs.float,
      width: cs.width,
      maxWidth: cs.maxWidth,
    };
  };
  const sel = [
    'body', 'header.jeg_header', '.jeg_topbar', '.jeg_topbar .container', '.jeg_nav_row',
    '.jeg_logo', '.jeg_logo .site-title', '.jeg_logo .site-title a',
    '.jeg_main_menu', '.jeg_main_menu > li', '.jeg_main_menu > li > a',
    '.jeg_nav_item.jeg_search_wrapper', '.jeg_search_toggle',
    '.jeg_button_1', '.jeg_button_1 a', '.jeg_button_2', '.jeg_button_2 a',
    '.jeg_navbar_mobile_wrapper', '.jeg_navbar_mobile', '.jeg_mobile_bottombar', '.jeg_mobile_bottombar .container',
    '.jeg_mobile_toggle', '.jeg_mobile_logo', '.jeg_mobile_logo .site-title a',
    'div.jeg_main', '.jeg_main_content', '.jeg_block_container', '.jeg_block_heading',
    '.jeg_posts', '.jeg_post', '.jeg_post:first-child', '.jeg_inner_post', '.jeg_thumb',
    '.thumbnail-container', '.jeg_postblock_content', '.jeg_post_category', '.jeg_post_title', '.jeg_post_meta',
    '.jeg_block_navigation', '.jeg_block_loadmore', '.jeg_block_loadmore a',
    'footer.jeg_footer', '.jeg_footer_content', '.jeg_footer_primary', '.jeg_footer_primary .container',
    '.footer_column', '.jeg_about', '.jeg_about p', '.widget_nav_menu', '.widget_nav_menu ul', '.widget_nav_menu ul li', '.widget_nav_menu ul li a',
    '.jeg_footer_secondary', '.jeg_footer_secondary .container', '.footer_right', '.copyright', '.jeg_social_icon_block', '.jeg_social_icon_block a',
    '.jeg_footer_bottom',
  ];
  const out = {};
  for (const s of sel) out[s] = info(document.querySelector(s));
  out.__docHeight = document.documentElement.scrollHeight;
  out.__bodyWidth = document.body.clientWidth;
  return out;
}
"""

ICONS = """
() => {
  const res = [];
  const roots = Array.from(document.querySelectorAll('.jeg_social_icon_block a, .socials_widget a'));
  for (const a of roots) {
    const parts = [a, a.querySelector('i'), a.querySelector('span.jeg-icon'), a.querySelector('svg'), a.querySelector('path')];
    res.push({
      cls: a.className,
      aria: a.getAttribute('aria-label'),
      href: a.getAttribute('href'),
      context: a.closest('.socials_widget') ? 'menu' : 'footer',
      layers: parts.map((el) => {
        if (!el) return null;
        const cs = getComputedStyle(el);
        const r = el.getBoundingClientRect();
        return { tag: el.tagName.toLowerCase(), color: cs.color, fill: cs.fill, fontSize: cs.fontSize, fontFamily: cs.fontFamily, lineHeight: cs.lineHeight, rect: { x: Math.round(r.x), y: Math.round(r.y + window.scrollY), w: Math.round(r.width), h: Math.round(r.height) } };
      }),
      aStyle: { marginRight: getComputedStyle(a).marginRight, display: getComputedStyle(a).display, width: getComputedStyle(a).width, height: getComputedStyle(a).height },
    });
  }
  return res;
}
"""


async def run(width: int, height: int, tag: str):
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
        skel = await page.evaluate(SKELETON)
        icons = await page.evaluate(ICONS)
        (RES / f"skeleton-{tag}.json").write_text(json.dumps(skel, indent=1, ensure_ascii=False), encoding="utf-8")
        (RES / f"social-icons-{tag}.json").write_text(json.dumps(icons, indent=1, ensure_ascii=False), encoding="utf-8")

        print(f"##### {tag} {width}x{height} doc={skel['__docHeight']}")
        for k, v in skel.items():
            if k.startswith("__") or v is None:
                continue
            r = v["rect"]
            print(f"  {k:42s} x={r['x']:8.2f} y={r['y']:9.2f} w={r['w']:8.2f} h={r['h']:8.2f} pad={v['padding']} mar={v['margin']} bg={v['bg']} font={v['font'][:60]}")
        print("  --- icons ---")
        for ic in icons:
            print("   ", ic["context"], ic["cls"], ic["aria"])
            for layer in ic["layers"]:
                if layer:
                    print("        ", layer["tag"], "color=", layer["color"], "fill=", layer["fill"], layer["fontSize"], layer["fontFamily"][:20], layer["rect"])
            print("        aStyle", ic["aStyle"])
        await browser.close()


async def main():
    await run(1440, 900, "desktop")
    await run(375, 812, "mobile")


asyncio.run(main())
