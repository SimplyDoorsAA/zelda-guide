# Taner's Quest Guide

An unofficial, kid-friendly guide for The Legend of Zelda: Ocarina of Time on Nintendo Switch 2 (Nov 2026 remake). Not made by or connected to Nintendo. All words, icons and maps are original.

- `index.html` — the whole app
- `data.js` — the guide content (built by `build_data.py` from the research files)
- `sw.js` — keeps the app working offline
- `tests/test_app.py` — automated checks (run `python3 tests/test_app.py`, needs Playwright browsers)
- `tests/webkit/` — Safari-engine checks used for v1.1 (selenium + WebKitGTK; `mk_t.py` makes a test copy with a fake voice)

## What's new in 1.1
- Sticker book: a sticker for each part of the story and each full set, with a "New sticker!" party.
- Play-time timer (grown-ups set it in Settings): warning at 5 minutes, chime and message at the end.
- Search in Journey (grown-up mode).
- Read-along: words light up as they are read out (kid mode, if the device supports it).
- Many fixes: restore after "Start over", a clock set back no longer hides progress, safer saving, voice picks Enhanced/Premium voices, layout fixes for phones, landscape and big zoom, game info fixes.

## Rules for every update
1. Never change or reuse a step id (`c01`, `a24`…). Add new ids instead. Progress is saved by id.
2. Bump `VERSION` in `sw.js` and `contentVersion` in the research `extra.json`.
3. Run the tests. `tests/fixture_v1.json` is a saved old progress file that must keep loading.
4. Nothing goes live without Adem's yes.

## Real-device checklist (Adem, ~10 minutes, before Taner uses it)
1. iPad: open the link in Safari, tap Share, then Add to Home Screen. Open it from the new icon.
2. Tap "Read it to me". You should hear a clear woman's voice. If it sounds robotic, go to iPad Settings, then Accessibility, then Spoken Content, then Voices, then English, and download "Ava (Enhanced)". Then pick it in the guide under Grown-ups, then Reading voice.
3. Tap "I did it!" twice, close the app fully (swipe it away), and open it again. The ticks should still be there.
4. Turn on Airplane Mode and open the app. It should still work.
5. Add one Switch screenshot to a step with the camera button.
6. Grown-ups, then Backups, then "Save progress backup", then save to Files or iCloud Drive.
7. Turn on "Keep screen on" if the iPad sleeps while it's next to the TV.
