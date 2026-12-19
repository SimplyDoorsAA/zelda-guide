#!/usr/bin/env python3
"""Applies fact-checker fixes to the research files. Originals are kept as *.orig.json.
Usage: python3 apply_fixes.py  -> writes research/*.json in place (after backing up), prints what it did and what it skipped."""
import json, os, re, shutil
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'research')

def backup(name):
    p = os.path.join(R, name); o = p.replace('.json', '.orig.json')
    if not os.path.exists(o): shutil.copy(p, o)
    return json.load(open(o))

def set_path(obj, path, value):
    """path like detail, hints[2], boss.steps[1], tips[0], gets"""
    parts = re.findall(r'[^.\[\]]+|\[\d+\]', path)
    cur = obj
    for i, p in enumerate(parts):
        last = i == len(parts) - 1
        if p.startswith('['):
            idx = int(p[1:-1])
            if last:
                if value == 'remove': del cur[idx]
                else: cur[idx] = value
                return True
            cur = cur[idx]
        else:
            if last:
                if value == 'remove': cur.pop(p, None)
                else: cur[p] = value
                return True
            cur = cur.setdefault(p, {})
    return False

def apply_steps(name, fixes_name):
    data = backup(name)
    fx_path = os.path.join(R, fixes_name)
    if not os.path.exists(fx_path): print('no', fixes_name); return
    fixes = json.load(open(fx_path))
    by = {s['id']: s for s in data}
    done, skipped = 0, []
    # apply removals of list items from the highest index down so indexes stay right
    def key(f):
        m = re.search(r'\[(\d+)\]$', f.get('field', '')); return -(int(m.group(1)) if m else -1)
    for f in sorted(fixes, key=key):
        st = by.get(f.get('id')); fix = f.get('fix')
        if st is None or fix is None or f.get('verdict') == 'unclear' and not fix:
            skipped.append(f); continue
        field = f.get('field', '')
        try:
            if field in ('step', 'whole step') and fix == 'remove':
                data.remove(st); done += 1; continue
            if field in ('gets',) and isinstance(fix, str) and fix != 'remove':
                fix = [x.strip() for x in fix.split(',') if x.strip()]
            if field.startswith('boss') and not st.get('boss'):
                skipped.append(f); continue
            set_path(st, field, fix); done += 1
            if f.get('newConfidence'): st['confidence'] = f['newConfidence']
            for u in f.get('sources', []):
                if u not in st.setdefault('sources', []): st['sources'].append(u)
        except Exception as e:
            f['_err'] = str(e); skipped.append(f)
    json.dump(data, open(os.path.join(R, name), 'w'), ensure_ascii=False, indent=1)
    print(f'{name}: applied {done}, skipped {len(skipped)}')
    for s in skipped: print('  SKIP', s.get('id'), s.get('field'), '|', s.get('problem', '')[:120], s.get('_err', ''))

if __name__ == '__main__':
    apply_steps('child.json', 'factcheck_child.json')
    apply_steps('adult.json', 'factcheck_adult.json')
