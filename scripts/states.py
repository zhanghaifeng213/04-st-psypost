"""Capture interactive states, pseudo-elements and network evidence for psypost.org.

Usage: python scripts/states.py [net|pseudo|hover|menu|search|loadmore|all]
"""

import asyncio
import json
import sys
from pathlib import Path

from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "docs" / "research" / "psypost"
REF = ROOT / "docs" / "design-references" / "psypost"
RES.mkdir(parents=True, exist_ok=True)
REF.mkdir(parents=True, exist_ok=True)

UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)

PSEUDO = """
(sel) => {
  const el = document.querySelector(sel);
  if (!el) return null;
  const out = {};
  for (const which of ['::before', '::after']) {
    const cs = getComputedStyle(el, which);
    out[which] = {
      content: cs.content,
      position: cs.position,
      display: cs.display,
      width: cs.width,
      height: cs.height,
      top: cs.top,
      left: cs.left,
      right: cs.right,
      bottom: cs.bottom,
      backgroundColor: cs.backgroundColor,
      backgroundImage: cs.backgroundImage,
      borderTopWidth: cs.borderTopWidth,
      borderTopColor: cs.borderTopColor,
      borderBottomWidth: cs.borderBottomWidth,
      borderBottomColor: cs.borderBottomColor,
      transform: cs.transform,
      opacity: cs.opacity,
      zIndex: cs.zIndex,
    };
  }
  return out;
}
"""

HOVER_PROPS = ["color", "backgroundColor", "borderColor", "boxShadow", "opacity", "textDecoration", "transform"]

HOVER_STATE = """
({ sel, props }) => {
  const el = document.querySelector(sel);
  if (!el) return null;
  const cs = getComputedStyle(el);
  const r = el.getBoundingClientRect();
  const o = { rect: { x: Math.round(r.x), y: Math.round(r.y + window.scrollY), w: Math.round(r.width), h: Math.round(r.height) } };
  for (const p of props) o[p] = cs[p];
  return o;
}
"""

MOBILE_MENU = """
() => {
  const w = document.querySelector('.jeg_mobile_wrapper');
  if (!w) return null;
  const r = w.getBoundingClientRect();
  const cs = getComputedStyle(w);
  const links = Array.from(w.querySelectorAll('a')).map((a) => ({
    text: (a.innerText || '').replace(/\\s+/g, ' ').trim(),
    href: a.getAttribute('href'),
    class: a.className,
  }));
  return {
    rect: { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height) },
    opacity: cs.opacity,
    transform: cs.transform,
    background: cs.backgroundColor,
    links,
    html: w.innerHTML.slice(0, 12000),
  };
}
"""

SEARCH_STATE = """
() => {
  const form = document.querySelector('.jeg_search_form');
  const input = document.querySelector('.jeg_search_input');
  const btn = document.querySelector('.jeg_search_button');
  const wrap = document.querySelector('.jeg_search_wrapper');
  const box = (el) => { if (!el) return null; const r = el.getBoundingClientRect(); const cs = getComputedStyle(el); return { x: Math.round(r.x), y: Math.round(r.y + window.scrollY), w: Math.round(r.width), h: Math.round(r.height), opacity: cs.opacity, background: cs.backgroundColor, boxShadow: cs.boxShadow, border: cs.border, zIndex: cs.zIndex }; };
  return {
    wrapperClass: wrap ? wrap.className : null,
    form: box(form),
    input: box(input),
    button: box(btn),
    placeholder: input ? input.placeholder : null,
  };
}
"""


async def open(p, width, height, mobile, requests=None):
    browser = await p.chromium.launch(channel="chrome", headless=True)
    ctx = await browser.new_context(
        viewport={"width": width, "height": height},
        device_scale_factor=2 if mobile else 1,
        is_mobile=mobile,
        has_touch=mobile,
        user_agent=UA,
    )
    page = await ctx.new_page()
    if requests is not None:
        page.on("request", lambda r: requests.append({
            "url": r.url,
            "type": r.resource_type,
        }))
    await page.goto("https://www.psypost.org/", wait_until="domcontentloaded", timeout=60000)
    for _ in range(30):
        if "just a moment" not in (await page.title()).lower():
            break
        await page.wait_for_timeout(2000)
    await page.wait_for_timeout(2500)
    return browser, page


