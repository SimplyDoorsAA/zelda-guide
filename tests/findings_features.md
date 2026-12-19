# Features test findings: Taner's Quest Guide

Tester: features tester (Playwright, Chromium + WebKit, iPhone / iPhone SE / iPad / iPad landscape sizes).
Scripts: `tests/features/ft1.py` … `ft6_toast_overlap.py` (serve the folder on `localhost:8771` first; `ft3_update.py` makes its own temp copy on port 8772).

Note: `index.html` and `data.js` changed while I was testing (accessibility work plus a data fix). I re-ran every script against the latest files at the end. Findings that the new files already fixed are listed at the bottom.

---

## HIGH

### F1. "You are here" pin is missing on the map in every dungeon (NaN position)
- **Steps:** Get to any dungeon step (for example "Get the compass" in Great Deku Tree), then open the Map tab.
- **What happened:** The pin and its pulse ring are drawn at `cx="NaN" cy="NaN"`, so nothing shows. `wireMap()` then scrolls the map toward the top-left corner. 71 of the 113 story steps are in dungeons.
- **Should happen:** The pin sits on the dungeon diamond next to its parent area.
- **Why:** `G.areas` holds an entry for each dungeon (`{name, dungeon:true}`) with no x/y. So `A[here]` is truthy, `hereXY` becomes the dungeon entry, and `x + offset` gives NaN.
- **Fix:**
```js
const base = here && A[here] && A[here].x != null ? A[here]
           : (here && DUNGEON_AT[here] && A[DUNGEON_AT[here]]) || null;
const hereXY = base;
// keep the existing "if DUNGEON_AT[here] add offset" logic
```
Also add a test: the map on a dungeon step has no `NaN` in `.mapwrap` HTML.

### F2. The "Great job! / Undo" toast covers the next "I did it!" button, so a quick tap undoes the step
- **Steps:** iPad landscape (1180×820) or iPhone 390×844. Tap "I did it!", wait for the scroll, then tap "I did it!" again where it now sits.
- **What happened:** The toast (Undo button) overlapped the visible "I did it!" button after 9 of 12 taps on iPad landscape and 3 to 4 of 12 on iPhone, in both Chromium and WebKit. On a 1280×720 window a double tap ran "did" and then "Undo", so nothing got ticked. Taner will hit Undo by accident.
- **Should happen:** The toast never sits over the main button. Undo should be hard to hit by mistake.
- **Fix:** Move the toast to the top (`top: calc(70px + var(--safet))` in place of `bottom`). Or give `main` extra bottom padding while a toast is showing. Also ignore taps on Undo in the first ~600 ms after the toast appears (`if (now() - toastShownAt < 600) break;`).

### F3. Very fast double tap on "I did it!" skips a step
- **Steps:** iPhone size. Double-tap "I did it!" quickly (Playwright `dblclick` or two taps).
- **What happened:** Two story steps got ticked. Undo only brings back the second one, so the step in between is silently marked done.
- **Should happen:** One tap equals one step.
- **Fix:** In `case 'did'`, ignore a second "did" within ~800 ms, or when `id !== currentStep().id` (the button carries the id of the step it was drawn for):
```js
case 'did': { const cur = currentStep(); if (!cur || cur.id !== id || now() - lastDid < 800) break; lastDid = now(); ... }
```

### F4. Two tabs open at once overwrite each other's progress (ticks lost)
- **Steps:** Open the guide in tab A and tab B (two Safari tabs, or iPad Split View). In A, tap "I did it!" twice. In B, tick a heart piece. Reload either tab.
- **What happened:** Only `hp:hp01` is left. A's `step:c01` and `step:c02` are gone. `save()` writes B's stale in-memory `S` over both copies. The same thing undoes "Start over": a reset in A was partly undone by a tap in B.
- **Should happen:** Every tick from both tabs is kept.
- **Fix:** Merge on every save, and listen for the other tab:
```js
function save(){
  try { const disk = JSON.parse(localStorage.getItem(LS_KEY)||'null'); if (disk && disk.updated > S.updated) S = merge(disk, S); } catch(e){}
  S.updated = now(); ...existing...
}
window.addEventListener('storage', e => { if (e.key === LS_KEY && e.newValue){ try { S = merge(S, JSON.parse(e.newValue)); render(); } catch(_){} } });
```
Reset should write a tombstone (for example ticks set to `{v:false,t:now()}` for every known id) rather than an empty object, so that `merge` can't bring old ticks back.

