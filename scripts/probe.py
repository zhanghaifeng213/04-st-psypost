import asyncio
import sys
from pathlib import Path

from playwright.async_api import async_playwright

OUT = Path(__file__).resolve().parent.parent / "docs" / "design-references" / "psypost"
OUT.mkdir(parents=True, exist_ok=True)


async def main(url: str = "https://www.psypost.org/", width: int = 1440, height: int = 900):
    async with async_playwright() as p:
        browser = await p.chromium.launch(channel="chrome", headless=True)
        ctx = await browser.new_context(
            viewport={"width": width, "height": height},
            device_scale_factor=1,
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
            ),
        )
        page = await ctx.new_page()
        await page.goto(url, wait_until="domcontentloaded", timeout=60000)
        for _ in range(30):
            title = await page.title()
            if "just a moment" not in title.lower():
                break
            await page.wait_for_timeout(2000)
        await page.wait_for_timeout(3000)
        title = await page.title()
        print("TITLE:", title)
        print("URL:", page.url)
        print("SCROLL_H:", await page.evaluate("document.documentElement.scrollHeight"))
        shot = OUT / f"probe-{width}x{height}.png"
        await page.screenshot(path=str(shot))
        print("SHOT:", shot)
        await browser.close()


if __name__ == "__main__":
    args = sys.argv[1:]
    asyncio.run(
        main(
            url=args[0] if args else "https://www.psypost.org/",
            width=int(args[1]) if len(args) > 1 else 1440,
            height=int(args[2]) if len(args) > 2 else 900,
        )
    )
