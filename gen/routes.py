#!/usr/bin/env python3
"""Travel lines for every zone or continent change the honest playtest finds without one.

Reads the honest playtest's findings (JSON), asks Polestar's own travel planner
(`polestar travel route`) for the way between the two points (flights, boats,
zeppelins, zone crossings) and writes it into the guide as a "Travel" step in
front of the step the player has to reach. Run it, then the playtest again: a
route through a zone that needs another crossing turns up as a new finding.

    node ~/src/polestar/tools/polestar.js playtest --honest --format json > /tmp/honest.json
    python3 gen/routes.py /tmp/honest.json
"""
import json, os, re, subprocess, sys
from collections import defaultdict

PS = os.path.expanduser('~/src/polestar')
PACK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FR = json.load(open(f'{PS}/data/forever/map-frames.json'))
ZONES = json.load(open(f'{PS}/data/forever/zones.json'))
NODES = json.load(open(f'{PS}/data/forever/travel.json'))['taxi']['nodes']
NODES = list(NODES.values()) if isinstance(NODES, dict) else NODES

def zname(m):
    z = ZONES.get(str(m)) if isinstance(ZONES, dict) else None
    if isinstance(z, dict): return z.get('name') or str(m)
    if isinstance(z, str): return z
    return str(m)

UNKNOWN_FILE = os.path.join(PACK, 'gen', 'routes-unknown.json')
UNKNOWN = json.load(open(UNKNOWN_FILE)) if os.path.exists(UNKNOWN_FILE) else {'Alliance': [], 'Horde': []}

def learn_unknown(findings):
    """Flight paths the honest player never learnt on the way here: plan without them."""
    for f in findings:
        m = re.match(r'fly (?:to|from) (.+?)(?::| with) .*never learnt', f['reason']) if 'never learnt' in f['reason'] else None
        if not m: continue
        fac = faction_of(f)
        name = m.group(1)
        for n in NODES:
            if name in (n.get('short'), n.get('name')) and n['id'] not in UNKNOWN[fac]:
                UNKNOWN[fac].append(n['id'])
    json.dump(UNKNOWN, open(UNKNOWN_FILE, 'w'), indent=1)

def faction_of(f):
    return 'Horde' if f['race'] in ('Orc', 'Troll', 'Tauren', 'Undead', 'Scourge') or (f['race'] == 'Skyborne' and 'horde' in f['guide']) else 'Alliance'

def known(faction):
    want = 1 if faction == 'Alliance' else 2
    return ','.join(str(n['id']) for n in NODES if n.get('faction') in (want, 0, 3, None) and n['id'] not in UNKNOWN[faction])

def to_world(p):
    fr = FR['era' if p.get('f') == 'e' else 'forever'].get(str(p['map'])) or FR['forever'].get(str(p['map']))
    wy = fr['left'] - p['x'] / 100 * (fr['left'] - fr['right'])
    wx = fr['top'] - p['y'] / 100 * (fr['top'] - fr['bottom'])
    return wx, wy

def to_pct(m, wx, wy):
    """World point to map percent, Era frame where the map has one (then ' era')."""
    fr = FR['era'].get(str(m)); suf = ' era'
    if not fr: fr = FR['forever'][str(m)]; suf = ''
    x = (fr['left'] - wy) / (fr['left'] - fr['right']) * 100
    y = (fr['top'] - wx) / (fr['top'] - fr['bottom']) * 100
    return round(x, 1), round(y, 1), suf

def era_arg(p):
    wx, wy = to_world(p)
    fr = FR['era'].get(str(p['map']))
    m = p['map']
    if not fr:
        # a Forever-only zone (Mount Hyjal, Shen'dralas...): plan to the Era zone around the same world point
        c = FR['forever'][str(m)]['c']
        best = None
        for k, f in FR['era'].items():
            if f['c'] != c or k in ('1414', '1415'): continue
            if f['right'] <= wy <= f['left'] and f['bottom'] <= wx <= f['top']:
                area = (f['left'] - f['right']) * (f['top'] - f['bottom'])
                if not best or area < best[0]: best = (area, k)
        if not best: return None
        m = int(best[1])
    x, y, _ = to_pct(m, wx, wy)
    return f"{m},{x},{y}"

ZEPHRAS = 2521
# Valanaar's skycutter docks (Blizzard Watch, beta coordinates): Alliance to Dalaran, Horde to Skywatcher Plateau
DOCK = {'Alliance': (65.7, 83.2, 'Dalaran'), 'Horde': (58.1, 80.3, 'Skywatcher Plateau')}

