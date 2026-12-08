"""Extract real content + download the assets the page actually loads.

Writes:
  docs/research/psypost/content.json      (nav, cards, footer, mobile menu)
  docs/research/psypost/asset-map.json    (source URL -> local path)
  public/sites/psypost/images/*           (card images as loaded by the browser)
  public/sites/psypost/fonts/*            (FontAwesome webfont + its CSS)
  public/sites/psypost/icons/*.svg        (inline social SVGs)
"""

import asyncio
import json
import re
from pathlib import Path

from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "docs" / "research" / "psypost"
PUBLIC = ROOT / "public" / "sites" / "psypost"
IMG_DIR = PUBLIC / "images"
FONT_DIR = PUBLIC / "fonts"
ICON_DIR = PUBLIC / "icons"
for d in (RES, IMG_DIR, FONT_DIR, ICON_DIR):
    d.mkdir(parents=True, exist_ok=True)

UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)

CONTENT = """
() => {
  const text = (el) => (el ? (el.innerText || '').replace(/\\s+/g, ' ').trim() : '');
  const cards = Array.from(document.querySelectorAll('.jeg_post')).map((post) => {
    const img = post.querySelector('img');
    const titleA = post.querySelector('.jeg_post_title a');
    const catA = post.querySelector('.jeg_post_category a');
    const dateA = post.querySelector('.jeg_meta_date a');
    const thumbA = post.querySelector('.jeg_thumb a');
    return {
      title: text(titleA),
      href: titleA ? titleA.getAttribute('href') : null,
      category: text(catA),
      categoryHref: catA ? catA.getAttribute('href') : null,
      date: text(dateA),
      dateHref: dateA ? dateA.getAttribute('href') : null,
      ariaLabel: thumbA ? thumbA.getAttribute('aria-label') : null,
      image: img ? img.currentSrc || img.src : null,
      imageDataSrc: img ? img.getAttribute('data-src') : null,
      alt: img ? img.getAttribute('alt') : null,
      width: img ? img.getAttribute('width') : null,
      height: img ? img.getAttribute('height') : null,
    };
  });

  const nav = Array.from(document.querySelectorAll('.jeg_main_menu > li > a')).map((a) => ({
    text: text(a), href: a.getAttribute('href'),
  }));

  const headerButtons = Array.from(document.querySelectorAll('.jeg_nav_right .jeg_nav_item a.btn')).map((a) => ({
    text: text(a), href: a.getAttribute('href'), icon: (a.querySelector('i') || {}).className || null,
  }));

  const footerAbout = text(document.querySelector('.jeg_about p'));
  const footerAboutLink = (() => {
    const a = document.querySelector('.jeg_about p a');
    return a ? { text: text(a), href: a.getAttribute('href') } : null;
  })();
  const footerMenus = Array.from(document.querySelectorAll('.jeg_footer_primary .widget_nav_menu')).map((w) => ({
    id: w.id,
    items: Array.from(w.querySelectorAll('li a')).map((a) => ({ text: text(a), href: a.getAttribute('href') })),
  }));
  const socials = Array.from(document.querySelectorAll('.jeg_footer_secondary .jeg_social_icon_block a')).map((a) => ({
    href: a.getAttribute('href'),
    ariaLabel: a.getAttribute('aria-label'),
    class: a.className,
    iconClass: (a.querySelector('i') || {}).className || null,
    svg: a.querySelector('svg') ? a.querySelector('svg').outerHTML : null,
  }));
  const copyright = text(document.querySelector('.footer_right .copyright'));

  const mobileMenu = (() => {
    const w = document.querySelector('.jeg_mobile_wrapper');
    if (!w) return null;
    return {
      html: w.innerHTML,
      links: Array.from(w.querySelectorAll('a')).map((a) => ({
        text: text(a), href: a.getAttribute('href'), class: a.className,
        iconClass: (a.querySelector('i') || {}).className || null,
        svg: a.querySelector('svg') ? a.querySelector('svg').outerHTML : null,
      })),
    };
  })();

  const icons = document.querySelector('link[rel="icon"]') ? document.querySelector('link[rel="icon"]').outerHTML : null;
  const headIcons = Array.from(document.querySelectorAll('link[rel*="icon"]')).map((l) => ({ rel: l.rel, href: l.href, sizes: l.getAttribute('sizes'), type: l.type }));

  return {
    title: document.title,
    metaDescription: (document.querySelector('meta[name="description"]') || {}).content || null,
    cards, nav, headerButtons,
    footer: { about: footerAbout, aboutLink: footerAboutLink, menus: footerMenus, socials, copyright },
    mobileMenu,
    headIcons,
  };
}
"""

