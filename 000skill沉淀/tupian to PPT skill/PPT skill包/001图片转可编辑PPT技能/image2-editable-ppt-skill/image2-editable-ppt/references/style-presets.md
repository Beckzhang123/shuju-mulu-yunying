# Built-in Image2 Style Presets

These presets adapt the installed `guizang-ppt-skill` visual systems for static 16:9 PowerPoint target images. Do not copy its HTML/WebGL mechanics into the deck. Do not place skill provenance in generated slides.

## Style selection

When the user has not specified a visual direction, ask:

> Choose a visual style: A) Electronic Magazine x E-Ink, B) Swiss International Style, or C) Reference Match / Custom.

Recommend:

- A for narrative, documentary, culture, industry observation, human stories, and image-led presentations.
- B for AI, technology, product, engineering, KPI, roadmap, architecture, annual review, and data-heavy presentations.
- C when a supplied reference, brand system, screenshot, or template is the stronger visual contract.

Record the selected style and palette in `source-boundary.txt` before Image2 generation.

## A. Electronic Magazine x E-Ink

### Visual system

- Editorial composition with generous whitespace, asymmetry, captions, issue-like metadata, and image grids.
- Serif-led hierarchy: `Noto Serif SC` or an installed Chinese serif for display titles; `Playfair Display` for Latin editorial accents; a restrained sans-serif for body copy; monospace only for metadata.
- Paper-like background, subtle grain, contour, ink dispersion, or fluid line atmosphere. Keep it static and restrained for PPT; do not simulate WebGL chrome.
- Use real editorial photography, documentary images, or precise magazine-style infographics. Avoid SaaS dashboards and decorative card grids.
- Cards, when necessary, should feel like editorial frames or evidence panels rather than rounded product UI.

### Palette presets

Use one complete pair; do not mix palettes.

| Preset | Ink | Paper | Best fit |
|---|---|---|---|
| Ink Classic | `#0A0A0B` | `#F1EFEA` | Safe default, business, editorial |
| Indigo Porcelain | `#0A1F3D` | `#F1F3F5` | Technology, research, data |
| Forest Ink | `#1A2E1F` | `#F5F1E8` | Sustainability, culture, nonfiction |
| Kraft Paper | `#2A1E13` | `#EEDFC7` | History, literature, craft, nostalgia |
| Dune | `#1F1A14` | `#F0E6D2` | Art, design, fashion, gallery |

Default to Ink Classic when the user has no palette preference. Use Indigo Porcelain for technical content.

### Image2 full-slide prompt scaffold

```text
Create one polished 16:9 presentation slide in Electronic Magazine x E-Ink style. Use [palette name]: [ink] ink on [paper] paper. Editorial asymmetrical grid, generous whitespace, serif-led Chinese title hierarchy, restrained sans-serif body, small monospace metadata, fine rules, subtle paper grain and contour/ink atmosphere. Build the actual slide composition for: [slide purpose]. Include exactly this content: [content]. Use [photo/infographic/process/evidence layout] with clear reading order and presentation-safe margins. No SaaS dashboard styling, glossy 3D, neon, glassmorphism, decorative rounded cards, fake logos, watermarks, or unreadable microtext.
```

## B. Swiss International Style

### Visual system

- Strict 12- or 16-column grid, left alignment, asymmetric balance, large whitespace, hairline rules, and right-angle modules.
- Sans-serif throughout: `Inter`, `Helvetica`, and `Noto Sans SC`, or installed equivalents verified in the final render.
- Extreme type-scale contrast: large literal titles and numbers, compact labels, concise body copy.
- High-grade warm white and gray base with exactly one saturated accent.
- Straight edges, opaque flat color, and precise geometry. No gradients, shadows, glass effects, decorative textures, or arbitrary rounded corners.
- Prefer data heroes, timelines, comparisons, system diagrams, process maps, and disciplined photo crops.

### Accent presets

Use the shared base `paper #FAFAF8`, `ink #0A0A0A`, `grey-1 #F0F0EE`, `grey-2 #D4D4D2`, `grey-3 #737373`, plus one accent:

| Preset | Accent | Accent text | Best fit |
|---|---|---|---|
| IKB Blue | `#002FA7` | `#FFFFFF` | Safe default, AI, technology, design |
| Lemon Yellow | `#FFD500` | `#0A0A0A` | Consumer, retail, youth, energy |
| Lemon Green | `#C5E803` | `#0A0A0A` | Sustainability, health, emerging tech |
| Safety Orange | `#FF6B35` | `#FFFFFF` | Industry, warning, decision, urgency |

Default to IKB Blue. Never combine multiple accent presets in one deck.

### Image2 full-slide prompt scaffold

```text
Create one polished 16:9 presentation slide in Swiss International Typographic Style. Use a strict 12/16-column grid, asymmetric left-aligned composition, Inter/Helvetica/Noto Sans SC character, extreme type-scale contrast, 1px hairline rules, right-angle opaque modules, large whitespace, and only black, warm white, disciplined gray, plus one [accent preset] accent. Build the actual slide composition for: [slide purpose]. Include exactly this content: [content]. Use [data hero/timeline/comparison/system diagram/process/image hero] with clear reading order and presentation-safe margins. No gradients, shadows, glassmorphism, rounded SaaS cards, 3D, neon, ornamental blobs, fake logos, watermarks, or unreadable microtext.
```

## Shared generation rules

- Generate the complete slide, not a decorative background or isolated illustration.
- Keep exact user language, numbers, labels, and page order.
- Use stable margins and a repeatable title axis across the deck.
- Plan image aspect ratio before generation; do not generate art first and force it into an incompatible slot.
- A deck uses one style and one palette. Variation comes from layout rhythm, not style switching.
- Show the numbered full-slide set for one approval. After approval, those images become the visual contract for editable reconstruction.
- During reconstruction, match the approved visual target even when the preset's generic recommendation differs.
