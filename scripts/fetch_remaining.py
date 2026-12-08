"""Fetch remaining assets: page-2 card images, favicons, jegicon.woff."""

import asyncio
import base64
import json
import re
from pathlib import Path

from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "docs" / "research" / "psypost"
PUBLIC = ROOT / "public" / "sites" / "psypost"
IMG_DIR = PUBLIC / "images"
FONT_DIR = PUBLIC / "fonts"

UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)

FETCH_B64 = """
async (url) => {
  try {
    const res = await fetch(url, { credentials: 'include' });
    const buf = await res.arrayBuffer();
    let bin = '';
    const bytes = new Uint8Array(buf);
    for (let i = 0; i < bytes.length; i += 0x8000) bin += String.fromCharCode.apply(null, bytes.subarray(i, i + 0x8000));
    return { status: res.status, type: res.headers.get('content-type'), b64: btoa(bin), size: bytes.length };
  } catch (e) {
    return { status: 0, type: null, b64: '', size: 0, error: String(e) };
  }
}
"""


def slug(url: str) -> str:
    name = url.rsplit("/", 1)[-1]
    name = re.sub(r"[^A-Za-z0-9._-]+", "-", name)
    return name


async def main():
    cards = json.loads((RES / "content-2.json").read_text(encoding="utf-8"))
    amap = json.loads((RES / "asset-map.json").read_text(encoding="utf-8"))
    known = {a["source"] for a in amap}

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
        await page.wait_for_timeout(2000)

        # --- page 2 images (CDN, cross origin -> context request) ---
        for i, card in enumerate(cards):
            url = card["image"]
            if url in known:
                continue
            name = f"p2-{i:02d}-{slug(url)}"
            dest = IMG_DIR / name
            if dest.exists():
                continue
            ok = False
            for attempt in range(3):
                try:
                    res = await ctx.request.get(url, timeout=30000)
                    if res.status == 200:
                        body = await res.body()
                        dest.write_bytes(body)
                        amap.append({
                            "kind": "image",
                            "source": url,
                            "local": f"public/sites/psypost/images/{name}",
                            "status": 200,
                            "contentType": res.headers.get("content-type"),
                            "bytes": len(body),
                        })
                        print("image", name, res.headers.get("content-type"), len(body))
                        ok = True
                        break
                except Exception as exc:  # noqa: BLE001
                    print("  retry", name, type(exc).__name__)
                    await page.wait_for_timeout(1200)
            if not ok:
                print("FAILED image", url)
            known.add(url)

        # --- favicons (same origin -> page fetch) ---
        icons = await page.evaluate(
            """() => Array.from(document.querySelectorAll('link[rel*="icon"]')).map(l => ({ rel: l.rel, href: l.href, sizes: l.getAttribute('sizes') }))"""
        )
        print("head icons:", json.dumps(icons, ensure_ascii=False))
        for icon in icons:
            href = icon["href"]
            if not href or href.startswith("data:"):
                continue
            sizes = (icon["sizes"] or "").replace(" ", "")
            kind = "apple-touch-icon" if "apple-touch-icon" in icon["rel"] else "favicon"
            ext = ".ico" if href.lower().endswith(".ico") else ".png"
            name = f"{kind}-{sizes or 'default'}{ext}"
            dest = PUBLIC / name
            got = await page.evaluate(FETCH_B64, href)
            if got["status"] != 200:
                print("  skip", href[:90], got["status"], got.get("error"))
                continue
            dest.write_bytes(base64.b64decode(got["b64"]))
            print("wrote", name, got["type"], got["size"])
            amap.append({
                "kind": "icon",
                "source": href,
                "local": f"public/sites/psypost/{name}",
                "status": 200,
                "contentType": got["type"],
                "bytes": got["size"],
            })

        # --- jegicon.woff ---
        font_urls = await page.evaluate(
            """() => {
              const out = [];
              for (const sheet of Array.from(document.styleSheets)) {
                let rules; try { rules = sheet.cssRules; } catch (e) { continue; }
                for (const rule of Array.from(rules || [])) {
                  if (rule.type === 5 || rule.constructor.name === 'CSSFontFaceRule') {
                    out.push({ family: rule.style.fontFamily, src: rule.style.src });
                  }
                }
              }
              return out;
            }"""
        )
        for f in font_urls:
            if "jegicon" not in (f["family"] or "").lower():
                continue
            m = re.search(r'url\(["\']?([^"\')]+)["\']?\)', f["src"] or "")
            if not m:
                continue
            url = m.group(1)
            if url.startswith("/"):
                url = "https://www.psypost.org" + url
            print("jegicon url:", url)
            got = await page.evaluate(FETCH_B64, url)
            print("jegicon fetch:", got["status"], got["type"], got["size"], got.get("error"))
            if got["status"] == 200 and got["size"] > 1000:
                name = url.rsplit("/", 1)[-1]
                (FONT_DIR / name).write_bytes(base64.b64decode(got["b64"]))
                print("wrote", name)
                amap.append({
                    "kind": "font",
                    "source": url,
                    "local": f"public/sites/psypost/fonts/{name}",
                    "status": 200,
                    "contentType": got["type"],
                    "bytes": got["size"],
                })
            break

        await browser.close()

    (RES / "asset-map.json").write_text(json.dumps(amap, indent=1, ensure_ascii=False), encoding="utf-8")
    print("asset-map entries:", len(amap))


asyncio.run(main())