FONT_AWESOME_CSS = "https://www.psypost.org/wp-content/themes/jnews/assets/fonts/font-awesome/font-awesome.min.css?ver=12.0.12"


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(channel="chrome", headless=True)
        ctx = await browser.new_context(viewport={"width": 1440, "height": 900}, user_agent=UA)
        page = await ctx.new_page()
        await page.goto("https://www.psypost.org/", wait_until="domcontentloaded", timeout=60000)
        for _ in range(40):
            title = await page.title()
            if title and "just a moment" not in title.lower():
                break
            await page.wait_for_timeout(1500)
        await page.wait_for_timeout(2500)
        await page.evaluate("""async () => {
          const step = Math.max(200, Math.floor(window.innerHeight * 0.6));
          const total = document.documentElement.scrollHeight;
          for (let y = 0; y < total + window.innerHeight; y += step) { window.scrollTo(0, y); await new Promise(r => setTimeout(r, 300)); }
          window.scrollTo(0, 0);
          await new Promise(r => setTimeout(r, 1000));
        }""")

        content = await page.evaluate(CONTENT)
        (RES / "content.json").write_text(json.dumps(content, indent=1, ensure_ascii=False), encoding="utf-8")
        print("cards:", len(content["cards"]), "nav:", len(content["nav"]), "footer menus:", len(content["footer"]["menus"]))

        asset_map = []

        # images
        for i, card in enumerate(content["cards"]):
            url = card["image"]
            if not url:
                continue
            name = url.split("/")[-1]
            name = re.sub(r"\.(jpg|jpeg|png)$", ".webp", name, flags=re.I)
            dest = IMG_DIR / f"{i:02d}-{name}"
            resp = await ctx.request.get(url)
            body = await resp.body()
            dest.write_bytes(body)
            asset_map.append({
                "kind": "image",
                "source": url,
                "local": str(dest.relative_to(ROOT)).replace("\\", "/"),
                "status": resp.status,
                "contentType": resp.headers.get("content-type"),
                "bytes": len(body),
            })
            print(f"  img {i:02d} {resp.status} {resp.headers.get('content-type')} {len(body)}B -> {dest.name}")

        # fontawesome css + webfont
        css_resp = await ctx.request.get(FONT_AWESOME_CSS)
        css = (await css_resp.body()).decode("utf-8", "replace")
        (FONT_DIR / "font-awesome.min.css").write_text(css, encoding="utf-8")
        asset_map.append({
            "kind": "css",
            "source": FONT_AWESOME_CSS,
            "local": "public/sites/psypost/fonts/font-awesome.min.css",
            "status": css_resp.status,
            "contentType": css_resp.headers.get("content-type"),
        })
        woff_match = re.search(r"url\(([^)]*fontawesome-webfont\.woff2[^)]*)\)", css)
        if woff_match:
            raw = woff_match.group(1).strip("'\"")
            woff_url = raw if raw.startswith("http") else "https://www.psypost.org" + raw.split("?")[0]
            woff_url = woff_url if woff_url.startswith("http") else "https://www.psypost.org" + woff_url
            wresp = await ctx.request.get(woff_url)
            wbody = await wresp.body()
            (FONT_DIR / "fontawesome-webfont.woff2").write_bytes(wbody)
            asset_map.append({
                "kind": "font",
                "source": woff_url,
                "local": "public/sites/psypost/fonts/fontawesome-webfont.woff2",
                "status": wresp.status,
                "contentType": wresp.headers.get("content-type"),
                "bytes": len(wbody),
            })
            print("  font", wresp.status, wresp.headers.get("content-type"), len(wbody), "B")
        print("  fontawesome css bytes:", len(css))

        # inline social svgs
        seen = set()
        for social in content["footer"]["socials"]:
            svg = social.get("svg")
            if not svg:
                continue
            cls = social["class"].replace("jeg_", "") or "icon"
            if cls in seen:
                continue
            seen.add(cls)
            (ICON_DIR / f"{cls}.svg").write_text(svg, encoding="utf-8")
            asset_map.append({"kind": "svg", "source": "inline in footer markup", "local": f"public/sites/psypost/icons/{cls}.svg"})

        # favicon
        for icon in content["headIcons"]:
            href = icon["href"]
            if not href or href.startswith("data:"):
                continue
            iresp = await ctx.request.get(href)
            if iresp.status != 200:
                continue
            body = await iresp.body()
            ext = ".ico" if ".ico" in href else (".png" if ".png" in href else ".webp")
            dest = PUBLIC / f"favicon{ext}"
            dest.write_bytes(body)
            asset_map.append({
                "kind": "favicon",
                "source": href,
                "local": str(dest.relative_to(ROOT)).replace("\\", "/"),
                "status": iresp.status,
                "contentType": iresp.headers.get("content-type"),
                "bytes": len(body),
            })
            print("  favicon", iresp.status, iresp.headers.get("content-type"), len(body), "B", href[:120])

        (RES / "asset-map.json").write_text(json.dumps(asset_map, indent=1, ensure_ascii=False), encoding="utf-8")
        print("assets:", len(asset_map))
        await browser.close()


asyncio.run(main())
