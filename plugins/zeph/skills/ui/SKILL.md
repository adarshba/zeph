---
name: ui
description: "Build, clean up or restyle a UI with a deliberate visual direction, then review it against interface guidelines. Use for /ui, \"build a UI\", \"restyle\", \"clean up this screen\", \"make it look good\", \"review my UI\", or \"accessibility audit\"."
disable-model-invocation: true
---

# UI

Read [the harness map](../pilot/references/harness.md) once per session before you follow this skill.

Adapted from anthropics/skills frontend-design (Apache-2.0, 41bbe19d1a1a7eaab5e7bb9050a417e5c6cffc8f); modified: condensed and merged with interface review. License: [LICENSE-frontend-design.txt](./LICENSE-frontend-design.txt).

Clean up adapts unslop by Damir Sokolovsky (CC BY 4.0, 8091f22aaf303843caf45528541f746b4767e3de); modified: condensed. See [slop.md](./references/slop.md) and [LICENSE-unslop.txt](./LICENSE-unslop.txt).

Three modes. **Build** makes or reshapes an interface. **Clean up** fixes an existing screen in place. **Review** checks one against [the guidelines](./references/guidelines.md). Build and Clean up always end with Review. A request to review, audit or check runs Review alone.

## Build

Work as a design lead whose client rejected every proposal that felt templated. Make opinionated choices for this brief, and take aesthetic risk where it is justified. Where the brief pins down a direction, follow it exactly, even when it asks for a look listed below.

### 1. Ground it in the subject

If the brief doesn't say what the product is, propose one concrete subject, its audience and the design's primary job, and confirm. Use what you know of the user's preferences and project. The subject's industry, materials and vernacular are where distinctive choices come from: a toy for 8-year-olds and a dashboard for analysts look nothing alike. Build with real content throughout.

### 2. Plan a token system

- **Colour:** 4–6 named hex values.
- **Type:** the typefaces and their roles.
- **Layout:** a one-sentence concept and an ASCII wireframe or two, with alignment (left, centred, justified).
- **Principles:** what makes this page unlike any other.

### 3. Review the plan against the brief

Work a similar prompt in your head. Any part of the plan you would have reached anyway is a default, not a choice: revise it and say what changed and why. Today's generated designs cluster around these defaults, so don't spend a free axis on one:

1. a warm cream background (near `#F4F1EA`), a high-contrast serif display and a terracotta accent (near `#D97757`);
2. near-black with one acid-green or vermilion accent;
3. broadsheet layout: hairline rules, zero radius, dense columns;
4. the SaaS-card kit: identical rounded cards, one radius everywhere, the same soft grey shadow, gradient washes as decoration;
5. template chrome: a tracked ALL-CAPS eyebrow over every heading, `A · B · C` meta strings, `WORD — fragment` labels, `#111` standing in for black, monospace for small labels, `→` on every link.

### 4. Build to the plan

- **Hero.** Open with the most characteristic thing in the subject's world: a headline, image, animation, live demo or interaction. A big number with a small label and a gradient accent is the default; use it only when it is truly best.
- **Typography carries the personality.** One family or two clearly distinct ones, chosen for this brief. A clear type scale with intentional weights, widths and spacing. Headline type is part of the design, not a carrier for it. Lines under 80 characters; serif body gets a little more line-height.
- **Typographic tells to avoid:** one accented word in a headline, all-caps labels, labels above content that add nothing.
- **Structure is information.** Borders, numbering, eyebrows and dividers encode something true about the content. Number items only when they are a real sequence.
- **Motion.** One orchestrated moment beats scattered effects. No fade-up on every section or hover lift on every card. Motion that answers a user's action and shows what changed is welcome.
- **Restraint.** Spend boldness in one place, keep the rest quiet, and remove one accessory before you finish.
- **Quality floor, unannounced:** responsive to mobile, visible keyboard focus, reduced motion respected, accessible contrast, a harmonious palette.
- **CSS specificity.** Watch type selectors and element selectors cancelling each other, especially section padding and margins.
- **An existing codebase.** Reuse its component recipe or global class for the surface first, and add local styles only for the real layout delta. Colour comes from its semantic theme tokens, never a raw palette token in a component. Read a spacing or size token's definition before using it; never infer pixels from its name.

### 5. Write the words

- Words make the interface easier to understand and use. Decide what each screen must say before writing it.
- Name things as users know them: "notifications", not "webhook config". Describe, don't sell.
- Active voice. A button says what happens ("Save changes", not "Submit"), and the action keeps its name through the flow: "Publish" leads to "Published".
- Errors say what happened and how to fix it, without apology or vagueness. An empty screen invites the next action.
- Sentence case, plain verbs, no filler. Each element does one job.

### 6. Critique

Look at the result through the app-driving skill when it is installed, at mobile and desktop widths. Compare it with the plan and cut what doesn't serve the brief. Then run Review on the files you touched.

## Clean up

For a screen that already exists. Keep its features, content and section order. Change how it looks, not what it does.

1. **Screenshot before.** Capture the screen at the widths it ships at, through the app-driving skill when it is installed. Keep the image to compare against.
2. **Find the signs.** Go through [slop.md](./references/slop.md) and list each sign with where it lives.
3. **Fix one layer at a time, across the whole screen.** Finish a layer on every element before the next one: spacing, colour, icons, copy, type, layout, details, visuals, motion.
4. **Screenshot after and compare.** Put the before and after side by side. Check that the features, content and section order match the original. Fix anything still on the sign list.
5. **Review.** Run Review on the files you touched.

## Review

1. Scope: the files the user names, otherwise the UI files in the current diff against the base branch.
2. Read [the guidelines](./references/guidelines.md) in full, then each file in scope.
3. Check every rule against every file. Flag a rule only where the code breaks it, not where it merely doesn't show it.
4. Report findings grouped by file, one per line, with no preamble:

```text
## src/Button.tsx
src/Button.tsx:42: Icons have text equivalents — add aria-label="Close" to the icon-only button
src/Button.tsx:67: Never transition: all — list opacity and transform

## src/Card.tsx
pass
```

The rule is its bold name from the guidelines. Keep the fix to one concrete change, and explain only when the fix isn't obvious.

After Build, fix every finding in the files you wrote and rerun Review until it passes. On someone else's code, report and stop unless asked to fix.
