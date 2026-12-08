"""Dump computed styles for the mobile slide-out menu and mobile search popup."""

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
  const pick = (el, props) => {
    if (!el) return null;
    const cs = getComputedStyle(el);
    const r = el.getBoundingClientRect();
    const out = { rect: { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height) } };
    for (const p of props) out[p] = cs[p];
    return out;
  };
  const P = ['fontFamily','fontSize','fontWeight','lineHeight','letterSpacing','textTransform','color','backgroundColor','padding','margin','borderBottom','borderTop','borderRadius','boxShadow','textAlign','display','width','height','opacity','position','top','left','right','bottom','zIndex','transition','float','textDecoration'];
  const q = (s) => document.querySelector(s);
  const res = {};
  res.wrapper = pick(q('.jeg_mobile_wrapper'), P);
  res.navWrap = pick(q('.jeg_mobile_wrapper .nav_wrap'), P);
  res.itemMain = pick(q('.jeg_mobile_wrapper .item_main'), P);
  res.itemBottom = pick(q('.jeg_mobile_wrapper .item_bottom'), P);
  res.asideItem = pick(q('.jeg_mobile_wrapper .jeg_aside_item'), P);
  res.buttonDrawer = pick(q('.jeg_mobile_wrapper .jeg_button_drawer'), P);
  res.subscribe = pick(q('.jeg_mobile_wrapper .jeg_button_drawer a'), P);
  res.subscribeIcon = pick(q('.jeg_mobile_wrapper .jeg_button_drawer a i'), P);
  res.ul = pick(q('.jeg_mobile_wrapper ul.jeg_mobile_menu'), P);
  res.li = pick(q('.jeg_mobile_wrapper ul.jeg_mobile_menu li'), P);
  res.liA = pick(q('.jeg_mobile_wrapper ul.jeg_mobile_menu li a'), P);
  res.liFirst = pick(q('.jeg_mobile_wrapper ul.jeg_mobile_menu li:first-child'), P);
  res.liLast = pick(q('.jeg_mobile_wrapper ul.jeg_mobile_menu li:last-child'), P);
  res.liAFirst = pick(q('.jeg_mobile_wrapper ul.jeg_mobile_menu li:first-child a'), P);
  res.socials = pick(q('.jeg_mobile_wrapper .socials_widget'), P);
  res.socialA = pick(q('.jeg_mobile_wrapper .socials_widget a'), P);
  res.socialI = pick(q('.jeg_mobile_wrapper .socials_widget a i'), P);
  res.copyright = pick(q('.jeg_mobile_wrapper .jeg_aside_copyright'), P);
  res.copyrightP = pick(q('.jeg_mobile_wrapper .jeg_aside_copyright p'), P);
  res.close = pick(q('.jeg_menu_close'), P);
  res.closeIcon = pick(q('.jeg_menu_close i'), P);
  res.overlay = pick(q('.jeg_bg_overlay'), P);
  res.socialsList = Array.from(document.querySelectorAll('.jeg_mobile_wrapper .socials_widget a')).map(a => {
    const i = a.querySelector('i, span.jeg-icon');
    const cs = getComputedStyle(i);
    const r = a.getBoundingClientRect();
    const ir = i.getBoundingClientRect();
    return {
      cls: a.className,
      aria: a.getAttribute('aria-label'),
      color: cs.color,
      fontSize: cs.fontSize,
      lineHeight: cs.lineHeight,
      fontFamily: cs.fontFamily,
      aRect: { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height) },
      iRect: { x: Math.round(ir.x), y: Math.round(ir.y), w: Math.round(ir.width), h: Math.round(ir.height) },
      marginRight: getComputedStyle(a).marginRight,
      bg: getComputedStyle(a).backgroundColor,
    };
  });
  res.liList = Array.from(document.querySelectorAll('.jeg_mobile_wrapper ul.jeg_mobile_menu li')).map(li => {
    const r = li.getBoundingClientRect();
    const cs = getComputedStyle(li);
    const a = li.querySelector('a');
    const ar = a.getBoundingClientRect();
    const acs = getComputedStyle(a);
    return {
      text: a.textContent.trim(),
      liRect: { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height) },
      aRect: { x: Math.round(ar.x), y: Math.round(ar.y), w: Math.round(ar.width), h: Math.round(ar.height) },
      liBorderBottom: cs.borderBottomWidth + ' ' + cs.borderBottomStyle + ' ' + cs.borderBottomColor,
      liPadding: cs.padding,
      liMargin: cs.margin,
      aFont: acs.fontSize + '/' + acs.lineHeight + ' ' + acs.fontWeight + ' ' + acs.color,
      aPadding: acs.padding,
    };
  });
  return res;
}
"""


async def main():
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
        await page.wait_for_timeout(900)
        data = await page.evaluate(PROBE)
        (RES / "mobile-menu-styles.json").write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
        for k, v in data.items():
            if k in ("socialsList", "liList"):
                continue
            print("==", k)
            print("   ", json.dumps(v, ensure_ascii=False)[:700])
        print("== socials")
        for s in data["socialsList"]:
            print("   ", json.dumps(s, ensure_ascii=False)[:320])
        print("== li")
        for s in data["liList"]:
            print("   ", json.dumps(s, ensure_ascii=False)[:320])
        await browser.close()


asyncio.run(main())