### F5. App shows a blank screen forever if IndexedDB never answers (known iOS Safari bug)
- **Steps:** Simulate it with `indexedDB.open = () => ({})` (the request never fires success or error). On some iOS versions this happens on the first open after an OS or app update.
- **What happened:** `start()` waits on `await load()`, which waits on `idb()` forever. Nothing renders, not even the Now card.
- **Should happen:** The app renders from localStorage within about a second, and the IndexedDB copy merges in later if it ever answers.
- **Fix:**
```js
const withTimeout = (p, ms) => Promise.race([p, new Promise((_, rej) => setTimeout(() => rej(new Error('timeout')), ms))]);
try { ib = await withTimeout(idb('kv','readonly', s => s.get('state')), 1500); } catch(e){}
```
Also, in `db()`, reset `dbp = null` when the open fails, so a later call can retry.

---

## MEDIUM

### F6. "Could not save on this device" warning is never seen
- **Steps:** Storage becomes full mid-session (simulated by making `localStorage.setItem` throw). Tap "I did it!".
- **What happened:** `save()` calls `toast('Could not save…')`, and the "Great job!" toast replaces it in the same tick. `saveWarned` is then true, so the warning never shows again. Neither the parent nor Taner learns that progress isn't saving.
- **Fix:** Show the warning as a sticky banner at the top of the main view (`if (saveFailed) …` in `render()`) rather than as a toast. Or let `toast()` skip replacing a toast marked "important".

