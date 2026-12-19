# Accessibility findings – Taner's Quest Guide

Tested 2026-12-19 against `index.html` and `data.js` as built (app 1.0.0). No app files were changed.

**How it was tested**
- `tests/a11y/audit.py` runs axe-core 4.x (WCAG 2.0/2.1/2.2 A+AA plus best-practice) on every view in kid mode (Now, Map, Collect, Grown-ups) and grown-up mode (Now, Journey, Map, Collect, Tips, Settings). It uses two Now states: step c02, which has hints, and step c12, a boss step. It also checks tap targets, accessible names, headings and the Tab order with the focus style, and it checks focus after ticks, hints, counters and "I did it!". The same script covers the dialog (focus trap, Escape, focus return), the toast live region, reduced motion, and 200% zoom (195×422 for iPhone, 410×590 for iPad). It runs in Chromium and WebKit, and its output is in `tests/a11y/results.json` with screenshots in `tests/a11y/shots/`.
- `tests/a11y/ax_webkit_map.py` dumps the map's ARIA tree. `tests/a11y/zoom_journey.py` measures the clipping in Journey at 200%.
- Contrast was measured with axe and also calculated by hand from the CSS colours.
- **Not tested:** real VoiceOver on a real iPhone or iPad. The VoiceOver statements below come from the ARIA spec and known Safari behaviour. Treat them as "very likely" and confirm them on a device.

**Clean results:** axe found no text-contrast failures. Every button has some accessible name. `lang="en"` is set, and page zoom is not blocked. The kid tab bar targets are at least 60 px. The "I did it!" button (84 px) and the hint bulbs (84 px) are big. The tick boxes use `role="checkbox"` with an `aria-checked` that is kept up to date. The `.pulse` animation stops under reduced motion. Every boss has a kid tip with a "Read the boss tip" button.

---

## HIGH

### H1. Focus is lost every time something is ticked, counted, hinted or marked done
**Where:** Collect tick boxes, gold-spider +/− buttons, Journey tick boxes, hint bulbs, "I did it!", Undo, the backup nudge and others. These all go through `render()`, which replaces `#main.innerHTML`.
**What's wrong:** after the action, `document.activeElement` is `<body>`. This happened in both Chromium and WebKit for tick, +, hint and "I did it!". A VoiceOver user is sent back to the top of the page after every tick, so they never hear the new state ("checked", "3/5"). A keyboard user has to Tab from the top again. With 97 tick rows in Collect, the list is close to unusable this way.
**Fix:** put focus back on the matching control after each re-render. Every control already has a stable `data-act` and `data-id` (with `data-i` and `data-d` on some).
```js
function render(){
  const a = document.activeElement;
  const key = a && a.dataset && (a.dataset.act || a.dataset.tab)
    ? `[data-act="${a.dataset.act||''}"][data-id="${a.dataset.id||''}"]${a.dataset.i?`[data-i="${a.dataset.i}"]`:''}${a.dataset.d?`[data-d="${a.dataset.d}"]`:''}`
    : null;
  /* ...existing render code... */
  if (key){ const el = document.querySelector(key); if (el) el.focus({preventScroll:true}); }
}
```
For "I did it!", the button disappears, so move focus to the new step's heading instead. Make it focusable with `tabindex="-1"` on `<h2 id="nowTitle">`.
```js
case 'did': { /* ... */ render(); const h = $('#nowTitle'); if (h) h.focus(); /* toast ... */ }
```
For the +/− buttons, also give the count an id and use `aria-live="polite"`, so the new number is spoken: `<b id="cnt-${x.area}" aria-live="polite">`.

