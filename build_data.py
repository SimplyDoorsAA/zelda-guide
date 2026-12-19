#!/usr/bin/env python3
"""Builds data.js from research JSON + map layout. Run: python3 build_data.py"""
import json, os, sys, datetime

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'research')

AREAS = {
 'castle': ('Hyrule Castle', 'Castle', 520, 60, "Zelda's home. Sneak past the guards as a kid."),
 'castletown': ('Castle Town Market', 'Market', 500, 175, 'Shops, games and lots of people.'),
 'templeoftime': ('Temple of Time', 'Temple of Time', 640, 150, 'Where the Master Sword waits.'),
 'field': ('Hyrule Field', 'Hyrule Field', 540, 360, 'The big field in the middle. Everything connects here.'),
 'lonlon': ('Lon Lon Ranch', 'Ranch', 400, 470, 'Horses and milk. Malon lives here.'),
 'kakariko': ('Kakariko Village', 'Kakariko', 740, 290, 'A village below the mountain.'),
 'graveyard': ('Kakariko Graveyard', 'Graveyard', 870, 320, 'Spooky! Dampé lives here and digs for treasure.'),
 'dmtrail': ('Death Mountain Trail', 'Mountain Trail', 800, 175, 'Rocky path up the volcano.'),
 'goroncity': ('Goron City', 'Goron City', 920, 90, 'The rock-eating Gorons live here.'),
 'dmcrater': ('Death Mountain Crater', 'Crater', 760, 50, 'Inside the volcano. Very hot!'),
 'zorasriver': ("Zora's River", "Zora's River", 780, 440, 'A river with frogs and waterfalls.'),
 'zorasdomain': ("Zora's Domain", "Zora's Domain", 920, 470, 'Home of the fish people, the Zoras.'),
 'zorasfountain': ("Zora's Fountain", 'Fountain', 900, 600, 'Lord Jabu-Jabu, the giant fish, lives here.'),
 'kokiri': ('Kokiri Forest', 'Kokiri Forest', 740, 600, 'Where Link starts. Home of the forest kids.'),
 'lostwoods': ('Lost Woods', 'Lost Woods', 590, 540, 'Easy to get lost! Listen for music.'),
 'meadow': ('Sacred Forest Meadow', 'Meadow', 590, 650, 'A quiet place deep in the woods.'),
 'lakehylia': ('Lake Hylia', 'Lake Hylia', 420, 640, 'A big lake with a lab and a fishing pond.'),
 'gerudovalley': ('Gerudo Valley', 'Gerudo Valley', 260, 380, 'A deep canyon with a broken bridge.'),
 'gerudofortress': ("Gerudo's Fortress", 'Fortress', 150, 290, 'The Gerudo warriors guard it.'),
 'wasteland': ('Haunted Wasteland', 'Wasteland', 110, 180, 'Sandy desert. Follow the flags!'),
 'colossus': ('Desert Colossus', 'Colossus', 120, 60, 'A giant stone statue in the sand.'),
}
LABELS = {'templeoftime': (0, -46), 'castle': (60, 8), 'dmcrater': (-70, 8), 'goroncity': (0, 58), 'colossus': (70, 8), 'lonlon': (-62, 8), 'zorasdomain': (0, 58), 'zorasfountain': (0, 58), 'meadow': (-80, 8), 'lostwoods': (0, -46), 'wasteland': (70, 8), 'dmtrail': (0, 58)}
SHORT = {'dekutree': 'Deku Tree', 'dodongo': 'Dodongo', 'jabu': 'Jabu-Jabu', 'forest': 'Forest', 'fire': 'Fire', 'ice': 'Ice', 'water': 'Water', 'well': 'Well', 'shadow': 'Shadow', 'spirit': 'Spirit', 'gtg': 'Training', 'ganon': 'Ganon'}
DUNGEONS = {
 'dekutree': 'Great Deku Tree', 'dodongo': "Dodongo's Cavern", 'jabu': "Jabu-Jabu's Belly",
 'forest': 'Forest Temple', 'fire': 'Fire Temple', 'ice': 'Ice Cavern', 'water': 'Water Temple',
 'well': 'Bottom of the Well', 'shadow': 'Shadow Temple', 'spirit': 'Spirit Temple',
 'gtg': 'Gerudo Training Ground', 'ganon': "Ganon's Castle",
}
OFFSET = {'dekutree': [-70, -85], 'dodongo': [-80, -20], 'jabu': [-80, -60], 'forest': [62, -55], 'fire': [62, -10], 'ice': [62, -10], 'water': [-62, -45], 'well': [-62, -30], 'shadow': [75, -20], 'spirit': [70, 45], 'gtg': [75, -40], 'ganon': [-62, 10]}
PATHS = [
 ['field','castletown'],['castletown','castle'],['castletown','templeoftime'],['field','lonlon'],
 ['field','kakariko'],['kakariko','graveyard'],['kakariko','dmtrail'],['dmtrail','goroncity'],['dmtrail','dmcrater'],['goroncity','dmcrater'],
 ['field','zorasriver'],['zorasriver','zorasdomain'],['zorasdomain','zorasfountain'],
 ['field','kokiri'],['kokiri','lostwoods'],['lostwoods','meadow'],['lostwoods','goroncity',1],['lostwoods','zorasriver',1],
 ['field','lakehylia'],['lakehylia','zorasdomain',1],['field','gerudovalley'],['gerudovalley','gerudofortress'],['gerudofortress','wasteland'],['wasteland','colossus'],
]

