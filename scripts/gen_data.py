"""Generate src/data/psypost.ts from the captured research JSON."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "docs" / "research" / "psypost"
OUT = ROOT / "src" / "data" / "psypost.ts"
IMG_DIR = ROOT / "public" / "sites" / "psypost" / "images"

SITE = {
    "title": "PsyPost - Psychology News - Reporting the latest scientific research on behavior, cognition and society",
    "description": "Reporting the latest scientific research on behavior, cognition and society",
    "canonical": "https://www.psypost.org/",
    "ogImage": "https://www.psypost.org/wp-content/uploads/2018/06/brain-1.jpg",
    "ogImageWidth": 702,
    "ogImageHeight": 459,
    "themeColor": "#093969",
    "twitterSite": "@PsyPost",
}

NAV = [
    ("Mental Health", "https://www.psypost.org/exclusive/mentalhealth/"),
    ("Social Psychology", "https://www.psypost.org/exclusive/social/"),
    ("Cognitive Science", "https://www.psypost.org/exclusive/cognition/"),
    ("Neuroscience", "https://www.psypost.org/exclusive/neuroimaging/"),
    ("About", "https://www.psypost.org/about/"),
]

HEADER_BUTTONS = [
    {"text": "Join", "href": "https://www.psypost.org/membership-account/membership-levels/", "icon": "fa-plus-square"},
    {"text": "My Account", "href": "https://www.psypost.org/membership-account/", "icon": "fa-user"},
]

MOBILE_MENU = {
    "subscribe": {
        "text": "Subscribe",
        "href": "https://www.psypost.org/membership-account/membership-levels/",
        "icon": "fa-plus-square",
    },
    "links": [
        ("My Account", "https://www.psypost.org/membership-account/"),
        ("Cognitive Science Research", "https://www.psypost.org/exclusive/cognition/"),
        ("Mental Health Research", "https://www.psypost.org/exclusive/mentalhealth/"),
        ("Social Psychology Research", "https://www.psypost.org/exclusive/social/"),
        ("Drug Research", "https://www.psypost.org/exclusive/drugs/"),
        ("Relationship Research", "https://www.psypost.org/exclusive/relationships-sexual-health/"),
        ("About PsyPost", "https://www.psypost.org/about/"),
        ("Contact", "https://www.psypost.org/contact-us/"),
        ("Privacy Policy", "https://www.psypost.org/privacy-policy/"),
    ],
    "copyright": "(c) PsyPost Media Inc",
}

FOOTER_ABOUT = (
    "PsyPost is a psychology and neuroscience news website dedicated to reporting the latest "
    "research on human behavior, cognition, and society."
)
FOOTER_ABOUT_LINK = {"text": "READ MORE...", "href": "https://www.psypost.org/about/"}
FOOTER_MENUS = [
    {
        "id": "nav_menu-3",
        "items": [
            ("Mental Health", "https://www.psypost.org/exclusive/mentalhealth/"),
            ("Neuroimaging", "https://www.psypost.org/exclusive/neuroimaging/"),
            ("Personality Psychology", "https://www.psypost.org/exclusive/personality-psychology/"),
            ("Social Psychology", "https://www.psypost.org/exclusive/social/"),
            ("Artificial Intelligence", "https://www.psypost.org/exclusive/artificial-intelligence/"),
            ("Cognitive Science", "https://www.psypost.org/exclusive/cognition/"),
            ("Psychopharmacology", "https://www.psypost.org/exclusive/drugs/"),
        ],
    },
    {
        "id": "nav_menu-4",
        "items": [
            ("Contact us", "https://www.psypost.org/contact-us/"),
            ("Disclaimer", "https://www.psypost.org/disclaimer/"),
            ("Privacy policy", "https://www.psypost.org/privacy-policy/"),
            ("Terms and conditions", "https://www.psypost.org/terms-and-conditions/"),
            ("FAQ", "https://www.psypost.org/about/frequently-asked-questions/"),
            ("Jobs", "https://jobs.psypost.org"),
        ],
    },
]
FOOTER_COPYRIGHT = "(c) PsyPost Media Inc"

SOCIALS = [
    {"key": "facebook", "cls": "jeg_facebook", "href": "https://www.facebook.com/PsyPost/", "ariaLabel": "Find us on Facebook", "icon": "fa fa-facebook", "svg": None},
    {"key": "twitter", "cls": "jeg_twitter", "href": "https://twitter.com/PsyPost", "ariaLabel": "Find us on Twitter", "icon": "fa fa-twitter", "svg": "twitter"},
    {"key": "linkedin", "cls": "jeg_linkedin", "href": "https://www.linkedin.com/company/psypost/", "ariaLabel": "Find us on LinkedIn", "icon": "fa fa-linkedin", "svg": None},
    {"key": "instagram", "cls": "jeg_instagram", "href": "https://instagram.com/psypost", "ariaLabel": "Find us on Instagram", "icon": "fa fa-instagram", "svg": None},
    {"key": "rss", "cls": "jeg_rss", "href": "https://www.psypost.org/feed", "ariaLabel": "Find us on RSS", "icon": "fa fa-rss", "svg": None},
    {"key": "youtube", "cls": "jeg_youtube", "href": "https://www.youtube.com/channel/UCV5KKRYpertUH3kf6muXOyA", "ariaLabel": "Find us on Youtube", "icon": "fa fa-youtube-play", "svg": None},
    {"key": "threads", "cls": "jeg_threads", "href": "https://www.threads.net/@psypost", "ariaLabel": "Find us on Threads", "icon": None, "svg": "threads"},
    {"key": "bluesky", "cls": "jeg_bluesky", "href": "https://bsky.app/profile/psypost.bsky.social", "ariaLabel": "Find us on Bluesky", "icon": None, "svg": "bluesky"},
]


def ts(value, indent=0):
    return json.dumps(value, ensure_ascii=False, indent=2)


def title_case(value: str) -> str:
    words = [w.capitalize() for w in value.lower().split(" ")]
    out = " ".join(words)
    for small in ("And", "Of", "The", "In", "On", "For", "To", "A", "An"):
        out = out.replace(f" {small} ", f" {small.lower()} ")
    return out


def local_image(source_url: str, prefix: str, index: int) -> str | None:
    name = source_url.rsplit("/", 1)[-1]
    if prefix:
        candidate = IMG_DIR / f"{prefix}-{index:02d}-{name}"
        if candidate.exists():
            return f"/sites/psypost/images/{candidate.name}"
    matches = sorted(IMG_DIR.glob(f"*-{name}"))
    if matches:
        return f"/sites/psypost/images/{matches[0].name}"
    return None


def build_posts(cards, prefix):
    posts = []
    for i, card in enumerate(cards):
        image = local_image(card["image"], prefix, i)
        posts.append(
            {
                "title": card["title"],
                "href": card["href"],
                "category": title_case(card["category"]),
                "categoryHref": card["categoryHref"],
                "date": title_case(card["date"]),
                "dateHref": card.get("dateHref", card["href"]),
                "ariaLabel": card["ariaLabel"],
                "image": image,
                "alt": card["alt"],
                "width": int(card.get("width") or 350),
                "height": int(card.get("height") or 250),
            }
        )
    return posts


def main():
    page1 = json.loads((RES / "content.json").read_text(encoding="utf-8"))["cards"]
    page2 = json.loads((RES / "content-2.json").read_text(encoding="utf-8"))
    posts1 = build_posts(page1, "")
    posts2 = build_posts(page2, "p2")

    missing = [p["title"][:60] for p in posts1 + posts2 if not p["image"]]
    if missing:
        print("WARNING missing images for:")
        for m in missing:
            print("  ", m)

    lines = []
    lines.append("// Generated by scripts/gen_data.py from docs/research/psypost/*.json — do not edit by hand.")
    lines.append("")
    lines.append("export interface Post {")
    lines.append("  title: string;")
    lines.append("  href: string;")
    lines.append("  category: string;")
    lines.append("  categoryHref: string;")
    lines.append("  date: string;")
    lines.append("  dateHref: string;")
    lines.append("  ariaLabel: string;")
    lines.append("  image: string | null;")
    lines.append("  alt: string;")
    lines.append("  width: number;")
    lines.append("  height: number;")
    lines.append("}")
    lines.append("")
    lines.append("export interface NavItem {")
    lines.append("  text: string;")
    lines.append("  href: string;")
    lines.append("}")
    lines.append("")
    lines.append("export interface HeaderButton extends NavItem {")
    lines.append("  icon: string;")
    lines.append("}")
    lines.append("")
    lines.append("export interface SocialLink {")
    lines.append("  key: string;")
    lines.append("  cls: string;")
    lines.append("  href: string;")
    lines.append("  ariaLabel: string;")
    lines.append("  icon: string | null;")
    lines.append("  svg: \"twitter\" | \"threads\" | \"bluesky\" | null;")
    lines.append("}")
    lines.append("")
    lines.append("export interface FooterMenu {")
    lines.append("  id: string;")
    lines.append("  items: NavItem[];")
    lines.append("}")
    lines.append("")
    lines.append(f"export const SITE = {ts(SITE)} as const;")
    lines.append("")
    lines.append(f"export const NAV: NavItem[] = {ts([{'text': t, 'href': h} for t, h in NAV])};")
    lines.append("")
    lines.append(f"export const HEADER_BUTTONS: HeaderButton[] = {ts(HEADER_BUTTONS)};")
    lines.append("")
    lines.append(f"export const MOBILE_MENU = {ts(MOBILE_MENU)} as const;")
    lines.append("")
    lines.append("export const FOOTER = {")
    lines.append(f"  about: {ts(FOOTER_ABOUT)},")
    lines.append(f"  aboutLink: {ts(FOOTER_ABOUT_LINK)},")
    lines.append(f"  menus: {ts([{'id': m['id'], 'items': [{'text': t, 'href': h} for t, h in m['items']]} for m in FOOTER_MENUS])} as FooterMenu[],")
    lines.append(f"  copyright: {ts(FOOTER_COPYRIGHT)},")
    lines.append("} as const;")
    lines.append("")
    lines.append(f"export const SOCIALS: SocialLink[] = {ts(SOCIALS)};")
    lines.append("")
    lines.append(f"export const POSTS_PAGE_1: Post[] = {ts(posts1)};")
    lines.append("")
    lines.append(f"export const POSTS_PAGE_2: Post[] = {ts(posts2)};")
    lines.append("")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}: page1={len(posts1)} page2={len(posts2)} missing={len(missing)}")


main()
