"""Inspect psypost.org: screenshots at several viewports plus DOM/style/asset dumps.

Usage:
  python scripts/inspect.py shots            # full-page screenshots at all viewports
  python scripts/inspect.py dom              # structural + style + asset dumps (desktop)
  python scripts/inspect.py dom-mobile       # same at 375px
"""

import asyncio
import json
import sys
from pathlib import Path

from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
REF = ROOT / "docs" / "design-references" / "psypost"
RES = ROOT / "docs" / "research" / "psypost"
REF.mkdir(parents=True, exist_ok=True)
RES.mkdir(parents=True, exist_ok=True)

UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)

VIEWPORTS = [
    ("desktop-1920", 1920, 1080, False),
    ("desktop-1440", 1440, 900, False),
    ("laptop-1280", 1280, 800, False),
    ("tablet-768", 768, 1024, False),
    ("mobile-375", 375, 812, True),
]

SCROLL_TO_BOTTOM = """
async () => {
  const step = Math.max(200, Math.floor(window.innerHeight * 0.6));
  const total = document.documentElement.scrollHeight;
  for (let y = 0; y < total + window.innerHeight; y += step) {
    window.scrollTo(0, y);
    await new Promise(r => setTimeout(r, 350));
  }
  window.scrollTo(0, 0);
  await new Promise(r => setTimeout(r, 1200));
}
"""

DOM_DUMP = """
() => {
  const round = (n) => Math.round(n * 100) / 100;
  const rectOf = (el) => {
    const r = el.getBoundingClientRect();
    return { x: round(r.x), y: round(r.y + window.scrollY), w: round(r.width), h: round(r.height) };
  };
  const txt = (el) => (el.innerText || '').replace(/\\s+/g, ' ').trim();
  const cls = (el) => (typeof el.className === 'string' ? el.className : '').trim();

  const tree = (el, depth, maxDepth) => {
    const out = {
      tag: el.tagName.toLowerCase(),
      id: el.id || undefined,
      class: cls(el) || undefined,
      rect: rectOf(el),
    };
    const t = txt(el);
    if (t && t.length < 160) out.text = t;
    if (depth < maxDepth) {
      const kids = Array.from(el.children).filter((c) => {
        const r = c.getBoundingClientRect();
        return r.width > 0 && r.height > 0;
      });
      if (kids.length) out.children = kids.map((c) => tree(c, depth + 1, maxDepth));
    } else if (el.children.length) {
      out.childCount = el.children.length;
    }
    return out;
  };

  const images = Array.from(document.querySelectorAll('img')).map((img) => {
    const r = img.getBoundingClientRect();
    const cs = getComputedStyle(img);
    return {
      src: img.currentSrc || img.src,
      srcset: img.getAttribute('srcset') || undefined,
      alt: img.getAttribute('alt') || '',
      natural: { w: img.naturalWidth, h: img.naturalHeight },
      rect: { x: round(r.x), y: round(r.y + window.scrollY), w: round(r.width), h: round(r.height) },
      objectFit: cs.objectFit,
      objectPosition: cs.objectPosition,
      borderRadius: cs.borderRadius,
      loading: img.getAttribute('loading') || undefined,
      inLink: img.closest('a') ? img.closest('a').getAttribute('href') : undefined,
    };
  });

  const svgs = Array.from(document.querySelectorAll('svg')).map((s) => {
    const r = s.getBoundingClientRect();
    return {
      viewBox: s.getAttribute('viewBox'),
      rect: { x: round(r.x), y: round(r.y + window.scrollY), w: round(r.width), h: round(r.height) },
      class: cls(s) || undefined,
      ariaLabel: s.getAttribute('aria-label') || s.getAttribute('aria-hidden') || undefined,
      markup: s.outerHTML.length < 1500 ? s.outerHTML : s.outerHTML.slice(0, 1500) + '<!--truncated-->',
    };
  });

  const videos = Array.from(document.querySelectorAll('video')).map((v) => ({
    src: v.currentSrc || v.src,
    poster: v.poster || undefined,
    autoplay: v.autoplay, loop: v.loop, muted: v.muted, controls: v.controls,
    rect: rectOf(v),
  }));

  const links = Array.from(document.querySelectorAll('a')).map((a) => ({
    text: txt(a).slice(0, 120),
    href: a.getAttribute('href'),
    class: cls(a) || undefined,
  })).filter((l) => l.text || l.href);

  const fixed = Array.from(document.querySelectorAll('body *')).filter((el) => {
    const cs = getComputedStyle(el);
    return (cs.position === 'fixed' || cs.position === 'sticky') && el.getBoundingClientRect().height > 0;
  }).map((el) => ({
    tag: el.tagName.toLowerCase(), id: el.id || undefined, class: cls(el) || undefined,
    position: getComputedStyle(el).position, rect: rectOf(el), zIndex: getComputedStyle(el).zIndex,
  }));

  const stylesheets = Array.from(document.styleSheets).map((s) => s.href || 'inline');

  const fonts = [];
  if (document.fonts && document.fonts.forEach) {
    document.fonts.forEach((f) => fonts.push({ family: f.family, weight: f.weight, style: f.style, status: f.status }));
  }

  const fontFaces = [];
  for (const sheet of Array.from(document.styleSheets)) {
    let rules;
    try { rules = sheet.cssRules; } catch (e) { continue; }
    for (const rule of Array.from(rules || [])) {
      if (rule.constructor.name === 'CSSFontFaceRule' || rule.type === 5) {
        fontFaces.push({
          family: rule.style.fontFamily,
          weight: rule.style.fontWeight,
          style: rule.style.fontStyle,
          src: rule.style.src,
        });
      }
    }
  }

  const rootVars = {};
  const rootStyle = getComputedStyle(document.documentElement);
  for (const sheet of Array.from(document.styleSheets)) {
    let rules;
    try { rules = sheet.cssRules; } catch (e) { continue; }
    for (const rule of Array.from(rules || [])) {
      if (rule.selectorText && /(^|,)\\s*:root\\b/.test(rule.selectorText)) {
        for (const prop of Array.from(rule.style)) {
          if (prop.startsWith('--')) rootVars[prop] = rule.style.getPropertyValue(prop).trim();
        }
      }
    }
  }

  return {
    url: location.href,
    title: document.title,
    viewport: { w: window.innerWidth, h: window.innerHeight, dpr: window.devicePixelRatio },
    scrollHeight: document.documentElement.scrollHeight,
    bodyStyle: {
      fontFamily: getComputedStyle(document.body).fontFamily,
      fontSize: getComputedStyle(document.body).fontSize,
      color: getComputedStyle(document.body).color,
      background: getComputedStyle(document.body).backgroundColor,
    },
    rootVars,
    stylesheets,
    fonts,
    fontFaces,
    tree: tree(document.body, 0, 7),
    images,
    svgs,
    videos,
    links,
    fixed,
  };
}
"""


