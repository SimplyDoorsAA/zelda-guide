# Research output format (all researchers)

Rules for every researcher:
- ONLY the Nintendo Switch 2 remake of Ocarina of Time (released Nov 5, 2026). Never use an N64/3DS guide for a fact unless a remake source confirms it still holds.
- Cross-check every fact in at least 2 independent remake sources. Record the URLs.
- Mark confidence per entry: "high" (2+ remake sources agree), "medium" (1 good remake source), "low" (conflict or unclear). Write conflicts into "note".
- Write EVERYTHING in your own words. Never copy sentences from sources. Short, plain English.
- Output valid JSON (UTF-8) to the file you are told. Then reply with a 5-line summary and a list of anything you could not confirm.

## Step object (walkthrough researchers)
{
  "id": "c01",                     // c = child, a = adult, then 2 digits in story order
  "chapter": "Kokiri Forest",      // chapter group name
  "age": "child" | "adult",
  "area": "kokiri",                // one of the area ids below
  "kidTitle": "Get a sword!",      // max 5 words, for a 7-year-old
  "kidSay": "Crawl through the little hole. Open the chest.",  // max 2 short sentences, simple words
  "icon": "sword",                 // one of: sword, shield, chest, key, boss, song, map, door, fairy, heart, bomb, bow, hook, boots, horse, talk, climb, swim, fire, water, star, skull, eye, gem, moon, sun
  "detail": "Full parent-level instructions for this step, 2-5 sentences.",
  "hints": ["small nudge", "bigger hint", "full answer"],   // optional, for puzzles in this step
  "tips": ["useful tip"],          // optional
  "boss": { "name": "...", "weakness": "...", "kidTip": "max 1 short sentence", "steps": ["...","..."] },  // optional
  "gets": ["Kokiri Sword"],        // items/songs/rewards gained in this step
  "remakeNote": "What is different from N64 here (if anything)",  // optional
  "confidence": "high|medium|low",
  "sources": ["url", "url"]
}
Aim for 1 step per meaningful objective (roughly 4-8 steps per dungeon including the boss, fewer for town errands).

Area ids: kokiri, lostwoods, meadow, field, castletown, castle, templeoftime, kakariko, graveyard, dmtrail, goroncity, dmcrater, zorasriver, zorasdomain, zorasfountain, lakehylia, lonlon, gerudovalley, gerudofortress, wasteland, colossus,
 dekutree, dodongo, jabu, forest, fire, ice, water, well, shadow, spirit, gtg, ganon
