"""Retry remaining assets with pacing and multiple transports."""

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
IMG_HEADERS = {
    "referer": "https://www.psypost.org/",
    "accept": "image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8",
    "accept-language": "en-US,en;q=0.9",
    "sec-fetch-dest": "image",
    "sec-fetch-mode": "no-cors",
    "sec-fetch-site": "same-origin",
}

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


async def grab(page, ctx, urls):
    """Try every transport for the first url that works."""
    for attempt in range(4):
        for url in urls:
            got = await page.evaluate(FETCH_B64, url)
            if got["status"] == 200 and got["size"] > 500:
                return base64.b64decode(got["b64"]), got["type"], url
            try:
                res = await ctx.request.get(url, headers=IMG_HEADERS, timeout=30000)
                if res.status == 200:
                    body = await res.body()
                    if len(body) > 500:
                        return body, res.headers.get("content-type"), url
            except Exception:  # noqa: BLE001
                pass
        await page.wait_for_timeout(4000 * (attempt + 1))
    return None, None, None


async def main():
    cards = json.loads((RES / "content-2.json").read_text(encoding="utf-8"))
    amap = json.loads((RES / "asset-map.json").read_text(encoding="utf-8"))

    jobs = []
    for i, card in enumerate(cards):
        src = card["image"]
        name = f"p2-{i:02d}-" + origin_of(src).rsplit("/", 1)[-1]
        dest = IMG_DIR / name
        if dest.exists():
            continue
        jobs.append(("image", src, [origin_of(src), src], dest, f"public/sites/psypost/images/{name}"))

    icons = [
        ("icon", "https://sp-ao.shortpixel.ai/client/to_webp,q_glossy,ret_img,w_32,h_32/https://www.psypost.org/wp-content/uploads/2022/03/cropped-PsyPost-blue-brain-logo-no-name-32x32.png", "favicon-32x32.png"),
        ("icon", "https://sp-ao.shortpixel.ai/client/to_webp,q_glossy,ret_img,w_192,h_192/https://www.psypost.org/wp-content/uploads/2022/03/cropped-PsyPost-blue-brain-logo-no-name-192x192.png", "favicon-192x192.png"),
        ("icon", "https://sp-ao.shortpixel.ai/client/to_webp,q_glossy,ret_img,w_180,h_180/https://www.psypost.org/wp-content/uploads/2022/03/cropped-PsyPost-blue-brain-logo-no-name-180x180.png", "apple-touch-icon-180x180.png"),
    ]
    for kind, src, name in icons:
        dest = PUBLIC / name
        if dest.exists():
            continue
        jobs.append((kind, src, [origin_of(src), src], dest, f"public/sites/psypost/{name}"))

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

        for kind, src, urls, dest, local in jobs:
            body, ctype, used = await grab(page, ctx, urls)
            if body is None:
                print("FAILED", dest.name)
                continue
            dest.write_bytes(body)
            print("ok", dest.name, ctype, len(body), "via", used[:70])
            amap.append({
                "kind": kind,
                "source": src,
                "fetched": used,
                "local": local,
                "status": 200,
                "contentType": ctype,
                "bytes": len(body),
            })
            await page.wait_for_timeout(2500)

        await browser.close()

    (RES / "asset-map.json").write_text(json.dumps(amap, indent=1, ensure_ascii=False), encoding="utf-8")
    print("asset-map entries:", len(amap))


asyncio.run(main())