async def open_page(p, width, height, is_mobile):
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
    return browser, page


async def shots():
    async with async_playwright() as p:
        for name, w, h, mobile in VIEWPORTS:
            browser, page = await open_page(p, w, h, mobile)
            await page.evaluate(SCROLL_TO_BOTTOM)
            await page.screenshot(path=str(REF / f"source-{name}-full.png"), full_page=True)
            await page.evaluate("window.scrollTo(0, 0)")
            await page.wait_for_timeout(600)
            await page.screenshot(path=str(REF / f"source-{name}-top.png"))
            print("saved", name, await page.evaluate("document.documentElement.scrollHeight"))
            await browser.close()


async def dom(width, height, is_mobile, tag):
    async with async_playwright() as p:
        browser, page = await open_page(p, width, height, is_mobile)
        await page.evaluate(SCROLL_TO_BOTTOM)
        data = await page.evaluate(DOM_DUMP)
        out = RES / f"dom-{tag}.json"
        out.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
        print("wrote", out, "images:", len(data["images"]), "links:", len(data["links"]), "fonts:", len(data["fonts"]))
        await browser.close()


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "shots"
    if mode == "shots":
        asyncio.run(shots())
    elif mode == "dom":
        asyncio.run(dom(1440, 900, False, "desktop"))
    elif mode == "dom-mobile":
        asyncio.run(dom(375, 812, True, "mobile"))
    elif mode == "dom-wide":
        asyncio.run(dom(1920, 1080, False, "wide"))
    else:
        raise SystemExit(f"unknown mode {mode}")
