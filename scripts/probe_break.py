import json
from pathlib import Path

from playwright.sync_api import sync_playwright

RES = Path("docs/research/psypost")
URL = "https://www.psypost.org/"

JS = """
() => {
  const out = {};
  const chain = [];
  let el = document.querySelector('.jeg_posts');
  while (el && el !== document.body) {
    const r = el.getBoundingClientRect();
    const s = getComputedStyle(el);
    chain.push({
      tag: el.tagName.toLowerCase(),
      cls: (el.className || '').toString().slice(0, 70),
      rect: {x: +r.x.toFixed(2), y: +r.y.toFixed(2), w: +r.width.toFixed(2), h: +r.height.toFixed(2)},
      padding: s.padding, margin: s.margin, display: s.display, position: s.position,
      background: s.backgroundColor
    });
    el = el.parentElement;
  }
  out.chain = chain;
  const lm = document.querySelector('.jeg_block_loadmore');
  out.loadmoreHtml = lm ? lm.innerHTML : null;
  out.loadmoreOuter = lm ? lm.outerHTML.slice(0, 600) : null;
  const nav = document.querySelector('.jeg_block_navigation');
  out.navHtml = nav ? nav.outerHTML.slice(0, 600) : null;
  const span = document.querySelector('.jeg_block_loadmore a span');
  if (span) {
    const r = span.getBoundingClientRect();
    const s = getComputedStyle(span);
    out.span = {
      rect: {x: +r.x.toFixed(2), y: +r.y.toFixed(2), w: +r.width.toFixed(2), h: +r.height.toFixed(2)},
      fontSize: s.fontSize, lineHeight: s.lineHeight, letterSpacing: s.letterSpacing,
      textTransform: s.textTransform, color: s.color, display: s.display, fontWeight: s.fontWeight
    };
  }
  const card = document.querySelector('.jeg_post');
  out.cardHtml = card ? card.outerHTML.slice(0, 1400) : null;
  const title = document.querySelector('.jeg_post_title');
  out.titleFont = title ? getComputedStyle(title).fontSize : null;
  const meta = document.querySelector('.jeg_post_meta');
  out.metaFont = meta ? getComputedStyle(meta).fontSize : null;
  const post = document.querySelector('.jeg_post');
  out.postMargin = post ? getComputedStyle(post).margin : null;
  const content = document.querySelector('.jeg_postblock_content');
  out.contentPadding = content ? getComputedStyle(content).padding : null;
  return out;
}
"""

CHECK = "() => getComputedStyle(document.querySelector('.jeg_footer_primary')).padding"

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True)
    for vw in (1440, 1199, 1100, 1025, 481, 480):
        ctx = browser.new_context(viewport={"width": vw, "height": 900})
        page = ctx.new_page()
        data = None
        for attempt in range(4):
            page.goto(URL, wait_until="load", timeout=120000)
            page.wait_for_timeout(3500)
            pad = page.evaluate(CHECK)
            if pad != "0px":
                data = page.evaluate(JS)
                break
            print(vw, "retry", attempt)
        if data is None:
            print("FAILED", vw)
        else:
            (RES / f"break-{vw}.json").write_text(
                json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8"
            )
            print(vw, data["titleFont"], data["metaFont"], data["postMargin"], data["contentPadding"])
        ctx.close()
    browser.close()