### H2. A screen reader may not be able to reach the map places
**Where:** Map view, `viewMap()`: `<svg role="img" aria-label="Simple map of Hyrule…">` wraps 33 `<g role="button" tabindex="0">` nodes.
**What's wrong:** axe reports `nested-interactive` (serious). Under ARIA, the children of `role="img"` are presentational. VoiceOver on iOS usually treats the whole SVG as one picture, so it reads "Simple map of Hyrule. You are here: …" and nothing else. The 21 places and 12 dungeons can't be reached by swiping. Playwright's own ARIA snapshot still lists them, but it does not stand in for VoiceOver, so confirm this on the iPad. When a place is activated, its info card appears in `#areaInfo` with no announcement, and focus stays on the node.
**Fix:** (a) stop calling the SVG an image, (b) add a plain list of places next to it, which also helps a 7-year-old who can't find the dot, and (c) move focus to the info card when it opens.
```js
let svg = `<svg viewBox="0 0 1000 720" role="group" aria-labelledby="mapTitle" aria-describedby="mapHere">`;
// ...after the svg:
out += `<p id="mapHere" class="sr-only">You are here: ${esc(here?areaName(here):'')}</p>
  <details class="card"><summary>List of places</summary>
   ${Object.entries(A).map(([id,a]) => `<button class="btn small" data-act="area" data-id="${id}">${esc(a.name)}</button>`).join(' ')}
  </details>`;
// showArea(): render the card with <h3 tabindex="-1" id="areaTitle">, then if (!quiet) $('#areaTitle').focus();
```
Also mark the decorative layers (river, paths, pin, "You are here" label, "not to scale" text) with `aria-hidden="true"`, so they don't show up as stray text inside the group. Add the shared helper class:
`.sr-only{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}`

### H3. At 200% zoom on iPhone, some tabs are off the screen and can't be reached
**Where:** `.tabs` (position: fixed) at a 195 px CSS viewport. This is what Safari's "aA → 200%" or a large text zoom gives on an iPhone.
**What's wrong:** in grown-up mode the six tabs run from x=6 to x=323 on a 195 px screen. **Collect is partly cut off, and Tips and Settings are fully off the screen.** The bar is fixed, so you can't scroll to them. In kid mode, "Grown-ups" runs from x=151 to x=210 and is cut off. The header (102 px) and the tab bar (77–91 px) also take up **193 of 422 px** (46%), so only about 229 px is left for content. This fails WCAG 1.4.10 Reflow and 1.4.4 Resize text. See `shots/zoom-iphone-parent-now.png` and `shots/zoom-iphone-kid-collect.png`.
**Fix:** let the tab buttons shrink, show icons only when the screen is narrow, and stop the header sticking when it's short.
```css
.tabs button{flex:1 1 0;min-width:0;max-width:140px}
.tabs button span{max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
@media (max-width:340px){            /* phones at ≥ ~115% zoom */
  .tabs button span{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)} /* keep name for VoiceOver */
  .tabs button{min-height:56px}
  .top{position:static}                 /* give space back to content */
  .top .mode{display:none}
}
@media (max-height:500px){ .top{position:static} }
```

---

## MEDIUM

### M1. The dialogs don't trap focus, have no name, and don't return focus when closed
**Where:** `modal()` is used by the Add to Home Screen guide and the photo viewer.
**What's wrong:** focus does go to the first button when the dialog opens. But Tab then left the dialog on all 4 presses, and the page behind is neither `inert` nor `aria-hidden`. The dialog has no `aria-labelledby`. After Escape, focus landed on an unrelated `INPUT` instead of the button that opened the dialog. Tapping the backdrop does nothing.
**Fix:**
```js
let lastFocus = null;
function modal(html, title){
  lastFocus = document.activeElement;
  $('#layer').innerHTML = `<div class="overlay" role="dialog" aria-modal="true" aria-labelledby="dlgT"><div class="card">${html}</div></div>`;
  const h = $('#layer h2'); if (h) h.id = 'dlgT'; else $('#layer [role=dialog]').setAttribute('aria-label', title||'Dialog');
  $('main').inert = true; $('#tabs').inert = true; $('header.top').inert = true;
  const b = $('#layer button'); if (b) b.focus();
}
function closeModal(){
  if (!$('#layer').innerHTML) return;
  $('#layer').innerHTML = ''; $('main').inert = $('#tabs').inert = $('header.top').inert = false;
  if (lastFocus && document.contains(lastFocus)) lastFocus.focus();
}
// backdrop tap: in the click handler, if (e.target.classList.contains('overlay')) closeModal();
```
Give the photo viewer a heading such as `<h2 class="sr-only">Your photo</h2>`. `inert` works in Safari 15.5 and later.

