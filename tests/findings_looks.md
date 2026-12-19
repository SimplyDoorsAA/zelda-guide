# Looks / layout / kid-usability findings

Tested: WebKit with an iPhone user agent (so the iOS-only Add to Home Screen banner and guide show), device_scale_factor 2.
Screen sizes: iPhone SE 375x667, iPhone 390x844, iPhone landscape 844x390, iPad 820x1180, iPad landscape 1180x820.
Each size was tested in kid and grown-up mode, with Bigger text off and on.
Scripts: `tests/looks/shoot.py` (all sizes, 304 shots plus auto checks in `tests/looks/auto_checks-*.json`) and `tests/looks/extra.py` (close-up shots, names start with `x-`).
All screenshots are in `tests/looks/shots/` (named `<size>-<mode>[-big]-<view>.png`).

Auto checks found no sideways page scrolling at any size, nothing pushed off the right edge, and no tap target under 44px except the ones listed below. Scenarios used: hint step c02, boss step c12, longest-text step c05.

---

## HIGH

### H1. The icon in the Add to Home Screen banner (and every other `.banner`) has no size, so it fills the screen
- Shots: `shots/se-kid-now.png`, `se-kid-now-full.png`, `iphone-land-kid-now.png`, `ipad-land-kid-end.png`, `se-kid-toast.png`, `se-kid-end.png`
- What's wrong: `.banner` sets no size for its `<svg>`, so the house icon grows to the full card width (300–1000px tall). On iPhone and iPad in Safari (the real first-use setup) the whole first screen is a giant brown house. The "What do I do now?" card, the end screen and the toast all sit below the fold. The same applies to the "update ready" banner (star icon) and the grown-up backup banner (chest icon).
- Fix:
  ```css
  .banner svg{width:32px;height:32px;flex:none}
  ```
  Also in kid mode, show this banner only once (or only in grown-up mode). Its text ("so his progress is kept safe") is written for the parent, and it sits above the kid's card every time.

### H2. The chapter icons in Journey have no size, so each chapter header is ~200px of a giant person shape
- Shots: `shots/se-parent-journey.png`, `x-se-parent-journey-closedchapters.png`, `ipad-parent-journey.png`
- What's wrong: there is no CSS for `.chapter>summary svg`. The child/adult icon renders about 180px wide, and chapter names get squeezed into a narrow column ("Great / Deku / Tree"). The Journey list becomes very long and hard to scan.
- Fix:
  ```css
  .chapter>summary svg{width:34px;height:34px;flex:none}
  ```

### H3. Map labels collide with each other and with the dungeon diamonds, and some are cut off at the edges
- Shots: `shots/x-map-whole.png`, `se-kid-map.png`, `ipad-kid-map.png`. The auto list is in `auto_checks-se.json` under "map-overlaps" (11 collisions).
- What's wrong:
  - "Temple of Time" runs into "Mountain Trail".
  - "Zora's River" runs into "Zora's Domain".
  - The Ranch circle covers the "Hyrule Field" label (it reads "yrule Field").
  - Diamonds sit on top of the labels for Kakariko (Well), Kokiri Forest (Deku Tree), Lake Hylia (Water), Fortress (Gerudo Training Ground) and Colossus (Spirit). Fountain is covered by both the Jabu and Ice diamonds.
  - "Zora's Domain" and "Fountain" are cut off at the right edge of the 1000-wide viewBox. "Meadow" is cut off at the bottom.
  - Dungeon diamonds have no text labels, so a kid can't tell which dungeon is which without tapping.
- Fix (data.js `areas` / `dungeonOffset`, plus small SVG changes):
  - Move `templeoftime` to about x 640, y 150 and put its label above the circle, e.g. add `labelDy:-48` and use `y = a.y + (a.labelDy ?? r+22)`.
  - Move `dmtrail` to about x 800.
  - Move `zorasdomain` to x 900, `zorasfountain` to x 900 / y 560, and `meadow` to y 640.
  - Move `lonlon` to about x 400, y 470 so it doesn't cover the Field label.
  - Shift dungeon offsets so diamonds sit above or right of their circle and away from labels: `well:[-60,-30]`, `dekutree:[55,-25]`, `water:[-60,-30]`, `gtg:[55,-20]`, `spirit:[55,-25]`, `jabu:[-60,-20]`, `ice:[55,-40]`.
  - Widen the viewBox to `-20 -10 1040 750` so edge labels fit.
  - Draw the dungeon's short name (e.g. "Deku Tree") in 16px under each diamond, or a dungeon number that matches the legend.

---

## MEDIUM

### M1. The "Show me how" button is invisible inside the banner
- Shots: `shots/se-kid-now.png`, `ipad-kid-hints-armed.png`
- What's wrong: `.btn.gold` sits on the gold `.banner`, so it looks like plain text with no button shape.
- Fix: `.banner .btn{background:#fff;color:#3a2600;box-shadow:0 2px 0 #0002}`, or use `.btn.blue` in banners.