### F7. Journey: ticking any box collapses chapters you opened yourself
- **Steps:** Grown-up mode, Journey tab. Open "Lon Lon Ranch" (or any chapter that isn't the current one) and tick a step inside it.
- **What happened:** `render()` rebuilds the HTML, and only the chapter holding the current step comes back open. The opened chapter closes, the page height changes, and the restored `scrollY` lands somewhere else.
- **Fix:** Remember open chapters before rendering: `const openSet = new Set([...document.querySelectorAll('details.chapter[open]')].map(d => d.dataset.ch));` Add `data-ch="${ci}"` to each `<details>` and set `open` if it is in `openSet` or holds the current step. Better still, update only the clicked tick and the chapter count without a full render.

### F8. "Where are we in the game?" ticks steps out of order (chapters that appear twice)
- **Steps:** Settings, pick "Kokiri Forest", then "Tick up to here".
- **What happened:** It ticks c01–c04 **and c13** ("back to Kokiri", which comes after the Deku Tree), but no Deku Tree steps. Now shows "Find the map and slingshot" while c13 already looks done. Cause: `CHAPTERS` groups steps by name, and "Kokiri Forest" (c01–c04, c13) and "Death Mountain" (c28–c30, c38) both appear twice in the story. Journey also lists c13 under Kokiri Forest, above the Deku Tree.
- **Fix:** Build chapters from runs that sit next to each other (start a new group whenever `st.chapter` changes), or rename the second run (for example "Back to Kokiri Forest"). The "upto" handler should tick by step order: tick every story step whose index in `STEPS` is ≤ the last step of the chosen run.

### F9. Photo backup "Share" may fail on iPhone/iPad (lost user gesture)
- **Steps (code review, couldn't run on a real device):** `backupPhotos()` awaits IndexedDB and a FileReader per photo before calling `navigator.share`. Safari requires `share()` to be called during a user tap. After async work it often throws `NotAllowedError`. The code then falls back to an `<a download>` blob, which is unreliable in a Home Screen app.
- **Fix:** Two steps. Tap 1 builds the file ("Preparing… ✓") and keeps it in a variable. Tap 2 ("Share photos backup") calls `navigator.share` synchronously. Test on the real iPad.

### F10. Guide updates: a step added before Taner's current spot sends "Now" back to it; a `data.js`-only change never arrives
- **Steps:** (`ft3_update.py`) Copy the app, insert a new story step after c02, bump `VERSION`, and update.
- **What happened:** The update flow works: the banner showed, "Update now" reloaded, every old tick was kept, the photo was kept, offline still worked, and old caches were removed. But "What do I do now?" jumped back to the new early step. Also, changing only `data.js` without bumping `VERSION` in `sw.js` never reached the device, because the service worker serves the old cache.
- **Fix:** (a) In `build_data.py`, write `VERSION = 'ootq-taner-' + sha1(index.html + data.js)[:8]` into `sw.js` automatically. (b) Give new steps an `addedIn: <contentVersion>` field. On the first load after an update, auto-tick new story steps that come before the old current step, and show a small "new extra tips were added" note.

---

## LOW

### F11. Restore accepts junk and doesn't clamp values
- A progress file with `"state": "hello"` gets accepted ("Progress restored!") and adds keys `"0"…"4"` to the saved state forever, because `merge` copies "unknown future fields".
- `counts: {"skull:kokiri": {"v": 999}}` shows **999/3** and "999 of 100 gold spiders".
- A tick with a future timestamp (a device with a wrong clock) can't be undone by a later untick once it is restored again.
- **Fix:** In `restore()`, require `typeof d.state === 'object' && !Array.isArray(d.state)`. Only copy extra keys when they are objects or numbers and not numeric strings. In `merge`, keep only `{v,t}` entries with a numeric `t ≤ now()+1 day`. Clamp counts to each area's `count` when rendering (`Math.min(getCount(id), x.count)`).

### F12. Photo restore saves broken pictures
- A photos file with one entry missing `data` calls `fetch(undefined)`, which loads `/undefined` (404 HTML), and saves that as a JPEG. A bad base64 entry is also saved. The toast still says "2 photos restored!".
- **Fix:** Skip entries where `typeof p.data !== 'string' || !p.data.startsWith('data:image/')`, check `res.ok`, and count only real successes ("1 photo restored, 1 skipped").

### F13. Grown-up gate: Enter key does nothing
- Typing the answer and pressing Enter/Go on the iPad keyboard doesn't open grown-up mode. Only the button works.
- **Fix:** Wrap the gate in a `<form>` and handle `submit`, or add a `keydown` Enter handler on `#gateIn`.

### F14. Small dungeon tap targets for a 7-year-old
- Dungeon diamonds are about 39×39 px on iPhone (under the 44 pt guideline). The taps did land correctly in every test (no mis-hits). The new "Places / Dungeons" button list under the map covers this, so this is low.
- **Fix (optional):** Add an invisible `<circle r="30" fill="transparent">` inside each dungeon `<g>`.

### F15. Object URLs never released
- `fillPhotos` pushes every `URL.createObjectURL` into `objURLs` and never revokes them. Each Journey render makes new ones, so memory grows over a long session on an older iPad.
- **Fix:** At the top of `render()`: `objURLs.splice(0).forEach(URL.revokeObjectURL)`.

---

## Things that PASSED (beyond the 44 existing checks)
- No IndexedDB, IndexedDB open error, localStorage throwing, storage quota full: the app renders, "I did it!" works, and photos give a friendly "Could not add that photo" message. No JS errors.
- `speechSynthesis` missing: read buttons are hidden and nothing crashes. `speechSynthesis` throwing on every call: no crash.
- Restore: corrupt JSON, empty file, and a file of the wrong kind all give friendly messages. Restoring the same progress file twice is idempotent. Restoring a photos file twice makes no duplicates. A `__proto__` key in the ticks had no effect.
- End screen: with every story step ticked it shows "You beat the game!" and all chapters done. "Go collecting" works, Map and Journey have no errors, and kid mode works.
- Map: all 33 nodes (21 places and 12 dungeons) can be tapped in kid mode. The dungeon buttons in the area card work. Hit-testing found no node covering another.
- Special characters (`& " ' < > </script> ${x}` and an `onerror` image) in titles, hints and area names display literally. No script ran. Read-aloud text decodes correctly.
- Update flow: banner, "Update now", progress and photos kept, offline after update, offline with `?query` and `#hash`, old caches removed, other apps' caches left alone. A second tab still shows its own banner and updates when tapped.

## Already fixed in the files while I tested (re-checked)
- Hyrule Castle spiders were listed twice with the same counter id (`skull:castle`), so "+" on the second row could *lower* the count (2→1) and the total counted it twice. `data.js` now has one row with count 3, and no duplicate counter ids remain.
- The "Read new steps out loud" (`autoRead`) setting had no switch. There is one now.
