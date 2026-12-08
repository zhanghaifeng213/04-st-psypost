"""Fetch page-2 card images and favicons from the origin (shortpixel CDN is now erroring)."""

import asyncio
import base64
import json
from pathlib import Path

from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "docs" / "research" / "psypost"
PUBLIC = ROOT / "public" / "sites" / "psypost"
IMG_DIR = PUBLIC / "images"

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


def origin_of(url: str) -> str:
    idx = url.find("https://www.psypost.org", 10)
    return url[idx:] if idx > 0 else url


async def main():
    cards = json.loads((RES / "content-2.json").read_text(encoding="utf-8"))
    amap = json.loads((RES / "asset-map.json").read_text(encoding="utf-8"))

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

        for i, card in enumerate(cards):
            src = card["image"]
            url = origin_of(src)
            name = f"p2-{i:02d}-" + url.rsplit("/", 1)[-1]
            dest = IMG_DIR / name
            if dest.exists():
                continue
            got = await page.evaluate(FETCH_B64, url)
            if got["status"] != 200:
                print("FAIL", name, got["status"], got.get("error"))
                continue
            dest.write_bytes(base64.b64decode(got["b64"]))
            print("image", name, got["type"], got["size"])
            amap.append({
                "kind": "image",
                "source": src,
                "origin": url,
                "local": f"public/sites/psypost/images/{name}",
                "status": 200,
                "contentType": got["type"],
                "bytes": got["size"],
            })

        icons = await page.evaluate(
            """() => Array.from(document.querySelectorAll('link[rel*="icon"]')).map(l => ({ rel: l.rel, href: l.href, sizes: l.getAttribute('sizes') }))"""
        )
        for icon in icons:
            src = icon["href"]
            url = origin_of(src)
            sizes = (icon["sizes"] or "180x180" if "apple" in icon["rel"] else icon["sizes"] or "default").replace(" ", "")
            kind = "apple-touch-icon" if "apple-touch-icon" in icon["rel"] else "favicon"
            name = f"{kind}-{sizes}.png"
            dest = PUBLIC / name
            got = await page.evaluate(FETCH_B64, url)
            if got["status"] != 200:
                print("FAIL icon", name, got["status"], got.get("error"))
                continue
            dest.write_bytes(base64.b64decode(got["b64"]))
            print("icon", name, got["type"], got["size"])
            amap.append({
                "kind": "icon",
                "source": src,
                "origin": url,
                "local": f"public/sites/psypost/{name}",
                "status": 200,
                "contentType": got["type"],
                "bytes": got["size"],
            })

        await browser.close()

    (RES / "asset-map.json").write_text(json.dumps(amap, indent=1, ensure_ascii=False), encoding="utf-8")
    print("asset-map entries:", len(amap))


asyncio.run(main())
