# PsyPost Clone — Build Report

## Preview / Run Instructions

```bash
npm run dev
```

Open http://localhost:3000 in your browser.

## Source-to-Local Route Map

| Source URL | Local Route |
|------------|-------------|
| https://www.psypost.org/ | http://localhost:3000/ |

## Desktop / Mobile Comparisons

### Desktop (1440px)
- **Screenshot**: [clone-desktop-1440.png](docs/design-references/psypost/clone-desktop-1440.png)
- **Source**: [source-desktop-1440.png](docs/design-references/psypost/source-desktop-1440.png)
- **Status**: Header with logo, nav menu, search icon, Join/My Account buttons. 3-column post grid with images, categories, titles, dates. Footer with about text, nav menus, social icons, copyright.

### Tablet (768px)
- **Screenshot**: [clone-tablet-768.png](docs/design-references/psypost/clone-tablet-768.png)
- **Status**: 2-column post grid. Mobile header with hamburger menu and search icon.

### Mobile (375px)
- **Screenshot**: [clone-mobile-375.png](docs/design-references/psypost/clone-mobile-375.png)
- **Status**: Single-column post grid. Black mobile header with white logo.

## Checks Actually Run

- ✅ `npm run lint` — 0 errors, 2 warnings (font loading, img element)
- ✅ `npm run typecheck` — Passes
- ✅ `npm run build` — Passes, generates static pages

## Remaining Gaps

### Interactive Features
- **Search popup**: CSS implemented, but search functionality is not wired to a backend
- **Mobile drawer**: CSS and toggle logic implemented, but drawer menu items link to external URLs
- **Load More button**: Loads page 2 posts with loading state, but no pagination beyond that

### Content
- All 30 posts (15 per page × 2 pages) from source are included
- Post images are local copies in `public/sites/psypost/images/`
- Fonts loaded from Google Fonts (Archivo, Archivo Black, Source Serif Pro)

### Styling Deviations
- Font rendering may differ slightly due to system font availability
- Some hover effects (nav underline animation) require interaction to verify
- Search form `pointer-events: none` when closed (minor usability deviation from source)

### Performance
- Images use native `<img>` with `loading="lazy"` instead of Next.js `<Image />` (lint warning)
- Custom fonts loaded via `<link>` tag instead of `next/font` (lint warning)

## File Structure

```
src/
  app/
    layout.tsx          # Root layout with metadata and font loading
    page.tsx            # Home page composing SiteHeader, PostGrid, SiteFooter
    globals.css         # Tailwind + shadcn base styles
  components/
    sites/psypost/
      psypost.css       # Complete PsyPost clone styles (1100+ lines)
      SiteHeader.tsx    # Desktop header + mobile bar + drawer + search
      PostCard.tsx      # Individual post card component
      PostGrid.tsx      # Post grid with load more functionality
      SiteFooter.tsx    # Footer with about, nav menus, socials
      SocialIcons.tsx   # Reusable social icons with inline SVGs
  data/
    psypost.ts          # All site data (posts, nav, footer, socials)
public/
  sites/psypost/
    images/             # 30 post thumbnail images
    icons/              # Twitter, Threads, Bluesky SVGs
    fonts/              # FontAwesome, jegicon
    favicon-*.png       # Favicon variants
```

## Key Implementation Details

- **CSS Architecture**: All PsyPost styles in single `psypost.css` file, unlayered to override Tailwind preflight
- **Responsive Breakpoints**: 480px, 768px, 992px, 1200px (container widths); 1024px (header switch); 768px, 480px (grid columns)
- **Interactive States**: Nav hover underline (width 0→75%, opacity 0→1), search popup (height 2→82px), mobile drawer (translateX -320→0), load more loading state (blue background)
- **Icons**: FontAwesome 4.7 via @font-face for standard icons, inline SVGs for Twitter/Threads/Bluesky
- **Fonts**: Archivo (nav/headings), Archivo Black (logo), Source Serif Pro (body text) from Google Fonts
