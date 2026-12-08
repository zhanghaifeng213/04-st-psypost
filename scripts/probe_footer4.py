import json
from pathlib import Path

from playwright.sync_api import sync_playwright

RES = Path("docs/research/psypost")
URL = "https://www.psypost.org/"

JS = """
() => {
  const pick = (el, depth) => {
    const r = el.getBoundingClientRect();
    const s = getComputedStyle(el);
    return {
      depth,
      tag: el.tagName.toLowerCase(),
      cls: (el.className || '').toString().slice(0, 60),
      text: (el.textContent || '').trim().slice(0, 28),
      rect: {x: +r.x.toFixed(2), y: +r.y.toFixed(2), w: +r.width.toFixed(2), h: +r.height.toFixed(2)},
      display: s.display, float: s.float,
      margin: s.margin, padding: s.padding,
      borderTop: s.borderTop, borderBottom: s.borderBottom,
      fontSize: s.fontSize, lineHeight: s.lineHeight, fontWeight: s.fontWeight,
      color: s.color, textAlign: s.textAlign
    };
  };
  const out = [];
  const root = document.querySelector('.jeg_footer_content');
  const walk = (el, depth) => {
    if (depth > 6) return;
    out.push(pick(el, depth));
    for (const c of el.children) walk(c, depth + 1);
  };
  walk(root, 0);
  const icons = [...document.querySelectorAll('.jeg_footer_secondary .jeg_social_icon_block a')].map((a) => {
    const i = a.querySelector('i');
    const svg = a.querySelector('svg');
    const span = a.querySelector('.jeg-icon');
    const r = a.getBoundingClientRect();
    return {
      cls: a.className,
      rect: {x: +r.x.toFixed(2), y: +r.y.toFixed(2), w: +r.width.toFixed(2), h: +r.height.toFixed(2)},
      margin: getComputedStyle(a).margin,
      iColor: i ? getComputedStyle(i).color : null,
      iFont: i ? getComputedStyle(i).fontSize : null,
      iLine: i ? getComputedStyle(i).lineHeight : null,
      spanFont: span ? getComputedStyle(span).fontSize : null,
      svgH: svg ? getComputedStyle(svg).height : null,
      svgFill: svg ? getComputedStyle(svg).fill : null
    };
  });
  return {tree: out, icons};
}
"""

CHECK = "() => getComputedStyle(document.querySelector('.jeg_footer_primary')).padding"

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True)
    for vw in (960, 768, 375):
        ctx = browser.new_context(viewport={"width": vw, "height": 900})
        page = ctx.new_page()
        data = None
        for attempt in range(4):
            page.goto(URL, wait_until="load", timeout=120000)
            page.wait_for_timeout(4000)
            pad = page.evaluate(CHECK)
            print(vw, "attempt", attempt, "primary padding:", pad)
            if pad != "0px":
                data = page.evaluate(JS)
                break
        if data is None:
            print("FAILED to get styled page for", vw)
        else:
            (RES / f"footer-ok-{vw}.json").write_text(
                json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8"
            )
        ctx.close()
    browser.close()