def load(name):
    p = os.path.join(R, name)
    if not os.path.exists(p):
        print('missing', p, file=sys.stderr); return None
    with open(p) as f: return json.load(f)

def main():
    child = load('child.json') or []
    adult = load('adult.json') or []
    col = load('collectibles.json') or {}
    extra = load('extra.json') or {}
    steps = child + adult
    ids = set()
    for s in steps:
        for k in ('tips', 'hints', 'gets', 'sources'):
            v = s.get(k)
            if v is None: continue
            if isinstance(v, str): print('FIXED', s['id'], k, 'was text', file=sys.stderr); s[k] = [v]
            s[k] = [x for x in s[k] if isinstance(x, str) and x.strip()]
        if s.get('boss') and isinstance(s['boss'].get('steps'), str): s['boss']['steps'] = [s['boss']['steps']]
        if s.get('hints') is not None and 0 < len(s['hints']) < 3: print('NOTE', s['id'], 'has', len(s['hints']), 'hints', file=sys.stderr)
        assert s['id'] not in ids, 'duplicate id ' + s['id']; ids.add(s['id'])
        for k in ('kidTitle', 'kidSay', 'chapter', 'area', 'age'):
            assert s.get(k), f"{s['id']} missing {k}"
        if s['area'] not in AREAS and s['area'] not in DUNGEONS:
            print('WARN unknown area', s['id'], s['area'], file=sys.stderr)
    areas = {k: {'name': v[0], 'short': v[1], 'x': v[2], 'y': v[3], 'blurb': v[4]} for k, v in AREAS.items()}
    for k, (lx, ly) in LABELS.items(): areas[k]['lx'] = lx; areas[k]['ly'] = ly
    for k, v in DUNGEONS.items(): areas[k] = {'name': v, 'short': SHORT[k], 'dungeon': True}
    hp = col.get('heartPieces', [])
    sk = col.get('skulltulasByArea', [])
    guide = {
        'contentVersion': extra.get('contentVersion', 1),
        'researched': datetime.date.today().isoformat(),
        'areas': areas, 'paths': PATHS, 'dungeonOffset': OFFSET,
        'steps': steps,
        'collect': {
            'heartPieces': hp, 'heartPiecesTotal': col.get('heartPiecesTotal', 36),
            'heartNote': col.get('heartNote', ''),
            'heartContainers': col.get('heartContainers', []),
            'skulltulasByArea': sk, 'skulltulaTotal': col.get('skulltulaTotal', 100),
            'skullNote': col.get('skullNote', ''),
            'skulltulaRewards': col.get('skulltulaRewards', []),
            'songs': col.get('songs', []), 'bottles': col.get('bottles', []),
            'greatFairies': col.get('greatFairies', []), 'fairyNote': col.get('fairyNote', ''), 'songButtonsNote': col.get('songButtonsNote', ''), 'keyItems': col.get('keyItems', []),
        },
        'changes': col.get('changes', []),
        'maps': [dict(m, what=m.get('what','').replace(' Loaded OK.','').replace('Loaded OK.','').strip()) for m in col.get('maps', [])],
        'tips': extra.get('tips', []),
        'items': extra.get('items', {}), 'treasures': extra.get('treasures', {}),
    }
    js = '/* Guide content. Written in our own words. Unofficial; not affiliated with Nintendo. */\nwindow.GUIDE = ' + json.dumps(guide, ensure_ascii=False, indent=1) + ';\n'
    with open(os.path.join(os.path.dirname(__file__), 'data.js'), 'w') as f: f.write(js)
    import hashlib, re as _re
    here = os.path.dirname(os.path.abspath(__file__))
    h = hashlib.sha1((open(os.path.join(here, 'index.html')).read() + js).encode()).hexdigest()[:8]
    swp = os.path.join(here, 'sw.js'); sw = open(swp).read()
    sw = _re.sub(r"const VERSION = '[^']*';", f"const VERSION = 'ootq-taner-{h}';", sw); open(swp, 'w').write(sw)
    print('sw version', h)
    print(f"data.js: {len(steps)} steps, {len(hp)} heart pieces, {sum(x.get('count',0) for x in sk)} skulltulas, {len(col.get('songs',[]))} songs")

if __name__ == '__main__':
    main()
