import json
from pathlib import Path

from playwright.sync_api import sync_playwright

RES = Path("docs/research/psypost")
URL = "https://www.psypost.org/"

JS = """
() => {
  const pick = (el) => {
    if (!el) return null;
    const r = el.getBoundingClientRect();
    const s = getComputedStyle(el);
    return {
      tag: el.tagName.toLowerCase(),
      cls: el.className,
      rect: {x: +r.x.toFixed(2), y: +r.y.toFixed(2), w: +r.width.toFixed(2), h: +r.height.toFixed(2)},
      display: s.display, float: s.float, position: s.position,
      margin: s.margin, padding: s.padding,
      borderTop: s.borderTop, borderBottom: s.borderBottom,
      fontSize: s.fontSize, lineHeight: s.lineHeight, color: s.color,
      fill: s.fill, textAlign: s.textAlign, verticalAlign: s.verticalAlign
    };
  };
  const out = [];
  const root = document.querySelector('.jeg_footer_content');
  const walk = (el, depth) => {
    if (depth > 4) return;
    out.push(Object.assign({depth}, pick(el)));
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
      svgFill: svg ? getComputedStyle(svg).fill : null,
      svgVA: svg ? getComputedStyle(svg).verticalAlign : null
    };
  });
  return {tree: out, icons};
}
"""

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True)
    for vw in (1440, 375):
        ctx = browser.new_context(viewport={"width": vw, "height": 900})
        page = ctx.new_page()
        page.goto(URL, wait_until="domcontentloaded", timeout=90000)
        page.wait_for_timeout(2500)
        data = page.evaluate(JS)
        (RES / f"footer-tree-{vw}.json").write_text(
            json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8"
        )
        print("done", vw)
        ctx.close()
    browser.close()