### M2. Short words in the toast wrap onto two lines ("Great / job!")
- Shots: `shots/se-kid-toast.png`, `iphone-kid-toast.png`
- What's wrong: `left:50%` with `translateX(-50%)` makes the toast shrink to its content width, so the text wraps.
- Fix: `.toast{width:max-content}` and `.toast span{white-space:nowrap}`. Or use `left:12px;right:12px;margin:auto;width:fit-content;transform:none`.
- Also make the toast background solid (`#111e` or `#1e2a33`). At `#111c` the text behind it shows through on the cream cards (`se-kid-photo-thumb.png`).

### M3. The Add to Home Screen guide opens scrolled to the bottom, so its title is cut off
- Shots: `shots/se-kid-homeguide.png`, `iphone-land-kid-homeguide.png`
- What's wrong: `modal()` focuses the first button ("Got it", at the bottom), which scrolls the card. The "Add to Home Screen" heading and step 1 are hidden on SE and in landscape.
- Fix: in `modal()`, focus the card instead and scroll it to the top: `const c=$('#layer .card'); c.tabIndex=-1; c.focus({preventScroll:true}); c.scrollTop=0;`. Also add safe-area padding to the overlay: `padding:calc(20px + var(--safet)) 20px calc(20px + var(--safeb))`.

### M4. Little room for content in phone landscape
- Shots: `shots/iphone-land-kid-now.png`, `iphone-land-kid-hints-all.png`, `iphone-land-parent-*`
- What's wrong: the header (~54px) and tab bar (~78px) use about 34% of a 390px-tall screen, leaving about 250px for the card.
- Fix:
  ```css
  @media (max-height:500px){
    .top{position:static;padding-top:6px;padding-bottom:6px}
    .tabs button{min-height:48px;flex-direction:row;gap:8px}
    .tabs button svg{width:26px;height:26px}
    main{padding-bottom:calc(76px + var(--safeb))}
    .now .bigicon{width:80px;height:80px}
    .now .bigicon svg{width:52px;height:52px}
  }
  ```

### M5. On iPad portrait (820 wide) the map is cut off on both sides and needs sideways scrolling
- Shot: `shots/ipad-kid-map.png` (Colossus and Wasteland are cut off on the left)
- What's wrong: `.mapinner{min-width:900px}` only resets to 0 at 900px and wider.
- Fix: change the media query to `@media (min-width:700px){.mapwrap .mapinner{min-width:0}}`. On phones, a 760px minimum width is enough.

### M6. Headings hide under the sticky header when jumping to a section
- Shot: `shots/x-se-parent-tips-boss.png`. Same with the Collect counter buttons that jump to a section.
- What's wrong: there is no scroll margin, so the jumped-to heading lands under the 54–80px sticky header.
- Fix: `h2.sec,[id^="c-"]{scroll-margin-top:calc(90px + var(--safet))}` and `#areaInfo{scroll-margin-top:90px}`.

### M7. Gold spiders list shows "Hyrule Castle" twice, and both rows share one counter
- Shot: `shots/x-se-kid-collect-c-sk.png`
- What's wrong: in data.js `skulltulasByArea`, two entries use `area:"castle"` (counts 2 and 1). Both rows read and write `skull:castle`, so tapping + on one row also changes the other, and the two rows have different maximums. In kid mode the notes are hidden, so the two rows look identical.
- Fix: merge them into one row `{area:"castle", count:3}`, or give the second one its own id (e.g. `area:"ganoncastle"` with name "Outside Ganon's Castle (grown-up)").

### M8. The armed eye button doesn't look armed
- Shots: `shots/se-kid-hints-armed.png`, `ipad-kid-hints-armed.png`
- What's wrong: after the first tap on the eye, the only cue is a text line below the hints, which is off-screen on iPhone. The eye button itself looks unchanged. A 7-year-old won't read the cue (it is spoken, but only once).
- Fix: add an `armed` class when `answerArmed===st.id`: `.bulb.armed{background:var(--gold);box-shadow:0 0 0 6px #fff,0 0 0 10px var(--red);animation:wob .6s ease-in-out 2}`. Also move the "Tap the eye again" line to just under `.hints`, above the hint texts.

