# Signs of slop

Adapted from [unslop](https://github.com/heydamir/unslop/tree/8091f22aaf303843caf45528541f746b4767e3de/skills/unslop/references/signs.md) by Damir Sokolovsky ([@heydamir](https://x.com/heydamir)), CC BY 4.0, at commit 8091f22aaf303843caf45528541f746b4767e3de. License: [LICENSE-unslop.txt](../LICENSE-unslop.txt). Modified: condensed, and the right-to-left section is left out.

Go through every group and note each sign you find with where it lives. Each line pairs the sign with its fix.

## Surfaces and colour

- Purple to blue or violet to pink gradients on backgrounds, cards, buttons or the active nav item → one neutral surface, accent only where it means something
- Gradient text in headings, numbers or the logo → solid primary text colour
- Coloured glows, like `box-shadow` or `drop-shadow` with a coloured blur, on pills, emoji or cards → remove, depth from surface steps and hairlines
- Radial colour washes or blurred blobs behind content → remove
- Neon or high-contrast coloured borders → hairline at 6 to 10% opacity
- Many near-identical tints of one hue for text → three text roles from one neutral ramp
- Every element highlighted, so nothing stands out → one accent used once or twice per screen
- Glass cards with a white inner highlight and a coloured shadow → plain raised surface with a hairline

## Type

- Headings at weight 800 or 900 → 400 to 500, and size for hierarchy
- Uppercase labels with wide tracking, like `NAVIGATION` → sentence case at normal or slightly open tracking
- Too many sizes and weights on one screen → a few sizes from the scale, weights 400 and 500
- Numbers in mixed formats, like `$48,210` next to `$124,860.40` → one format, tabular figures
- Negative letter spacing on small text → zero or slightly positive
- Italic used for emphasis → colour or weight instead

## Icons

- Emoji as nav icons, label decoration or status → one line icon set, or no icon
- Emoji inside pills and counts → plain number
- Icons in many sizes and colours → one size, one stroke, text role colour
- Icons nudged off the column → same icon box width in every row
- A sparkle for anything AI → remove, or a plain icon only where it explains something

## Spacing

- Arbitrary values, like `mt-[13px]` or `h-[31px]` → steps on the 4px scale
- Rows in one list with different heights or gaps → one height, one gap
- Groups closer to their neighbours than to their own items → smaller gaps inside groups, bigger gaps between them
- Uneven padding inside sibling cards → one padding
- Big empty gap above a section, cramped space below it → balanced rhythm

## Copy

- Greeting headlines, like `Welcome back, Damir!` → the page or period as the title
- Exclamation marks → plain statement
- Changes without a reference, like `+12%!!` → `+12% vs last month`
- Wordy placeholders, like `Search anything...` → `Search`
- Hype words, like supercharge, seamless, unlock, magic, revolutionise → what the thing does
- Trailing periods on labels and buttons → none
- Fake-looking data, like `$123,456` or `[X]` → plausible numbers

## Components

- Glowing pills for counts, plans, shortcuts or status → quiet mono text or a keycap
- `PRO`, `New`, `Beta` badges everywhere → remove, or one quiet text badge
- Every element a full pill → radius by size, nested radius maths
- Charts with rainbow, glowing or pill-shaped bars, or uppercase day labels → one or two series, muted grid, mono labels, one highlight colour
- Every chart or stack in several shades of the accent, so nothing leads → neutral steps, with the accent on the one thing that matters
- Sparklines or mini bars added to every stat card → the number, its label and its change
- Equal cards side by side, each with the same layout → one main chart, compact stats, varied widths
- Logo as a gradient tile with a sparkle, or a glossy orb → product name as text, plus a flat mark

## Landing pages and heroes

- A pill badge above the headline, like `Introducing X 2.0` → remove, or a quiet text link if it is real news
- A headline that could fit any product, like `Supercharge your workflow with AI` → say what the product does, for whom
- Gradient or shimmer on the headline → solid text
- Floating blobs, orbs, grids or glowing lines behind the hero → plain background, or one real product visual
- Everything stacked and centred, headline, text, buttons and a picture below → an asymmetric split, or text over a large product view
- Three or more buttons, or chips and avatars under the buttons → one primary and at most one secondary action
- `Trusted by 10,000+ teams` or five stars without a source → ask whether it is real, then make it specific or remove it
- Parallax and elements floating on scroll → static layout, motion only with a purpose
- Feature cards with an emoji, a bold title and a vague line → fewer features, concrete copy, line icons or none

## Visuals

- Glossy 3D blobs, orbs, liquid chrome or a purple nebula as the hero visual → the product itself, or one concrete picture of what it does
- Stock robots, glowing brains, circuit lines or holograms for anything AI → remove, or show what the AI produces
- Text, fake buttons or a fake logo baked into an image → real text in the page, a clean image without text
- An image with a hard edge that does not blend into the page → background matched to the page, soft mask at the edges
- A visual on every section → one visual where it helps, usually only the hero

## Motion

- `animate-pulse`, `animate-ping` or breathing glows on things that are not live → static
- `transition-all` and `hover:scale` on cards and buttons → colour or surface step on hover, a small scale down on press
- Bouncy springs and overshoot on simple UI → one ease-out curve
- Everything flying in on load from different directions → one short fade and rise, with a small stagger
- Animating width, height, top or left → transform and opacity

## Template look

These are not slop, but a cleaned-up screen falls back to them when nobody made a decision. Check for them after the passes.

- A grey page, a default sans font and one brand colour on the button, on a product whose world is warm or bright → a palette tinted toward the product's world, and an accent from it
- A headline that would fit another product if you swapped the name → say what this product does, in its own nouns
- A hero visual that is an empty box or a generic picture → a product preview in code, or an image from the product's world
- Every product getting the same layout, type and palette → let the direction choose

---

Part of unslop by Damir Sokolovsky ([@heydamir](https://x.com/heydamir)), CC BY 4.0. Keep this credit in copies and adaptations.
