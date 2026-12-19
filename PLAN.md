# Plan: "Hero's Path" — Ocarina of Time (Switch 2 remake) guide for a 7-year-old and his dad

## Who and where
- Users: Taner (7, early reader) with his dad Adem (non-coder). Used on iPhone and iPad next to the TV, sometimes with no internet.
- Personal app. Hosting target: GitHub Pages in a NEW repo under Adem's GitHub account (SimplyDoorsAA), same pattern as his PoE 2 Leveling Companion. Nothing goes live without Adem's yes (launch setting A).
- Free only: static files, no server, no paid APIs, no accounts.

## Content rules
- Switch 2 remake only. Research comes from remake-specific sources, cross-checked in 2+ sources, each fact tagged high/medium/low confidence. Old N64/3DS info used only where a remake source confirms it.
- All text in my own words. No Nintendo art, screenshots, logos, music, or drawings of characters. Icons, maps and app icon are original shapes drawn in SVG code. Place and item names used as plain text only.
- A fact-checker agent checks every walkthrough step against sources before release; low-confidence steps get a small "double-check" badge in parent mode.

## Files (one folder, no build tools)
- index.html: the whole app (HTML + CSS + JS), works when opened alone.
- data.js: guide content (steps, collectibles, songs, maps links) as one JS object with a contentVersion number.
- sw.js: service worker (a small background script that saves the app on the device so it opens with no internet). Cache-first for app files, versioned cache name, old caches deleted on update. The app must also work when service workers are unavailable (e.g. inside a preview).
- manifest.webmanifest + icons (PNG made from an original SVG) so it can be added to the Home Screen as an app.

## Screens
1. Home ("What now?"): big card showing the NEXT unticked main-story step: icon, short kid title, 1–2 kid sentences, area badge, "Read it to me" button, big "I did it!" button, "Help me" (hints). Progress bar by chapter ("3 of 12 dungeons"). Undo after "I did it!".
2. Journey: full ordered walkthrough grouped by chapter (Kokiri Forest → … → Ganon). Each step has a tick box, kid text or parent detail depending on mode, hints, tips, boss card, "Add my photo" button, and a remake-change note.
3. Map: original SVG of Hyrule as a simple node-and-path diagram (areas as rounded shapes, roads as lines, dungeons as special markers), pulsing "You are here" on the current step's area, tap an area to see its steps. Links to free interactive remake maps online (open in a new tab).
4. Collect: trackers for 36 Heart Pieces (individual tick list), 8 Heart Containers, 100 Gold Skulltulas (counter per area with +/−), 13 songs, 5 bottles, 6 Great Fairies, key items. Kid view shows big counters with icons.
5. Tips: boss tips, useful items, general tips, and "What changed in the remake" (parent mode).
6. Settings (parent): mode switch, voice choice + test, text size, backup/restore, "How to add to Home Screen", reset (with typed confirmation).

## Kid mode vs parent mode
- Kid mode (default): big buttons (min 64px), few words, icons, large font, only the What-now card, map, and collect counters. Hints shown as 3 lightbulb buttons: small nudge → bigger hint → full answer (each needs a tap; answer asks "Are you sure?").
- Parent mode: full detail text, every step, confidence badges, sources, settings. Switching from kid to parent needs a press-and-hold (2 s) so a kid doesn't change it by accident.

## Read it to me
- Browser speech (Web Speech API, built into iPhone/iPad, free, works offline with on-device voices). Prefer a clear English woman's voice from a ranked list (e.g. Samantha, Ava, Allison, Susan, Karen, Moira, Tessa, Serena, Victoria, Zira, Google US English). Parent can pick a different voice in Settings. Rate slightly slow (0.9). Reads the kid text, hint text, or boss tip shown.

## Screenshots
- "Add my photo" on any step: pick from Photos/camera, shrink to max 1600 px JPEG in the browser, store in IndexedDB (the browser's on-device database), shown as thumbnails; tap to view full; delete with confirm.

## Never wipe progress
- Progress saved by stable step ids (never by list position), so adding or reordering steps in updates keeps ticks.
- Saved in localStorage (quick store) AND mirrored to IndexedDB; on load, if one is missing, restore from the other. Data has a schemaVersion and a migration function; unknown ids are kept, never deleted.
- Ask the browser for persistent storage (navigator.storage.persist).
- Backup: "Save a backup file" (JSON with progress + photos) and "Restore from backup". Reminder in Settings if no backup in 14 days.
- Safari can clear site data after 7 days without use unless the app is added to the Home Screen: show a one-time "Add to Home Screen" guide on iPhone/iPad.
- Updates: new service worker waits, app shows "Update ready" and updates on next open; update never touches saved data.

## Testing
- Automated browser tests (Playwright, headless Chromium + WebKit at iPhone and iPad sizes): ticking, undo, What-now advances, hints reveal in order, mode lock, map marker moves, collect counters, photo add/delete, backup → wipe → restore, reload keeps progress, offline load after first visit, simulated "update" with new data.js (added + removed steps) keeps progress.
- Tester agents: features, looks/layout (screenshots at iPhone and iPad sizes, portrait and landscape), accessibility (contrast, tap size, labels, reduced motion), fact-checker (every step vs sources).

## Delivery
- Private test copy published as a Claude artifact so Adem can try it on his phone (offline mode can't be tested there).
- After his yes: create the GitHub repo, push, turn on GitHub Pages, check the live site.

## Changes after the Fable plan check
- Name: "Taner's Quest Guide" (not "Hero's Path", which is a Nintendo feature name). Footer: unofficial fan guide, not affiliated with Nintendo. noindex. Icon: original compass-star, no Triforce/shield. Map is a schematic, not traced.
- All storage keys, the database and caches use the prefix "ootq-taner"; only that prefix is ever deleted. Never clear() (other apps share simplydoorsaa.github.io).
- Saves are timestamped per tick; the two copies merge by "latest change wins" per item, never one copy overwriting the other.
- Be honest: localStorage + IndexedDB can be wiped together; the real protection is the backup file. Backup via the iOS Share sheet (falls back to download), progress-only backup kept tiny and separate from the photo backup. Backup nudge on the Home screen in parent mode after each finished chapter, not hidden.
- Add-to-Home-Screen guide shows before the first tick on iPhone/iPad; warn that Safari-tab, Home-Screen and test-copy progress are separate.
- Updates: all files cached as one versioned set; "Update now" button; check for updates when the app comes back into view; fetch with no-cache.
- Speech: pick voice at tap time, cancel() before speak(), fall back to default English, hide button if unsupported; iOS voice names only. Auto-read option.
- Totals come from researched data, never hard-coded.
- "Where are we?" picker ticks whole chapters for a game already in progress.
- Relative paths everywhere; 180px apple-touch-icon.
- Photos downscaled with createImageBitmap to max 1280px.
- Parent gate: simple sum question an adult answers quickly (not a long-press). Icon-based confirms for kids.
- Keep-screen-on (Wake Lock) option.
- Testing: a saved "version 1" progress file kept as a permanent test fixture; a short real-device checklist for Adem before Taner uses it.