### M9. Header title wraps to two lines in grown-up mode and with Bigger text
- Shots: `shots/se-parent-now-full.png`, `se-parent-journey.png`, `se-kid-big-longstep.png`
- What's wrong: the wide "Grown-up mode" pill squeezes the title into "Taner's Quest / Guide", making the header 80px tall.
- Fix: `.top h1{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0}`. Shorten the pill to "Grown-up" or "Parent". In `body.big .top h1`, keep `font-size:18px` (don't scale the header).

### M10. With Bigger text, the "Grown-ups" tab label breaks onto two lines ("Grown- / ups")
- Shot: `shots/se-kid-big-longstep.png`
- Fix: `.tabs button{font-size:13px;white-space:nowrap}` (fixed px, so Bigger text doesn't scale the tab bar), or rename the tab "Parents".

---

## LOW

### L1. The speaker button inside a hint sits on the text line and makes that line extra tall
- Shots: `shots/se-kid-hints-all.png`, `ipad-kid-hints-full.png`
- What's wrong: the `.btn.small` is inline, so the last text line gets about 48px of leading.
- Fix: `.hinttext{display:flex;gap:10px;align-items:flex-start}`, wrap the text in a `<span style="flex:1">`, and keep the button `flex:none` on the right.

### L2. The camera button has no word, and the Delete photo button in the viewer is as big as Close (kid mode)
- Shots: `shots/se-kid-now.png`, `se-kid-photoviewer.png`
- Fix: hide Delete in kid mode, or make it `.btn.small` with a plain style placed below. On the Now card a 7-year-old won't guess the camera's purpose; it could be hidden in kid mode, since adding photos is a parent job.

### L3. Tick boxes are 52px in kid mode (the kid target is ~60px)
- Shot: `shots/x-se-kid-collect-c-hp.png`
- Fix: `.tick{width:60px;height:60px}` and `.step{grid-template-columns:64px 1fr}`.

### L4. Settings checkboxes are 30x30px
- Shot: `shots/x-se-parent-settings-full.png`. The whole label row is tappable, so this is only cosmetic.
- Fix: `.switch input{width:44px;height:44px;accent-color:var(--green)}`.

### L5. The Sources links in Journey are small (17px tall), and so is their summary (21px)
- Shot: `shots/x-se-parent-journey-sources.png`. This is grown-up only.
- Fix: `.step details summary{min-height:44px;display:flex;align-items:center}` and `.step details a{display:block;padding:8px 0;overflow-wrap:anywhere}`.
- The "Big maps online" links are only 21px tall (`se-kid-map.png`). Make each `.listrow` a full-row link with `display:block;padding:10px 0`.

### L6. Boss cards on the Tips page are double-framed (cream card around a purple card)
- Shot: `shots/x-se-parent-tips-boss.png`
- Fix: render `bossHTML(s)` directly, not inside `.card`, and add `margin-bottom:12px`.

### L7. Chapter progress dots wrap to 2 rows on iPhone (17 dots at 18px)
- Shot: `shots/se-kid-now.png`
- Fix: `.prog i{width:12px;height:12px}` at under 420px wide, or `gap:4px`.

### L8. The number box in the grown-up check shows a tiny spinner
- Shot: `shots/se-kid-settings.png`
- Fix: `input[type=number]::-webkit-inner-spin-button{display:none}`.

### L9. Big empty desert area on the left third of the map in landscape
- Shot: `shots/x-map-whole.png`. Not broken, just wasted space.
- Fix: move Gerudo places a bit toward the centre (x +60), or tint the desert lighter so it reads as background.

---

## Could a 7-year-old use the Now card without reading much? (with H1 fixed)
Yes. The card has a big icon, a short title of 2–6 words, one or two short sentences, a big blue "Read it to me" button, three round hint buttons (bulb, bulb, eye) and a huge green "I did it!". "Read it to me" is the most important button and is well placed.

Suggestions:
- Kid mode could hide the area chip text (small grey "Kokiri Forest · …").
- Kid mode could hide the "After that" card.
- The hint bulbs could show "1 2 3" bigger. The current number is 0.75em in the corner and hard to see.
- In kid mode, the hint text is grown-up length. Answer hints average 26 words (max 44), and 19 of them are over 30 words. They include hedge words: c02 says "One source says…" and c41 says "One guide says it may be…". These are fine when read aloud, but a kid version of the answer, or dropping the hedging in kid mode, would help.

## kidTitle / kidSay scan (all 124 steps)
- No kidSay is over 18 words. The average is 12.4 words and the longest is exactly 18.
- No kidTitle is over 5 words. The longest is 27 characters ("Fix the green ghost picture").
- The longest word anywhere is 15 characters ("falling-ceiling"), so nothing long enough to break the layout.
- Harder words for an early reader (fine when read aloud, but simpler words help):
  - c24 "gravekeeper" → "grave digger man"
  - a34 "whirlpools" → "spinning water"
  - a13 and a67 "elevator" → "lift"
  - c49 "platforms" → "floors"
  - c45 "ledge" → "edge"
  - c32, a53, a55 "statue": keep it, it's common.
  - a55 "bomb-mouse": OK.

## Does anything look like Nintendo art?
No. All icons are simple generic shapes (sword, shield with a plain cross, heart, chest, fairy as two blue ovals, a purple crown for bosses). The header logo is a four-point compass star in a gold circle, not a Triforce. There are no game screenshots, logos or character drawings, and the map is an abstract circles-and-lines diagram.
The only Nintendo items are text names (Hyrule, Navi, Queen Gohma, etc.), which is normal for a fan guide. The footer and About disclaimers are present.
