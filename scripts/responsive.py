"""Responsive sweep: layout metrics at many viewport widths."""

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

WIDTHS = [1920, 1600, 1440, 1280, 1170, 1100, 1024, 960, 900, 820, 768, 640, 480, 414, 375, 320]

PROBE = """
() => {
  const round = (n) => Math.round(n * 100) / 100;
  const q = (sel) => document.querySelector(sel);
  const rect = (el) => { if (!el) return null; const r = el.getBoundingClientRect(); return { x: round(r.x), y: round(r.y + window.scrollY), w: round(r.width), h: round(r.height) }; };
  const visible = (el) => { if (!el) return false; const r = el.getBoundingClientRect(); const cs = getComputedStyle(el); return r.width > 0 && r.height > 0 && cs.display !== 'none' && cs.visibility !== 'hidden' && Number(cs.opacity) > 0; };
  const prop = (sel, name) => { const el = q(sel); return el ? getComputedStyle(el)[name] : null; };

  const posts = Array.from(document.querySelectorAll('.jeg_post'));
  const xs = Array.from(new Set(posts.map((p) => Math.round(p.getBoundingClientRect().x)))).sort((a, b) => a - b);
  const ys = Array.from(new Set(posts.map((p) => Math.round(p.getBoundingClientRect().y)))).sort((a, b) => a - b);
  const footerCols = Array.from(document.querySelectorAll('.footer_column')).map((c) => rect(c));
  const toggles = Array.from(document.querySelectorAll('.jeg_search_toggle'));

  return {
    vw: window.innerWidth,
    scrollH: document.documentElement.scrollHeight,
    headerH: rect(q('.jeg_header')) ? rect(q('.jeg_header')).h : null,
    topbarContainer: rect(q('.jeg_topbar .container')),
    blockContainer: rect(q('.jeg_block_container')),
    postCount: posts.length,
    columnXs: xs,
    rowYs: ys,
    post: posts[0] ? rect(posts[0]) : null,
    postPadding: prop('.jeg_post', 'padding'),
    postMargin: prop('.jeg_post', 'margin'),
    thumb: rect(q('.jeg_thumb')),
    thumbImg: rect(q('.jeg_thumb img')),
    content: rect(q('.jeg_postblock_content')),
    contentMargin: prop('.jeg_postblock_content', 'margin'),
    contentPadding: prop('.jeg_postblock_content', 'padding'),
    desktopMenuVisible: visible(q('.jeg_main_menu')),
    mobileToggleVisible: visible(q('.toggle_btn.jeg_mobile_toggle')),
    searchToggles: toggles.map((t) => ({ visible: visible(t), rect: rect(t) })),
    joinVisible: visible(q('.jeg_button_1 a')),
    accountVisible: visible(q('.jeg_button_2 a')),
    logoRect: rect(q('.jeg_logo .site-title a')),
    logoFontSize: prop('.jeg_logo .site-title a', 'fontSize'),
    navFontSize: prop('.jeg_main_menu > li > a', 'fontSize'),
    titleFontSize: prop('.jeg_post_title a', 'fontSize'),
    catFontSize: prop('.jeg_post_category a', 'fontSize'),
    dateFontSize: prop('.jeg_meta_date a', 'fontSize'),
    loadMore: rect(q('.jeg_block_loadmore a')),
    loadMoreWidth: prop('.jeg_block_loadmore a', 'width'),
    footerCols,
    footerPrimaryPadding: prop('.jeg_footer_primary', 'padding'),
    footerSecondary: rect(q('.jeg_footer_secondary')),
    socialBlock: rect(q('.jeg_social_icon_block')),
    copyright: rect(q('.footer_right .copyright')),
  };
}
"""


async def settle(page):
    for _ in range(40):
        try:
            title = await page.title()
        except Exception:
            title = ""
        if title and "just a moment" not in title.lower():
            return True
        await page.wait_for_timeout(1500)
    return False


async def load(p, width):
    browser = await p.chromium.launch(channel="chrome", headless=True)
    ctx = await browser.new_context(viewport={"width": width, "height": 900}, user_agent=UA)
    page = await ctx.new_page()
    await page.goto("https://www.psypost.org/", wait_until="domcontentloaded", timeout=60000)
    for _ in range(40):
        try:
            title = await page.title()
        except Exception:
            title = ""
        if title and "just a moment" not in title.lower():
            break
        await page.wait_for_timeout(1500)
    await page.wait_for_timeout(2200)
    ready = await page.evaluate("document.querySelectorAll('.jeg_post').length")
    return browser, page, ready


async def main():
    async with async_playwright() as p:
        results = []
        for w in WIDTHS:
            browser, page, ready = await load(p, w)
            if not ready:
                print(f"w={w}: page not ready (posts={ready}), retrying once")
                await browser.close()
                browser, page, ready = await load(p, w)
            if not ready:
                print(f"w={w}: still not ready, skipping")
                await browser.close()
                continue
            data = await page.evaluate(PROBE)
            results.append(data)
            bc = data["blockContainer"]
            po = data["post"]
            lm = data["loadMore"]
            print(
                f"w={w:5d} hdr={data['headerH']} block={bc['w'] if bc else '-'}@{bc['x'] if bc else '-'} "
                f"cols={len(data['columnXs'])} xs={data['columnXs']} "
                f"post={po['w'] if po else '-'}x{po['h'] if po else '-'} pad={data['postPadding']} "
                f"menu={data['desktopMenuVisible']} burger={data['mobileToggleVisible']} join={data['joinVisible']} "
                f"logo={data['logoFontSize']} nav={data['navFontSize']} title={data['titleFontSize']} cat={data['catFontSize']} "
                f"loadmore={lm['w'] if lm else '-'} scrollH={data['scrollH']}"
            )
            print(f"        thumbImg={data['thumbImg']} content={data['content']} cMargin={data['contentMargin']} cPad={data['contentPadding']}")
            print(f"        footerCols={data['footerCols']} searchToggles={data['searchToggles']}")
            await browser.close()
        (RES / "responsive.json").write_text(json.dumps(results, indent=1, ensure_ascii=False), encoding="utf-8")


asyncio.run(main())