### M2. Toast messages ("Great job!", "Photo saved!", "Backup made!", "Not quite…") may not be read out
**Where:** `toast()` creates a **new** `<div role="status">` with its text already inside and adds it to the page.
**What's wrong:** screen readers, especially VoiceOver with Safari, often don't announce a live region that is added to the page already filled. They only announce changes inside a live region that was already there. The "Great job!" toast also holds the only Undo, and it disappears after 7 s (WCAG 2.2.1 Timing). It sits at the very end of the DOM, after the tab bar, so a keyboard or VoiceOver user can't reach Undo in time.
**Fix:** keep one empty live region in the HTML and put the text into it. Don't remove a toast that has an action while focus is inside it.
```html
<div id="live" class="sr-only" role="status" aria-live="polite" aria-atomic="true"></div>
```
```js
function announce(msg){ const l = $('#live'); l.textContent = ''; setTimeout(() => l.textContent = msg, 50); }
// in toast(): announce(msg); and for actionHTML: don't auto-remove while t.contains(document.activeElement); use 10s+
```
Undo is also reachable from the Journey tick box, so another option is to add a permanent "Undo last tick" button on the Now card.

### M3. Kid mode has no "Read it to me" button on some text Taner needs
**Where and what was found (kid mode):**
| Place | Read button? |
|---|---|
| Now: step card, each shown hint, boss tip | yes |
| **Map: the place card that opens when he taps a place** (story steps, hearts, spiders) | **no** (`areaInfoRead: false`) |
| **Collect: the 31 gold-spider rows** (area name and count) and the spider-house rewards | **no** |
| Collect: section titles ("Heart pieces", "Songs"…) and the 6 counter tiles | no |
| Now: the "After that" preview card | no |
| Now: the "You beat the game!" card | no |
| Hint bulbs: reading a hint takes two taps (reveal, then the speaker) unless the Auto-read setting is on, and that setting is off by default with no switch for it in Settings | partly |

**Fix:** add a speaker button wherever kid-facing text appears, and read hints when they open in kid mode.
```js
// showArea(): after the <h3>
${canSpeak && kidMode() ? `<button class="btn small blue" data-act="say" data-text="${esc(areaName(id)+'. '+ss.map(s=>s.kidTitle).join('. '))}" aria-label="Read about ${esc(areaName(id))}">${icon('speaker')}</button>` : ''}
// hint click: else { ...; if (S.settings.autoRead || kidMode()) speak(st.hints[i]); }
// spider rows: same pattern with data-text="${esc(areaName(x.area))}. ${getCount(...)} of ${x.count} gold spiders"
```
`settings.autoRead` exists in the saved state but has no switch in Settings. Either add a "Read new steps aloud" switch or remove the dead setting.

### M4. Every "Read" button in Collect has the same name, and in Journey there are 124 "Read" and 124 "Add photo"
**Where:** `tickRow()` uses `aria-label="Read"`. The Journey row has the visible text "Read" and "Add photo". Tips has 16 buttons all named "Read the boss tip".
**What's wrong:** VoiceOver's Rotor list of buttons (and Voice Control) shows "Read, Read, Read…" 68 times in kid Collect. Nothing tells you which item each button belongs to.
**Fix:** `aria-label="Read: ${esc(title)}"`, and in Journey add a hidden suffix: `Read<span class="sr-only">: ${esc(st.kidTitle)}</span>`. Do the same for "Add photo" and for "Read the boss tip<span class="sr-only">: ${esc(b.name)}</span>".

