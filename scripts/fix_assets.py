"""Fix assets: read icon codepoints from the live page, fetch the webfont, rename mislabelled files."""

import asyncio
import base64
import json
import re
from pathlib import Path

from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "docs" / "research" / "psypost"
PUBLIC = ROOT / "public" / "sites" / "psypost"
FONT_DIR = PUBLIC / "fonts"
IMG_DIR = PUBLIC / "images"

UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)


def safe(v):
    return str(v).encode("ascii", "backslashreplace").decode("ascii")

ICONS = """
() => {
  const out = [];
  const seen = new Set();
  for (const el of Array.from(document.querySelectorAll('i, span.jeg-icon'))) {
    const cls = typeof el.className === 'string' ? el.className.trim() : '';
    if (!cls || seen.has(cls)) continue;
    seen.add(cls);
    const cs = getComputedStyle(el, '::before');
    const r = el.getBoundingClientRect();
    out.push({
      class: cls,
      beforeContent: cs.content,
      fontFamily: getComputedStyle(el).fontFamily,
      fontSize: getComputedStyle(el).fontSize,
      rect: { x: Math.round(r.x), y: Math.round(r.y + window.scrollY), w: Math.round(r.width), h: Math.round(r.height) },
      hasSvg: !!el.querySelector('svg'),
      visible: r.width > 0 && r.height > 0,
    });
  }
  const fontFaces = [];
  for (const sheet of Array.from(document.styleSheets)) {
    let rules; try { rules = sheet.cssRules; } catch (e) { continue; }
    for (const rule of Array.from(rules || [])) {
      if (rule.constructor.name === 'CSSFontFaceRule' || rule.type === 5) {
        fontFaces.push({ family: rule.style.fontFamily, src: rule.style.src, weight: rule.style.fontWeight });
      }
    }
  }
  const rules = {};
  for (const sheet of Array.from(document.styleSheets)) {
    let list; try { list = sheet.cssRules; } catch (e) { continue; }
    for (const rule of Array.from(list || [])) {
      if (!rule.selectorText) continue;
      const m = rule.selectorText.match(/\\.(fa-[a-z0-9-]+):before/);
      if (m) rules[m[1]] = rule.style.content;
    }
  }
  return { icons: out, fontFaces, rules };
}
"""

FETCH_B64 = """
async (url) => {
  const res = await fetch(url, { credentials: 'include' });
  const buf = await res.arrayBuffer();
  let bin = '';
  const bytes = new Uint8Array(buf);
  for (let i = 0; i < bytes.length; i += 0x8000) bin += String.fromCharCode.apply(null, bytes.subarray(i, i + 0x8000));
  return { status: res.status, type: res.headers.get('content-type'), b64: btoa(bin), size: bytes.length };
}
"""


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(channel="chrome", headless=True)
        ctx = await browser.new_context(viewport={"width": 1440, "height": 900}, user_agent=UA)
        page = await ctx.new_page()
        await page.goto("https://www.psypost.org/", wait_until="domcontentloaded", timeout=60000)
        for _ in range(40):
            t = await page.title()
            if t and "just a moment" not in t.lower():
                break
            await page.wait_for_timeout(1500)
        await page.wait_for_timeout(2500)

        data = await page.evaluate(ICONS)
        (RES / "icons-used.json").write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
        print("=== font faces ===")
        for f in data["fontFaces"]:
            print("  ", safe(f["family"]), "|", safe((f["src"] or "")[:140]))

        print("=== icon elements ===")
        for i in data["icons"]:
            print(f"  {safe(i['class'])} before={safe(i['beforeContent'])} family={safe(i['fontFamily'][:40])} size={i['fontSize']} visible={i['visible']} svg={i['hasSvg']} rect={i['rect']}")
        print("=== fa rules found ===", len(data["rules"]))
        for k, v in sorted(data["rules"].items()):
            print("  ", k, "=", safe(v))

        fa_src = None
        for f in data["fontFaces"]:
            if "FontAwesome" in (f["family"] or "") and "woff2" in (f["src"] or ""):
                m = re.search(r'url\(["\']?([^"\')]+woff2[^"\')]*)["\']?\)', f["src"])
                if m:
                    fa_src = m.group(1)
                    break
        if fa_src and fa_src.startswith("/"):
            fa_src = "https://www.psypost.org" + fa_src
        print("font url:", fa_src)
        if fa_src:
            got = await page.evaluate(FETCH_B64, fa_src)
            print("font fetch:", got["status"], got["type"], got["size"])
            if got["status"] == 200:
                (FONT_DIR / "fontawesome-webfont.woff2").write_bytes(base64.b64decode(got["b64"]))
                print("wrote fontawesome-webfont.woff2")

        fav = await page.evaluate("""() => Array.from(document.querySelectorAll('link[rel*="icon"]')).map(l => ({ rel: l.rel, href: l.href, sizes: l.getAttribute('sizes'), type: l.type }))""")
        print("=== head icons ===", json.dumps(fav, ensure_ascii=False))
        for icon in fav:
            href = icon["href"]
            if not href or href.startswith("data:"):
                continue
            got = await page.evaluate(FETCH_B64, href)
            if got["status"] != 200:
                print("  skip", href[:80], got["status"])
                continue
            sizes = (icon["sizes"] or "").replace(" ", "")
            kind = "apple-touch-icon" if "apple-touch-icon" in icon["rel"] else "favicon"
            ctype = got["type"] or ""
            ext = ".webp" if "webp" in ctype else (".png" if "png" in ctype else (".ico" if "ico" in ctype else ".png"))
            name = f"{kind}-{sizes or 'default'}{ext}"
            (PUBLIC / name).write_bytes(base64.b64decode(got["b64"]))
            print("  wrote", name, got["type"], got["size"])

        await browser.close()

    # rename mislabelled images (CDN returned JPEG for .webp-looking URLs)
    renamed = []
    for f in sorted(IMG_DIR.glob("*.webp")):
        head = f.read_bytes()[:4]
        if head[:3] == b"\xff\xd8\xff":
            new = f.with_suffix(".jpg")
            f.rename(new)
            renamed.append((f.name, new.name))
    print("=== renamed to .jpg ===", len(renamed))
    for old, new in renamed:
        print("  ", old, "->", new)


asyncio.run(main())
