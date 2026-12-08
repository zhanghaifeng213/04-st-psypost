"""Print a condensed view of a dom-*.json dump produced by site_inspect.py."""

import json
import sys
from pathlib import Path

RES = Path(__file__).resolve().parent.parent / "docs" / "research" / "psypost"


def label(node):
    s = node["tag"]
    if node.get("id"):
        s += "#" + node["id"]
    if node.get("class"):
        s += "." + ".".join(node["class"].split()[:4])
    return s


def walk(node, depth=0, max_depth=99, out=None):
    r = node.get("rect", {})
    line = "  " * depth + f"{label(node)} [{r.get('x')},{r.get('y')} {r.get('w')}x{r.get('h')}]"
    if node.get("text"):
        line += f" :: {node['text'][:90]}"
    out.append(line)
    if depth < max_depth:
        for child in node.get("children", []):
            walk(child, depth + 1, max_depth, out)
    elif node.get("childCount"):
        out.append("  " * (depth + 1) + f"... ({node['childCount']} children)")


def main():
    tag = sys.argv[1] if len(sys.argv) > 1 else "desktop"
    depth = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    data = json.loads((RES / f"dom-{tag}.json").read_text(encoding="utf-8"))

    print("URL:", data["url"])
    print("TITLE:", data["title"])
    print("VIEWPORT:", data["viewport"], "scrollHeight:", data["scrollHeight"])
    print("BODY STYLE:", json.dumps(data["bodyStyle"]))
    print()
    print("=== ROOT VARS ===")
    for k, v in data["rootVars"].items():
        print(f"  {k}: {v}")
    print()
    print("=== STYLESHEETS ===")
    for s in data["stylesheets"]:
        print("  ", s)
    print()
    print("=== LOADED FONTS ===")
    for f in data["fonts"]:
        print("  ", f)
    print()
    print("=== FONT FACES ===")
    for f in data["fontFaces"]:
        print("  ", f["family"], f["weight"], f["style"], (f["src"] or "")[:160])
    print()
    print("=== FIXED/STICKY ===")
    for f in data["fixed"]:
        print("  ", f)
    print()
    print(f"=== TREE (depth {depth}) ===")
    out = []
    walk(data["tree"], 0, depth, out)
    print("\n".join(out))
    print()
    print("=== IMAGES ===")
    for i, img in enumerate(data["images"]):
        print(f"  [{i}] {img['rect']['w']}x{img['rect']['h']} at ({img['rect']['x']},{img['rect']['y']}) nat={img['natural']['w']}x{img['natural']['h']} fit={img['objectFit']} radius={img['borderRadius']} loading={img.get('loading')}")
        print(f"       alt={img['alt'][:100]!r}")
        print(f"       src={img['src']}")
        if img.get("inLink"):
            print(f"       link={img['inLink']}")
    print()
    print("=== VIDEOS ===", data["videos"])
    print("=== SVGS ===", len(data["svgs"]))
    for s in data["svgs"]:
        print("  ", s["viewBox"], s["rect"], s.get("class"), s.get("ariaLabel"))
        print("     ", s["markup"][:400].replace("\n", " "))
    print()
    print("=== LINKS ===")
    for l in data["links"]:
        print(f"  {l['text'][:70]!r} -> {l['href']}  [{l.get('class') or ''}]")


if __name__ == "__main__":
    main()