### M5. At 200% zoom, Journey text is cut off and Collect scrolls sideways
**Where:** iPhone at 200% (195 px viewport).
**What's wrong:** in Journey, every step's content runs to x=206 while the chapter box ends at x=181. `.chapter{overflow:hidden}` clips it, so about 25 px of every line of text is **lost**. This is the grid track `56px 1fr` with min-content sizing (`shots/zoom-iphone-parent-journey-open.png`). In Collect, the page scrolls sideways (291 px wide on a 195 px screen) because `.listrow` and `.pm` don't wrap.
**Fix:**
```css
.step{grid-template-columns:56px minmax(0,1fr)}
.step, .listrow .txt, .note, .detail{overflow-wrap:anywhere}
.listrow{flex-wrap:wrap}
.listrow .txt{min-width:0;flex:1 1 120px}
```

### M6. The tick-box borders and the focus ring are too faint against the cream cards (WCAG 1.4.11)
**Where:** CSS variables and component colours.
| Item | Colours | Ratio | Needs |
|---|---|---|---|
| Unticked box border `.tick` | #9aa7af on #fff / #fdf8ec | 2.46 / 2.33 | 3:1 |
| Focus ring `--sky` on a cream card | #5fb3e6 on #fdf8ec | **2.18** | 3:1 |
| Focus ring on gold buttons | #5fb3e6 on #f2b632 | **1.27** | 3:1 |
| Text input and select border | #b9c3ca on #fff | 1.79 | 3:1 |
| +/− buttons and hint bulbs against the card | #eef3f6 / #fff3c4 on #fdf8ec | 1.05 | (the icon or text inside identifies them, so this is borderline) |

The focus ring is fine on the dark background, but almost every control sits on a cream card.
**Fix:** use a two-tone ring that shows on any background, and darken the borders.
```css
button:focus-visible,a:focus-visible,input:focus-visible,select:focus-visible,summary:focus-visible,[tabindex]:focus-visible{
  outline:4px solid #0b4f80; outline-offset:2px; box-shadow:0 0 0 7px #fff; }
.tick{border-color:#5f6e78}          /* 4.9:1 on white */
input[type=text],input[type=number],select{border-color:#6b7780}
```

### M7. The focus ring on map places is weak, and the ring rule leaves out `summary` and the map
**Where:** `.area-node` (SVG `<g>`), `<summary>` (Journey chapters, Sources).
**What's wrong:** the `:focus-visible` rule only covers `button, a, input, select`. Map nodes get the browser's thin default ring. In WebKit that is 3 px dark grey around the group's bounding box, which is hard to see on the green map (`shots/map-node-focused.png`). A focused node near the edge also isn't scrolled into view inside `.mapwrap`.
**Fix:**
```css
.area-node:focus{outline:none}
.area-node:focus-visible circle,.area-node:focus-visible rect{stroke:#0b4f80;stroke-width:10}
```
```js
g.addEventListener('focus', () => g.scrollIntoView({block:'nearest', inline:'nearest'}));
```

### M8. The fixed tab bar can hide whatever has focus
**Where:** all long views (Collect, Journey, Settings).
**What's wrong:** while tabbing through Collect, focused tick boxes landed at y=792 on an 844 px screen, underneath the 77 px fixed tab bar (WCAG 2.2 2.4.11 Focus Not Obscured). The sticky header can hide things at the top in the same way.
**Fix:** `html{scroll-padding-top:80px;scroll-padding-bottom:calc(100px + env(safe-area-inset-bottom))}`

### M9. Photo thumbnails can't be opened with a keyboard or VoiceOver
**Where:** `fillPhotos()` renders `<img data-act="viewphoto">` with a click handler only, and every image has the same `alt="Your photo"`.
**Fix:** wrap each one in a button:
`<button class="thumb" data-act="viewphoto" data-pid="${p.id}" aria-label="Open photo ${i+1}"><img src="${u}" alt=""></button>`

### M10. Some kid-mode controls are smaller than the 60 px target, and the map places are under 44 px
| Control (kid mode) | Size | Count |
|---|---|---|
| Map place circles and dungeon diamonds | **≈41×41 px** (below 44) | 33 |
| Collect tick boxes | 52×52 | 68 |
| Collect "Read" buttons | 50×48 | 68 |
| Gold-spider −/+ | 48×48 | 62 |
| "Read this hint" | 50×48 | 1 per hint |
| "Read the boss tip" | 210×48 | 1 |
| Map "Big maps online" links (both modes) | 21 px tall | 8 |
| Journey "Sources" summary (grown-up) | 71×21 | 124 |

