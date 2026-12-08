"""Determine which fonts actually render (declared families vs. real fallback)."""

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
  const measure = (text, font) => {
    const c = document.createElement('canvas').getContext('2d');
    c.font = font;
    return Math.round(c.measureText(text).width * 100) / 100;
  };
  const sample = 'Women perceive rivals as more flirtatious';
  const logo = 'PsyPost';
  const stacks = {
    siteTitle: '700 16px Archivo, Helvetica, Arial, sans-serif',
    arial: '700 16px Arial',
    helvetica: '700 16px Helvetica',
    archivoLoaded: '700 16px "Archivo"',
    siteLogo: '700 32px "Archivo Black", Helvetica, Arial, sans-serif',
    arialLogo: '700 32px Arial',
    siteBody: '400 18px "Source Serif Pro", Helvetica, Arial, sans-serif',
    arialBody: '400 18px Arial',
    serifBody: '400 18px serif',
    timesBody: '400 18px "Times New Roman"',
  };
  const widths = {};
  for (const [k, f] of Object.entries(stacks)) {
    widths[k] = { title: measure(sample, f), logo: measure(logo, f), body: measure('PsyPost is a psychology and neuroscience news website', f) };
  }
  return {
    fontsCheck: {
      archivo: document.fonts.check('700 16px Archivo'),
      archivoBlack: document.fonts.check('700 32px "Archivo Black"'),
      sourceSerif: document.fonts.check('400 18px "Source Serif Pro"'),
      fontAwesome: document.fonts.check('400 14px FontAwesome'),
    },
    fontFaceFamilies: (() => {
      const fams = new Set();
      for (const sheet of Array.from(document.styleSheets)) {
        let rules; try { rules = sheet.cssRules; } catch (e) { continue; }
        for (const r of Array.from(rules || [])) {
          if (r.constructor.name === 'CSSFontFaceRule' || r.type === 5) fams.add(r.style.fontFamily);
        }
      }
      return Array.from(fams);
    })(),
    widths,
  };
}
"""


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(channel="chrome", headless=True)
        ctx = await browser.new_context(viewport={"width": 1440, "height": 900}, user_agent=UA)
        page = await ctx.new_page()
        await page.goto("https://www.psypost.org/", wait_until="domcontentloaded", timeout=60000)
        for _ in range(30):
            if "just a moment" not in (await page.title()).lower():
                break
            await page.wait_for_timeout(2000)
        await page.wait_for_timeout(2500)
        data = await page.evaluate(PROBE)
        (RES / "font-resolution.json").write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
        print(json.dumps(data, indent=1, ensure_ascii=False))
        await browser.close()


asyncio.run(main())