async def mode_net():
    reqs = []
    async with async_playwright() as p:
        browser, page = await open(p, 1440, 900, False, reqs)
        await page.wait_for_timeout(3000)
        await browser.close()
    (RES / "network-desktop.json").write_text(json.dumps(reqs, indent=1, ensure_ascii=False), encoding="utf-8")
    by_type = {}
    for r in reqs:
        by_type.setdefault(r["type"], []).append(r["url"])
    for t, urls in sorted(by_type.items()):
        print(f"== {t} ({len(urls)}) ==")
        for u in urls[:25]:
            print("   ", u[:160])


async def mode_pseudo():
    selectors = [
        ".jeg_block_loadmore a", ".jeg_block_loadmore", ".jeg_post_title a", ".jeg_post_category a",
        ".jeg_main_menu > li > a", ".jeg_button_1 a", ".jeg_logo .site-title a",
        ".jeg_meta_date a", ".jeg_thumb", ".thumbnail-container", ".jeg_post",
        ".jeg_footer_secondary", ".widget_nav_menu ul li a", ".jeg_social_icon_block a",
        ".jeg_search_toggle", ".jeg_search_form", ".jeg_nav_right",
    ]
    async with async_playwright() as p:
        browser, page = await open(p, 1440, 900, False)
        out = {}
        for sel in selectors:
            out[sel] = await page.evaluate(PSEUDO, sel)
        (RES / "pseudo-desktop.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
        for sel, v in out.items():
            if not v:
                print(sel, "=> missing")
                continue
            for which, st in v.items():
                if st["content"] not in ("none", "normal", None):
                    print(f"{sel} {which}: " + " | ".join(f"{k}={val}" for k, val in st.items() if val not in ("none", "normal", "auto", "0px", "rgba(0, 0, 0, 0)", "")))
        await browser.close()


async def mode_hover():
    targets = [
        (".jeg_main_menu > li > a", "nav"),
        (".jeg_button_1 a", "join"),
        (".jeg_button_2 a", "account"),
        (".jeg_post_title a", "title"),
        (".jeg_post_category a", "category"),
        (".jeg_meta_date a", "date"),
        (".jeg_block_loadmore a", "loadmore"),
        (".widget_nav_menu ul li a", "footerlink"),
        (".jeg_social_icon_block a i", "social"),
        (".jeg_search_toggle", "search"),
    ]
    async with async_playwright() as p:
        browser, page = await open(p, 1440, 900, False)
        out = {}
        for sel, name in targets:
            before = await page.evaluate(HOVER_STATE, {"sel": sel, "props": HOVER_PROPS})
            if not before:
                out[name] = {"selector": sel, "missing": True}
                continue
            await page.hover(sel)
            await page.wait_for_timeout(500)
            after = await page.evaluate(HOVER_STATE, {"sel": sel, "props": HOVER_PROPS})
            out[name] = {"selector": sel, "before": before, "after": after}
            if name == "title":
                await page.screenshot(path=str(REF / "state-hover-title-desktop.png"))
            if name == "nav":
                await page.screenshot(path=str(REF / "state-hover-nav-desktop.png"))
            await page.mouse.move(5, 400)
            await page.wait_for_timeout(200)
        (RES / "hover-desktop.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
        for name, v in out.items():
            if v.get("missing"):
                print(name, "missing", v["selector"])
                continue
            diffs = {k: (v["before"][k], v["after"][k]) for k in HOVER_PROPS if v["before"][k] != v["after"][k]}
            print(f"{name} ({v['selector']}): changed={diffs or 'NONE'}")
        await browser.close()


async def mode_menu():
    async with async_playwright() as p:
        browser, page = await open(p, 375, 812, True)
        toggle = page.locator(".jeg_mobile_wrapper, .jeg_menu_toggle, a[aria-label*='Menu'], .jeg_nav_item a").first
        # find the visible hamburger
        html = await page.evaluate("""() => Array.from(document.querySelectorAll('a,button')).filter(e => /menu/i.test(e.getAttribute('aria-label') || '') || /menu/i.test(e.className)).map(e => ({ tag: e.tagName, cls: e.className, label: e.getAttribute('aria-label'), rect: (() => { const r = e.getBoundingClientRect(); return [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)]; })() }))""")
        print("menu candidates:", json.dumps(html, ensure_ascii=False))
        clicked = None
        for cand in html:
            if cand["rect"][2] > 0 and cand["rect"][1] < 80:
                sel = f"{cand['tag'].lower()}[class='{cand['cls']}']"
                try:
                    await page.locator(sel).first.click(timeout=3000)
                    clicked = cand
                    break
                except Exception as e:
                    print("click failed", cand, e)
        print("clicked:", clicked)
        await page.wait_for_timeout(900)
        state = await page.evaluate(MOBILE_MENU)
        (RES / "mobile-menu.json").write_text(json.dumps(state, indent=1, ensure_ascii=False), encoding="utf-8")
        await page.screenshot(path=str(REF / "state-mobile-menu-open.png"))
        if state:
            print("wrapper rect/opacity:", state["rect"], state["opacity"], state["transform"])
            for l in state["links"]:
                print("   link:", l["text"][:60], "->", l["href"], "[", l["class"], "]")
        await browser.close()


async def mode_search():
    for tag, w, h, mobile in (("desktop", 1440, 900, False), ("mobile", 375, 812, True)):
        async with async_playwright() as p:
            browser, page = await open(p, w, h, mobile)
            await page.click(".jeg_search_toggle")
            await page.wait_for_timeout(900)
            state = await page.evaluate(SEARCH_STATE)
            (RES / f"search-{tag}.json").write_text(json.dumps(state, indent=1, ensure_ascii=False), encoding="utf-8")
            await page.screenshot(path=str(REF / f"state-search-open-{tag}.png"))
            print(tag, json.dumps(state, ensure_ascii=False))
            await browser.close()


async def mode_loadmore():
    async with async_playwright() as p:
        browser, page = await open(p, 1440, 900, False)
        before = await page.evaluate("""() => ({ posts: document.querySelectorAll('.jeg_post').length, height: document.documentElement.scrollHeight, url: location.href })""")
        await page.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)")
        await page.wait_for_timeout(800)
        await page.screenshot(path=str(REF / "state-loadmore-before.png"))
        await page.click(".jeg_block_loadmore a")
        await page.wait_for_timeout(4000)
        after = await page.evaluate("""() => ({ posts: document.querySelectorAll('.jeg_post').length, height: document.documentElement.scrollHeight, url: location.href, btnText: (document.querySelector('.jeg_block_loadmore a') || {}).innerText, btnClass: (document.querySelector('.jeg_block_loadmore') || {}).className })""")
        await page.screenshot(path=str(REF / "state-loadmore-after.png"))
        new_posts = await page.evaluate("""() => Array.from(document.querySelectorAll('.jeg_post')).slice(15).map(p => ({ title: (p.querySelector('.jeg_post_title a') || {}).innerText, cat: (p.querySelector('.jeg_post_category a') || {}).innerText, date: (p.querySelector('.jeg_meta_date a') || {}).innerText, img: (p.querySelector('img') || {}).currentSrc }))""")
        (RES / "loadmore.json").write_text(json.dumps({"before": before, "after": after, "newPosts": new_posts}, indent=1, ensure_ascii=False), encoding="utf-8")
        print("before:", before)
        print("after:", after)
        print("new posts:", len(new_posts))
        for np in new_posts[:6]:
            print("   ", np["cat"], "|", np["title"][:70], "|", np["date"])
        await browser.close()


MODES = {
    "net": mode_net,
    "pseudo": mode_pseudo,
    "hover": mode_hover,
    "menu": mode_menu,
    "search": mode_search,
    "loadmore": mode_loadmore,
}

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode == "all":
        for name in ("net", "pseudo", "hover", "menu", "search", "loadmore"):
            print(f"\n########## {name} ##########")
            asyncio.run(MODES[name]())
    else:
        asyncio.run(MODES[mode]())
