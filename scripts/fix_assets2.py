"""Download favicons + jegicon via the browser request context, and fix asset files."""

import asyncio
import json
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

JEGICON = "https://www.psypost.org/wp-content/themes/jnews/assets/fonts/jegicon/fonts/jegicon.woff"


async def get_with_retry(ctx, url, tries=5):
    last = None
    for i in range(tries):
        try:
            resp = await ctx.request.get(url, timeout=30000)
            body = await resp.body()
            return resp.status, dict(resp.headers), body
        except Exception as e:  # noqa: BLE001
            last = e
            await asyncio.sleep(1.5 * (i + 1))
    print("  failed after retries:", url[:100], last)
    return None, None, None


async def main():
    extra = []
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

        icons = await page.evaluate("""() => Array.from(document.querySelectorAll('link[rel*="icon"]')).map(l => ({ rel: l.rel, href: l.href, sizes: l.getAttribute('sizes') }))""")
        for icon in icons:
            href = icon["href"]
            if not href or href.startswith("data:"):
                continue
            status, headers, body = await get_with_retry(ctx, href)
            if status != 200 or not body:
                continue
            ctype = (headers or {}).get("content-type", "")
            ext = ".webp" if "webp" in ctype else (".png" if "png" in ctype else (".ico" if "ico" in ctype else ".png"))
            kind = "apple-touch-icon" if "apple-touch-icon" in icon["rel"] else "favicon"
            sizes = (icon["sizes"] or "180x180").replace(" ", "")
            name = f"{kind}-{sizes}{ext}"
            (PUBLIC / name).write_bytes(body)
            extra.append({"kind": "favicon", "source": href, "local": f"public/sites/psypost/{name}", "contentType": ctype, "bytes": len(body)})
            print("wrote", name, ctype, len(body))

        status, headers, body = await get_with_retry(ctx, JEGICON)
        if status == 200 and body and body[:4] == b"wOFF":
            (FONT_DIR / "jegicon.woff").write_bytes(body)
            extra.append({"kind": "font", "source": JEGICON, "local": "public/sites/psypost/fonts/jegicon.woff", "contentType": (headers or {}).get("content-type"), "bytes": len(body)})
            print("wrote jegicon.woff", len(body))
        else:
            print("jegicon not fetched", status, (headers or {}).get("content-type") if headers else None)

        await browser.close()

    bogus = FONT_DIR / "font-awesome.min.css"
    if bogus.exists() and bogus.read_bytes()[:15].lower().startswith(b"<!doctype html"):
        bogus.unlink()
        print("removed bogus font-awesome.min.css (was a challenge page)")

    stale = PUBLIC / "favicon.png"
    if stale.exists():
        stale.unlink()
        print("removed stale favicon.png")

    renamed = []
    for f in sorted(IMG_DIR.glob("*.webp")):
        if f.read_bytes()[:3] == b"\xff\xd8\xff":
            new = f.with_suffix(".jpg")
            f.rename(new)
            renamed.append({"from": f.name, "to": new.name})
    print("renamed to .jpg:", len(renamed))

    amap_path = RES / "asset-map.json"
    amap = json.loads(amap_path.read_text(encoding="utf-8")) if amap_path.exists() else []
    amap = [e for e in amap if e.get("local") != "public/sites/psypost/fonts/font-awesome.min.css"]
    for entry in amap:
        if entry.get("kind") == "image" and entry["local"].endswith(".webp"):
            entry["local"] = entry["local"][:-5] + ".jpg"
            entry["contentType"] = "image/jpeg"
    amap.extend(extra)
    amap_path.write_text(json.dumps(amap, indent=1, ensure_ascii=False), encoding="utf-8")
    print("asset-map entries:", len(amap))


asyncio.run(main())