**Fix:** in kid mode make the small buttons bigger, and add an invisible larger hit circle to each map node.
```css
body:not(.parent) .tick{width:64px;height:64px}
body:not(.parent) .btn.small{min-height:60px;min-width:60px}
body:not(.parent) .pm button{width:60px;height:60px}
.foot a,.listrow a,details summary{display:inline-block;padding:12px 0}
```
To make the `body:not(.parent)` rules work, add the class with `document.body.classList.toggle('parent', !kidMode())` in `renderTabs()`. For the map, add `<circle r="40" fill="transparent"/>` inside each `.area-node`.

---

## LOW

### L1. Hint bulbs: the visible number isn't part of the name, and there's no state
axe reports `label-content-name-mismatch`. The bulbs show "1/2/3" but are named "Small hint" and so on, so Voice Control's "tap 2" fails. A hint that is already open doesn't announce that it's open.
**Fix:** `aria-label="Hint ${i+1}: ${labels[i]}"` plus `aria-pressed="${i < shown}"`, or `aria-expanded`, with `aria-controls` pointing at the hint text.

### L2. Headings skip a level
axe reports `heading-order`. Collect goes h2 → h4 (area names under "Heart pieces"), and Journey goes h2 → h4 (step titles). Chapter `<summary>` items aren't headings, so VoiceOver's heading rotor can't jump between chapters.
**Fix:** change those `h4`s to `h3`. In Journey, put `<h3>` inside each `<summary>` and make the step titles `h4`.

### L3. The chapter dropdown has no label
axe reports `select-name` as critical, but it's only in grown-up Settings. `#chapSel` has no label.
**Fix:** `<select id="chapSel" aria-labelledby="chapH">` with `id="chapH"` on the "Where are we in the game?" `<h3>`.

### L4. Tick-box names read strangely
The Journey tick box is named "Wake up, Link! done" plus "checkbox, not checked", so VoiceOver says "done … not checked".
**Fix:** `aria-label="${esc(st.kidTitle)}"`, and let the checkbox state do the talking.

### L5. Reduced motion is only partly respected
`.pulse` and transitions stop, but `scrollIntoView({behavior:'smooth'})` and `scrollTo({behavior:'smooth'})` still animate (Collect jump, map card, "I did it!"). `.did:active{transform}` also still moves.
**Fix:**
```js
const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
// use behavior: RM ? 'auto' : 'smooth'
```

### L6. Focus goes to an unnamed `<main>` when you switch tabs, and the page title never changes
`go()` focuses `#main`, so VoiceOver may read the whole view.
**Fix:** focus the view's first `h2` (give it `tabindex="-1"`) and set `document.title = label + ' – Taner\'s Quest Guide'`.

### L7. The counter tiles are read as "0of 36 heart pieces" and contain `<div>`s inside a `<button>`
**Fix:** use `<span>`s styled `display:block`, put a space before "of", and add `aria-label="${n} of ${total} heart pieces. Go to list"`.

### L8. The grown-up gate can't be sent with Enter and the question isn't tied to the box
**Fix:** wrap it in `<form>` (submit → gate), with `aria-describedby` on the input pointing to the question's id. This also makes the iOS keyboard's "Go" button work.

### L9. The voice can talk over VoiceOver
If VoiceOver is on, the app's own speech and VoiceOver speak at the same time. This needs no code change. Just mention it in Settings: "If you use VoiceOver, turn off Auto-read."

### L10. Fixed pixel font sizes don't follow the iOS Larger Text setting
The base text is 18 px, and "Bigger text" makes it 21 px.
**Option:** `html{font:-apple-system-body}` with `body{font-size:max(18px,1.06rem)}`. Text would then grow with the iOS setting. If you do this, test the layout again, because H3 and M5 get worse at large sizes.