def zephras(a, b, faction):
    """[(map, line)], said for a trip off or onto Zephras Isle (no skyship in the travel data)."""
    x, y, port = DOCK[faction]
    if a['map'] == ZEPHRAS and b['map'] != ZEPHRAS:
        return [(ZEPHRAS, f'goto {x},{y} "Boat to {port} (the skycutter)"')], [f'the skycutter from Valanaar to {port}']
    if b['map'] == ZEPHRAS and a['map'] != ZEPHRAS:
        if faction == 'Alliance':
            e = [e for e in json.load(open(f'{PS}/data/codex/entrances.json'))['entrances'] if e['key'] == 'city-of-dalaran'][0]
            legs = route({**a}, {'map': e['map'], 'x': e['x'], 'y': e['y']}, faction)
            out, said = legs_to_lines(legs, e['map'])
            return out + [(e['map'], f"goto {e['x']},{e['y']} \"Boat to Zephras Isle\ (the skycutter)"")], said + ["the skycutter at Dalaran's outer balcony to Valanaar"]
        tb = [n for n in NODES if n.get('short') == 'Thunder Bluff'][0]
        legs = route({**a}, {'map': tb['map'], 'x': tb['x'], 'y': tb['y'], 'f': 'e'}, faction)
        out, said = legs_to_lines(legs, tb['map'])
        return out, said + ['ride west through Mulgore to Skywatcher Plateau on the Desolace border and take the skycutter to Valanaar']
    return None

def route(a, b, faction):
    if not era_arg(a) or not era_arg(b): return []
    legs = route1(era_arg(a), era_arg(b), faction)
    if legs: return legs
    # no way from or to the point itself (inside a mountain, a ledge): via the nearest flight masters
    def near(p):
        wx, wy = to_world(p); best = None
        for n in NODES:
            if n.get('c') != FR['forever'].get(str(p['map']), {}).get('c'): continue
            if n.get('faction') not in ((1 if faction == 'Alliance' else 2), 0, 3, None): continue
            d = (n['wx'] - wx) ** 2 + (n['wy'] - wy) ** 2
            if not best or d < best[0]: best = (d, n)
        return best and f"{best[1]['map']},{best[1]['x']},{best[1]['y']}"
    for fa, fb in ((era_arg(a), near(b)), (near(a), era_arg(b)), (near(a), near(b))):
        if fa and fb:
            legs = route1(fa, fb, faction)
            if legs: return legs
    return []

def route1(fa, fb, faction):
    out = subprocess.run(['node', f'{PS}/tools/polestar.js', 'travel', 'route', '--from', fa, '--to', fb,
                          '--faction', faction, '--known', known(faction), '--json'],
                         capture_output=True, text=True, cwd=PS)
    if out.returncode or not out.stdout.strip():
        print('route failed', fa, fb, faction, out.stderr[-300:], file=sys.stderr); return []
    return json.loads(out.stdout)

def pt(p):
    if 'x' in p and p.get('f') == 'e': return p['map'], round(p['x'], 1), round(p['y'], 1), ' era'
    if 'x' in p and 'wx' not in p: return p['map'], round(p['x'], 1), round(p['y'], 1), ''
    x, y, suf = to_pct(p['map'], p['wx'], p['wy'])
    return p['map'], x, y, suf

def legs_to_lines(legs, dest_map):
    """[(map, line)] in order, the last walk to the target itself left out."""
    L, said = [], []
    for i, l in enumerate(legs):
        k, lab = l['kind'], l.get('label', '')
        if k == 'walk' and l['to'].get('short') and i + 1 < len(legs) and legs[i + 1]['kind'] == 'fly':
            m, x, y, suf = pt(l['to'])
            L.append((m, f'goto {x},{y}{suf} "{l["to"]["short"]} flight master"'))
            continue
        if k == 'walk':
            if l.get('step') == 'crossing' and l.get('passes'):
                m, x, y, suf = pt(l['to'])
                lab = lab if lab.startswith('Walk to') else f'Walk to {zname(m)}'
                if L and L[-1][1].endswith(f'"{lab}"'): L.pop()
                L.append((l['from']['map'], f'goto {x},{y}{suf} "{lab}"' if l['from']['map'] == m else None))
                if L[-1][1] is None:
                    mf, xf, yf, sf = pt(l['from'])
                    L[-1] = (mf, f'goto {xf},{yf}{sf} "{lab}"')
                said.append(lab[0].lower() + lab[1:])
            continue
        if k == 'fly':
            dest = l['to'].get('short') or l['to'].get('name', '').split(',')[0]
            src = l['from'].get('short')
            if src and not (L and L[-1][1].endswith('flight master"')):
                m, x, y, suf = pt(l['from'])
                L.append((m, f'goto {x},{y}{suf} "{src} flight master"'))
            L.append((l['from']['map'], f'fly "{dest}"'))
            said.append(f'fly to {dest}')
        elif k in ('boat', 'zeppelin', 'tram'):
            m, x, y, suf = pt(l['from'])
            dest = l['to'].get('name') or zname(l['to']['map'])
            word = {'boat': 'Boat', 'zeppelin': 'Zeppelin', 'tram': 'Tram'}[k]
            L.append((m, f'goto {x},{y}{suf} "{word} to {dest}"'))
            said.append(f'{word.lower()} to {dest}')
        else:
            m, x, y, suf = pt(l['from'])
            L.append((m, f'goto {x},{y}{suf} "{lab}"'))
            said.append(lab[0].lower() + lab[1:])
    def inside(l):
        m = re.match(r'goto (-?[\d.]+),(-?[\d.]+)', l or '')
        return not m or all(0 <= float(v) <= 100 for v in m.groups())
    return [x for x in L if x[1] and inside(x[1])], said

def compass(a, b):
    ax, ay = to_world(a); bx, by = to_world(b)
    import math
    ang = math.degrees(math.atan2(by - ay, bx - ax))  # world: +x north, +y west
    dirs = ['north', 'north-west', 'west', 'south-west', 'south', 'south-east', 'east', 'north-east']
    return dirs[int(((ang % 360) + 22.5) // 45) % 8]

def step_block(lines, i):
    """Start and end line index of the step that holds line i (0-based)."""
    s = i
    while s > 0 and not lines[s].startswith('step'): s -= 1
    e = i + 1
    while e < len(lines) and not lines[e].startswith('step'): e += 1
    return s, e

def main(path):
    # A level 60 character has its flight paths; the honest player only knows the ones its chain teaches.
    # Learn only from --strict runs: python3 gen/routes.py findings.json --strict
    if '--strict' in sys.argv: learn_unknown(json.load(open(path))['findings'])
    F = [f for f in json.load(open(path))['findings'] if f['rule'] == 'R1' and f['severity'] == 'fail' and f.get('from') and f.get('to')]
    by_file = defaultdict(dict)
    for f in F:
        fac = faction_of(f)
        by_file[f['file']].setdefault((f['line'], fac), f)
    done = 0
    for file, fs in by_file.items():
        p = os.path.join(PACK, file)
        lines = open(p).read().split('\n')
        head = '\n'.join(lines[:40])
        both = not re.search(r'^faction ', head, re.M)
        inserts = defaultdict(list)          # step start index -> blocks
        for (line, fac), f in sorted(fs.items()):
            s, e = step_block(lines, line - 1)
            z = zephras(f['from'], f['to'], fac)
            if z: out, said = z
            else:
                legs = route(f['from'], f['to'], fac)
                out, said = legs_to_lines(legs, f['to']['map'])
            dest = zname(f['to']['map'])
            if 'zone change' in f['reason'] and (not out or not any(l.startswith('goto') and m == f['to']['map'] for m, l in out)):
                # a walk over the border the planner does not name: point the way into the zone
                t = f['to']; suf = ' era' if t.get('f') == 'e' else ''
                d = compass(f['from'], t)
                out.append((t['map'], f'goto {round(t["x"], 1)},{round(t["y"], 1)}{suf} "Walk {d} into {dest}"'))
                said.append(f'walk {d} into {dest}')
            copy = [l for l in lines[s + 1:e] if re.match(r'\s+(when|only) ', l)]
            if both and not any(re.match(r'\s+only .*(Alliance|Horde)', l) for l in copy):
                copy.insert(0, f'  only {fac}')
            tip = '  tip The way to ' + dest + ': ' + ', then '.join(said) + '.'
            blocks, cur = [], None
            for m, l in out:
                if cur is None or cur[0] != m:
                    cur = (m, []); blocks.append(cur)
                cur[1].append(l)
            text = []
            for n, (m, ls) in enumerate(blocks):
                text += [f'step Travel to {dest}' + (f' ({n + 1}/{len(blocks)})' if len(blocks) > 1 else ''), f'  zone map {m}'] + copy
                if n == 0: text.append(tip)
                text += ['  ' + l for l in ls] + ['']
            prev = lines[max(0, s - len(text)):s]
            if prev == text: continue          # already there from an earlier run
            inserts[s].append(text)
            done += 1
        for s in sorted(inserts, reverse=True):
            # the travel steps set their own zone (sticky): name the target step's again
            e = step_block(lines, s)[1]
            if not any(re.match(r'\s+zone ', l) for l in lines[s + 1:e]):
                z = next((re.sub(r'^\s*', '', l) for l in reversed(lines[:s]) if re.match(r'(\s+)?zone ', l)), None)
                if z: lines.insert(s + 1, '  ' + z)
            seen = []
            for t in inserts[s]:
                if t not in seen: seen.append(t)
            lines[s:s] = [l for t in seen for l in t]
        # the step after a travel step names its zone again (zone is sticky)
        open(p, 'w').write('\n'.join(lines))
    print(done, 'travel steps in', len(by_file), 'files')

main(sys.argv[1])
