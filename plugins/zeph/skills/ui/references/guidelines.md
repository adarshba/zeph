# Interface guidelines

Adapted from vercel-labs/web-interface-guidelines (434b7f91364665f2f733b310ec54809bf8f37937), MIT, Copyright (c) 2025 Vercel Labs

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

Modified: condensed to one line per rule. The upstream's brand-specific copywriting section is left out; the skill's Build mode covers copy.

## Interactions

- **Keyboard works everywhere.** Every flow is keyboard-operable and follows the WAI-ARIA Authoring Practices patterns.
- **Clear focus.** Every focusable element shows a visible ring. Use `:focus-visible` over `:focus`, `:focus-within` for grouped controls. Never `outline: none` without a replacement. Sticky headers, footers, banners and overlays never cover the focused element.
- **Manage focus.** Trap, move and return focus per the WAI-ARIA patterns.
- **Hit targets.** Visual and hit targets match. A visual target under 24px gets a hit target of at least 24px; on mobile, at least 44px.
- **Mobile input size.** `<input>` font size is at least 16px on mobile, so iOS Safari doesn't zoom on focus.
- **Respect zoom.** Never disable zoom (`user-scalable=no`, `maximum-scale=1`).
- **Hydration-safe inputs.** Inputs keep focus and value through hydration.
- **Don't block paste** in `<input>` or `<textarea>`.
- **Loading buttons** show an indicator and keep their label.
- **Minimum loading duration.** Spinners and skeletons wait ~150–300 ms before showing and stay ~300–500 ms once shown, so fast responses don't flicker.
- **URL as state.** Filters, tabs, pagination, expanded panels, anything held in local component state, live in the URL so share, refresh and Back/Forward work.
- **Optimistic updates.** Update at once when success is likely; on failure, show an error and roll back or offer Undo.
- **Ellipsis for follow-ups and progress.** "Rename…", "Loading…", "Saving…".
- **Confirm destructive actions**, or offer Undo with a safe window.
- **Touch.** `touch-action: manipulation` on controls; set `-webkit-tap-highlight-color` deliberately.
- **Forgiving interactions.** Generous hit targets, clear affordances, predictable behaviour.
- **Tooltip timing.** Delay the first tooltip in a group; its peers open with no delay.
- **Overscroll.** `overscroll-behavior: contain` in modals and drawers. To stop desktop rubber-banding, set `overscroll-behavior: none` on `<html>` inside `@media (pointer: fine)`, keeping coarse-pointer defaults for pull-to-refresh; `none` also kills scroll chaining and swipe navigation, so test hybrid touch devices.
- **Scroll positions persist** across Back/Forward.
- **Autofocus** only on desktop with a single primary input; rarely on mobile, where the keyboard shifts layout.
- **No dead zones.** Anything that looks interactive is interactive.
- **Clean drag.** Disable text selection and set `inert` on the dragged element while dragging.
- **Gestures have alternatives.** Every drag, swipe, pinch or path gesture also works by tap, click and keyboard, unless the gesture is essential.
- **Links are links.** Navigation uses `<a>` or the router's link, never `<button>` or a clickable `<div>`, so new-tab clicks work.
- **Announce async updates** (toasts, inline validation) with polite `aria-live`.
- **Locale-aware shortcuts.** Shortcuts work on non-QWERTY layouts and show platform symbols.

## Animation

- **Honor `prefers-reduced-motion`** with a reduced variant; muted decorative loops stop under it.
- **Prefer CSS**, then the Web Animations API, then JS libraries; keep animation off the main thread.
- **Compositor-friendly.** Animate `transform` and `opacity`, not `width`, `height`, `top` or `left`.
- **Necessity.** Animate only to clarify cause and effect or for deliberate delight.
- **Easing fits what changes** (size, distance, trigger).
- **Interruptible.** User input cancels an animation.
- **Input-driven.** No autoplay except muted, non-essential loops. Motion over 5 seconds beside other content has pause, stop or hide.
- **Transform origin** sits where the motion physically starts.
- **Never `transition: all`.** List the properties.
- **SVG transforms** go on a `<g>` wrapper with `transform-box: fill-box; transform-origin: center`.

## Layout

- **Optical alignment.** Nudge ±1px when perception beats geometry.
- **Deliberate alignment** to a grid, baseline, edge or optical centre. Nothing lands by accident.
- **Balanced lockups.** Icon and text side by side match in weight, size, spacing and colour.
- **Responsive coverage.** Check mobile, laptop and ultra-wide (zoom to 50% to simulate).
- **Safe areas.** Full-bleed layouts use `env(safe-area-inset-*)`.
- **No stray scrollbars.** Fix the overflow; test with scrollbars always shown.
- **Let the browser size things.** Flex, grid and intrinsic sizing over measuring in JS.

## Content

- **Inline help first**; tooltips last.
- **Stable skeletons** mirror the final content exactly.
- **Accurate `<title>`** for the current context.
- **No dead ends.** Every screen offers a next step or a way back.
- **All states designed:** empty, sparse, dense, error.
- **Typography.** Curly quotes, `…` not `...`, no widows or orphans (`text-wrap: balance` on headings), `font-variant-numeric: tabular-nums` for compared numbers.
- **Non-breaking spaces** glue units, shortcuts and names: `10&nbsp;MB`, `⌘&nbsp;+&nbsp;K`.
- **Status beyond colour.** Pair colour with a text label.
- **Icons have text equivalents**; icon-only buttons have an `aria-label`; decorative icons are `aria-hidden`.
- **Accessible names without visible labels.** A layout may hide labels; assistive tech still gets them. Check the accessibility tree.
- **Semantics before ARIA.** Native `button`, `a`, `label`, `table` first.
- **Headings and skip link.** Hierarchical `<h1>`–`<h6>`, a "Skip to content" link, `scroll-margin-top` on anchored headings.
- **Accessible media.** Caption speech and meaningful sound, transcribe audio-only content, describe essential visuals, hide decorative media, keyboard-operable controls. Images carry `alt` (`alt=""` when decorative).
- **Resilient to user content.** Short, average and very long input all fit: truncate, clamp or wrap, and give flex children `min-width: 0`.
- **Locale-aware formats.** Dates, times, numbers and currency through `Intl`, never hardcoded.
- **Language from settings.** `Accept-Language` and `navigator.languages`, never IP or GPS.
- **Shield verbatim text.** Brand names, code and identifiers get `translate="no"`.
- **Brand assets from the logo.** Right-clicking the nav logo offers the brand resources.

## Forms

- **Enter submits** when the focused input is the only control, or from the last control. In `<textarea>`, ⌘/Ctrl+Enter submits and Enter adds a line.
- **Labels everywhere.** Every control has an associated `<label>`; clicking it focuses the control.
- **Submission.** Submit stays enabled until the request starts, then disables with a spinner and sends an idempotency key.
- **Don't block typing.** Accept any input and show validation feedback.
- **Don't pre-disable submit.** Incomplete forms submit to surface validation.
- **Checkboxes and radios** share one generous hit target with their label.
- **Errors sit next to their fields**; on submit, focus the first one.
- **Autofill.** Set `autocomplete` and a meaningful `name`.
- **Spellcheck off** for emails, codes and usernames.
- **Right `type` and `inputmode`.**
- **Placeholders** show an example value or pattern and end with `…`.
- **Unsaved changes** warn before navigation.
- **Password managers and 2FA** work; one-time codes can be pasted.
- **Keep password managers off non-auth fields:** avoid reserved names, use `autocomplete="off"` or a specific token such as `one-time-code`.
- **Trim input**, since text replacements can add trailing whitespace.
- **Native `<select>`** sets `background-color` and `color` explicitly for Windows dark mode.
- **Controlled inputs** have a change handler, or use an uncontrolled default value.

## Performance

- **Test the matrix:** iOS Low Power Mode, macOS Safari, CPU and network throttling, extensions disabled.
- **Few, fast re-renders.** Profile them.
- **Batch layout reads and writes**; no layout reads during render.
- **Mutations** (`POST`, `PATCH`, `DELETE`) finish in under 500 ms.
- **Cheap keystrokes.** Prefer uncontrolled inputs; keep controlled loops cheap.
- **Virtualize large lists**, or use `content-visibility: auto`.
- **Images.** Preload only above-the-fold images (`fetchpriority="high"`); lazy-load the rest; set explicit dimensions so nothing shifts.
- **Preconnect** to asset and CDN origins.
- **Fonts.** Preload critical fonts; subset with `unicode-range` and only the axes you use.
- **Heavy work off the main thread**, in Web Workers.
- **Video over GIF.** `<video autoplay muted loop playsinline>` with a still fallback, honouring reduced motion. For short non-essential loops, an H.264 MP4 `<picture>` source gated by `prefers-reduced-motion`.
- **Hydration.** Guard date and time rendering against server–client mismatch; suppress hydration warnings only where truly needed.

## Design

- **Layered shadows**: at least an ambient and a direct layer.
- **Crisp edges**: borders with shadows; semi-transparent borders sharpen edges.
- **Nested radii**: child radius ≤ parent, concentric.
- **Hue consistency**: on tinted backgrounds, tint borders, shadows and text the same hue.
- **Accessible charts**: colour-blind-safe palettes.
- **Contrast**: measure with APCA over WCAG 2. Hover, active and focus states have more contrast than rest.
- **Browser chrome matches**: `<meta name="theme-color">` equals the page background; `color-scheme: dark` on `<html>` in dark themes.
- **Text and transforms**: animate a wrapper, not the text node; if smoothing still shifts, promote it with `will-change: transform`.
- **No gradient banding**: fade to dark with a background image rather than a CSS mask.
