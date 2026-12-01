# Dungeon keys and raid attunements, generated from Forever's quest data (data/forever) and Polestar's
# Codex (data/codex/attunements.json, entrances.json). Every chain listed here is in the Forever client
# (QuestV2 of build 1.60.1.70862); every key item is in its ItemSparse. Targets the data places nowhere in
# the open world are placed at the instance entrance and marked for a group.
import json
P = '/root/src/polestar/'
R = P + 'data/forever/'
Q = json.load(open(R + 'quests.json')); N = json.load(open(R + 'npcs.json'))
O = json.load(open(R + 'objects.json')); I = json.load(open(R + 'items.json'))
ENT = {e['key']: e for e in json.load(open(P + 'data/codex/entrances.json'))['entrances']}
# Blackmaw Hold is not in the Codex yet: the furbolg tunnel above the Ruins of Eldarath (Warcraft Tavern, Mobalytics).
ENT.setdefault('blackmaw-hold', {'key': 'blackmaw-hold', 'map': 1447, 'x': 38.7, 'y': 33.4, 'fr': 'live'})
OUT = '/root/work/craphunt-forever/guides/keys/'

def spawn(d):
    sp = (d or {}).get('spawns') or {}
    for m, v in sp.items():
        if v.get('pts'):
            return int(m), v['pts'][0], ('era' if v.get('f') == 'e' else 'live')
    return None

def item_place(i):
    dr = (I.get(str(i)) or {}).get('drops') or {}
    best = None
    for k in dr.get('npc') or {}:
        s = spawn(N.get(k));
        if s: return s, (N.get(k) or {}).get('rank') in (1, 2, 3)
    for k in dr.get('object') or {}:
        s = spawn(O.get(k))
        if s: return s, False
    return None, True

class G:
    def __init__(self, gid, header, inst):
        self.gid, self.header, self.inst, self.steps = gid, header, inst, []
    def ent(self):
        e = ENT[self.inst]; return e['map'], e['x'], e['y']
    def step(self, title, lines, zone=None, tip=None, when=()):
        s = [f'step {title}'] + [f'  when {w}' for w in when]
        if zone: s.append(f'  zone map {zone}')
        if tip: s.append(f'  tip {tip}')
        self.steps.append('\n'.join(s + ['  ' + l for l in lines]))
    def end(self, q, kind):
        side = Q[str(q)]['start' if kind == 'accept' else 'end']
        if kind == 'accept' and side.get('item') and not side.get('npc') and not side.get('object'):
            return None, None, 'item'
        if side.get('npc'):
            d = N.get(str(side['npc'][0])); return spawn(d), d.get('name'), 'npc'
        if side.get('object'):
            d = O.get(str(side['object'][0])); return spawn(d), d.get('name'), 'object'
        return None, None, None
    def talkop(self, kind, q, tip=None, when=(), inst=None):
        s, name, k = self.end(q, kind)
        title = name or Q[str(q)]['title']
        if k == 'item':
            it = Q[str(q)]['start']['item'][0]
            self.step(I[str(it)]['name'], [f'accept {q}'], tip=tip, when=when); return
        if s:
            self.step(title, [f'{kind} {q}'], zone=s[0], tip=tip, when=when)
        else:
            e = ENT[inst or self.inst]; m, x, y = e['map'], e['x'], e['y']
            self.step(title, [f"{kind} {q} @{x},{y} {e.get('fr', 'era')}"], zone=m, tip=tip or 'Inside the dungeon.', when=when)
    def do(self, q, tip=None, when=(), inst=None, title=None):
        v = Q[str(q)]; byzone = {}; inside = []
        ev = False
        for n, o in enumerate(v['objectives'], 1):
            t, i, c = o['type'], o.get('id'), o.get('count') or 1
            if t == 'event': ev = True; continue
            verb = {'kill': 'kill', 'item': 'collect', 'object': 'interact', 'talk': 'talk'}[t]
            line = f'{verb} {i}' + (f' x{c}' if c > 1 and verb in ('kill', 'collect') else '') + f' quest {q}.{n}'
            if t in ('kill', 'talk'):
                d = N.get(str(i)); s = spawn(d); el = (d or {}).get('rank') in (1, 2, 3)
            elif t == 'object':
                s = spawn(O.get(str(i))); el = False
            else:
                s, el = item_place(i)
            if s:
                byzone.setdefault(s[0], []).append(line + (' group 3' if el else ''))
            else:
                inside.append(line)
        for m, L in byzone.items():
            self.step(title or v['title'], L, zone=m, tip=tip, when=when)
        if inside:
            e = ENT[inst or self.inst]
            self.step(title or v['title'], [l + f" @{e['x']},{e['y']} {e.get('fr', 'era')} group 5" for l in inside], zone=e['map'], tip=tip or 'Inside the dungeon.', when=when)
        if ev:
            s, _, _ = self.end(q, 'accept')
            self.step(title or v['title'], [f'complete {q}'] if not s else [f'complete {q}'], zone=s[0] if s else None, tip=tip or v.get('objectiveText'), when=when)
    def chain(self, qs, tips=None, inst=None, when=()):
        tips = tips or {}
        for q in qs:
            self.talkop('accept', q, tip=tips.get(('a', q)), when=when, inst=inst)
            self.do(q, tip=tips.get(('d', q)), when=when, inst=inst)
            self.talkop('turnin', q, tip=tips.get(('t', q)), when=when, inst=inst)
    def write(self):
        open(OUT + self.gid + '.guide', 'w').write(self.header.strip() + '\n\n' + '\n\n'.join(self.steps) + '\n')

def H(gid, title, faction, levels, zone, kw, why, pitch, pro, con, collects=None, note='', folder='Craphunt · Keys and attunements', reward=None):
    h = f"""# {note or title}. Generated by gen/keys.py from Forever's quest data and Polestar's Codex.
guide craphunt-forever/{gid}
title {title}
category Dungeons
folder {folder}
"""
    if faction: h += f'faction {faction}\n'
    h += f"""levels {levels}
zone map {zone}
coords live
keywords key, attunement, {kw}
"""
    if collects: h += f'collects {collects}\nreward item {collects}\n'
    if reward: h += f'reward item {reward}\n'
    h += f"why {why}\npitch {pitch}\npro {pro}\ncon {con}\n"
    return h

import os; os.makedirs(OUT, exist_ok=True)

# Scholomance: Skeleton Key
g = G('key-scholomance-alliance', H('key-scholomance-alliance', 'Key: Scholomance (Alliance)', 'Alliance', '55-60', 1453,
  'scholomance, skeleton key, chillwind camp, arbington, araj', 'The Skeleton Key opens the gate of Scholomance for the whole group.',
  'The Alliance chain from the Call to Arms to the Skeleton Key.', 'One key opens the gate for the group', 'Ends with Araj the Summoner, an elite in Andorhal', '13704'), 'scholomance')
g.step('A Call to Arms', ['accept 5066'], zone=1453, tip='Take the Call to Arms from the herald in your capital: Stormwind, Ironforge or Darnassus give the same quest; one is enough.')
g.talkop('turnin', 5066)
g.chain([5092, 5097, 5533, 5537], tips={('d', 5097): 'Mark the four towers of Andorhal.'})
g.chain([5538, 5801, 5803], tips={('d', 5801): 'Hold the Unfinished Skeleton Key over the lava lake of Fire Plume Ridge in Un\'Goro Crater.', ('d', 5803): 'Araj the Summoner (elite) in Andorhal drops his phylactery: open it for the scarab.'})
g.chain([5505])
g.write()
g = G('key-scholomance-horde', H('key-scholomance-horde', 'Key: Scholomance (Horde)', 'Horde', '55-60', 1454,
  'scholomance, skeleton key, the bulwark, dithers, araj', 'The Skeleton Key opens the gate of Scholomance for the whole group.',
  'The Horde chain from the Call to Arms to the Skeleton Key.', 'One key opens the gate for the group', 'Ends with Araj the Summoner, an elite in Andorhal', '13704'), 'scholomance')
g.step('A Call to Arms', ['accept 5093'], zone=1454, tip='Take the Call to Arms in your capital: Orgrimmar, Undercity or Thunder Bluff give the same quest; one is enough.')
g.talkop('turnin', 5093)
g.chain([5096, 5098, 838, 964], tips={('d', 5098): 'Mark the four towers of Andorhal.'})
g.chain([5514, 5802, 5804], tips={('d', 5802): 'Hold the Unfinished Skeleton Key over the lava lake of Fire Plume Ridge in Un\'Goro Crater.', ('d', 5804): 'Araj the Summoner (elite) in Andorhal drops his phylactery: open it for the scarab.'})
g.chain([5511])
g.write()

# Blackrock Depths: Shadowforge Key
g = G('key-shadowforge', H('key-shadowforge', 'Key: Shadowforge Key (Blackrock Depths)', None, '48-60', 1428,
  'blackrock depths, shadowforge key, franclorn, ironfel, dark iron legacy', 'The Shadowforge Key opens the Shadowforge gates in Blackrock Depths for the group.',
  'Dark Iron Legacy: Franclorn\'s ghost, Ironfel and the key.', 'One key opens the gates for the group', 'Needs a Blackrock Depths run', '11000'), 'blackrock-depths')
g.chain([3801], tips={('a', 3801): 'Franclorn Forgewright is a ghost in Blackrock Mountain.'})
g.chain([3802], tips={('d', 3802): 'Fineous Darkvire in Blackrock Depths carries Ironfel; place it at the Monument of Franclorn Forgewright inside.'})
g.write()

# City of Dalaran: Dalaran Sewer Key (Horde)
g = G('key-dalaran-horde', H('key-dalaran-horde', 'Key: City of Dalaran (Horde)', 'Horde', '30-60', 1424,
  'dalaran, sewer key, city of dalaran, modera, wordeen, tarren mill', 'The key opens the Horde\'s gate into the City of Dalaran dungeon for the group.',
  'From Tarren Mill to the Dalaran Sewer Key.', 'Also starts the Kirin Tor dungeon quests', 'The last step needs a City of Dalaran run', '277507',
  note='City of Dalaran key, Horde (the Alliance walks in through the sewer pipe in Cantrips & Crows)'), 'city-of-dalaran')
g.chain([544, 93680, 545, 92434])
g.chain([96984], tips={('d', 96984): 'The Shade of the Archmage, the last boss of the City of Dalaran, drops the Arcane Mote.'})
g.write()

# Molten Core: Attunement + Aqual Quintessence
g = G('key-molten-core', H('key-molten-core', 'Attunement: Molten Core', None, '60-60', 1427,
  'molten core, attunement to the core, core fragment, hydraxis, aqual quintessence', 'The attunement lets Lothos Riftwaker port you into the Molten Core; the Aqual Quintessence douses its runes.',
  'Attunement to the Core and Duke Hydraxis\' chain.', 'Prepared before the raid opens', 'Molten Core is in the Forever client but not open yet',
  note='Molten Core is in the Forever client (Map, quests) but has not been opened in Forever yet'), 'molten-core')
g.chain([7848], tips={('a', 7848): 'Molten Core is in the Forever client but not open yet. Lothos Riftwaker stands in Blackrock Mountain.', ('d', 7848): 'The Core Fragment lies in Blackrock Depths, by the Molten Core\'s entry portal.'}, inst='blackrock-depths')
g.chain([6804, 6805], tips={('d', 6804): 'The water elementals at the lakes of the Eastern Plaguelands carry the Discordant Bracers.'})
g.chain([6821], tips={('d', 6821): 'Pyroguard Emberseer, Upper Blackrock Spire.'}, inst='blackrock-spire')
g.chain([6822, 6823, 6824])
g.write()

# Blackwing Lair: Blackhand's Command
g = G('key-blackwing-lair', H('key-blackwing-lair', "Attunement: Blackwing Lair", None, '55-60', 1427,
  "blackwing lair, blackhand's command, drakkisath's brand, orb of command", "Blackhand's Command lets you touch the Orb of Command in Upper Blackrock Spire to reach Blackwing Lair.",
  "Blackhand's Command from Upper Blackrock Spire.", 'Prepared before the raid opens', 'Blackwing Lair is in the Forever client but not open yet',
  note="Blackwing Lair is in the Forever client but has not been opened in Forever yet"), 'blackrock-spire')
g.step("Blackhand's Command", ['collect 18987 group 5', 'accept 7761'], zone=1427,
  tip="Blackwing Lair is in the Forever client but not open yet. The Scarshield Quartermaster (elite) drops Blackhand's Command; it starts the quest.")
g.talkop('turnin', 7761, tip="Touch Drakkisath's Brand behind General Drakkisath, deep in Upper Blackrock Spire.")
g.write()

# Naxxramas
g = G('key-naxxramas', H('key-naxxramas', 'Attunement: Naxxramas', None, '60-60', 1423,
  'naxxramas, dread citadel, argent dawn, angela dosantos, light\'s hope', "Everyone entering Naxxramas needs the attunement; its price falls with your Argent Dawn standing.",
  'The Dread Citadel attunement at Light\'s Hope Chapel.', 'Free at Exalted with the Argent Dawn', 'Naxxramas is in the Forever client but not open yet',
  note='Naxxramas is in the Forever client but has not been opened in Forever yet'), 'naxxramas')
g.step('Archmage Angela Dosantos', ['accept 9121 either', 'accept 9122 either', 'accept 9123 either'], zone=1423,
  tip="Naxxramas is in the Forever client but not open yet. Light's Hope Chapel: Angela offers one version of the attunement, by your Argent Dawn standing (Honored, Revered or Exalted; at Exalted it is free). Take the one she offers.")
for q in (9121, 9122, 9123):
    g.do(q, when=(f'onquest {q}',))
    g.talkop('turnin', q, when=(f'onquest {q}',))
g.write()

# Upper Blackrock Spire: Seal of Ascension is written by hand (guides/keys/key-ubrs.guide).

# Quest rewards worth a chain: reward choices from Forever's quest_reward data (forever-db).
def only_class(path, cls):
    t = open(path).read().replace('\nstep ', f'\nstep ').split('\n')
    out = []
    for l in t:
        out.append(l)
        if l.startswith('step '): out.append(f'  only {cls}')
    open(path, 'w').write('\n'.join(out))

g = G('q-voodoo-feathers', H('q-voodoo-feathers', 'Warrior: Voodoo Feathers (Razorsteel Shoulders)', 'Horde', '50-60', 1435,
  'voodoo feathers, razorsteel shoulders, diamond flask, fallen hero of the horde, warrior, sunken temple, atal\'hakkar',
  "The Warrior chain of the Fallen Hero of the Horde: its last quest offers Razorsteel Shoulders, the Diamond Flask or a third reward.",
  "Warrior chain from your trainer to the Sunken Temple feathers.", 'Razorsteel Shoulders or the Diamond Flask', 'The feathers drop from six troll minibosses in the Sunken Temple',
  folder='Craphunt · Dungeon quest rewards', reward=20517, note="Voodoo Feathers (Warrior): A Troubled Spirit, Warrior Kinship, War on the Shadowsworn, Voodoo Feathers"), 'sunken-temple')
g.chain([8417], tips={('a', 8417): 'Warrior trainers Sorek (Orgrimmar) or Torm Ragetotem (Thunder Bluff) start the chain.', ('t', 8417): 'The Fallen Hero of the Horde stands at the edge of the Swamp of Sorrows, near the Blasted Lands.'})
g.chain([8423, 8424], tips={('d', 8423): 'Helboars roam the north of the Blasted Lands.', ('d', 8424): 'The Shadowsworn camp in the Blasted Lands.'})
g.chain([8425], tips={('d', 8425): "Two feathers each from the six troll minibosses on the balcony ring of the Sunken Temple: Gasher and Zul'Lor (Amber), Hukku and Mijan (Blue), Zolo and Loro (Green).", ('t', 8425): 'Choose Razorsteel Shoulders, the Diamond Flask or the third reward.'})
g.write(); only_class(OUT + 'q-voodoo-feathers.guide', 'Warrior')

g = G('q-mark-of-fordring', H('q-mark-of-fordring', 'Tirion Fordring: Mark of Fordring', None, '52-60', 1422,
  'tirion fordring, mark of fordring, redemption, in dreams, taelan, myranda, scarlet subterfuge, plaguelands',
  "Tirion Fordring's chain through both Plaguelands: In Dreams offers the Mark of Fordring.",
  'The whole Tirion Fordring chain to In Dreams.', 'Mark of Fordring, a pre-raid trinket for melee', 'Needs a Stratholme run and ends with an escort past Scarlet elites',
  folder='Craphunt · Dungeon quest rewards', reward=15411, note='Mark of Fordring: Demon Dogs, Redemption, Of Forgotten Memories, Of Lost Honor, Of Love and Family, Find Myranda, Scarlet Subterfuge, In Dreams'), 'stratholme')
g.chain([5542, 5543, 5544, 5742], tips={('a', 5542): "Tirion Fordring lives in his hut by the lake on the border of the two Plaguelands.", ('d', 5542): 'Plaguehounds roam the west of the Eastern Plaguelands.'})
g.chain([5781], tips={('d', 5781): "Dig at the mound in Corin's Crossing: Mercutio Filthgorger and his guards come out and he drops Taelan's Hammer. Bring friends."})
g.chain([5845, 5846, 5848], tips={('d', 5845): 'The Symbol of Lost Honor lies in a lake in the Eastern Plaguelands.', ('d', 5848): "Artist Renfray's Unfinished Painting hangs inside Stratholme, on the Scarlet side."})
g.chain([5861, 5862, 5944], tips={('a', 5862): 'Myranda gives you a Scarlet disguise for Hearthglen.', ('d', 5944): 'Highlord Taelan Fordring at Hearthglen: follow and protect him on his way out. Scarlet elites attack on the way.', ('t', 5944): 'Choose the Mark of Fordring among the rewards.'})
g.write()

g = G('q-mirahs-song', H('q-mirahs-song', "Scholomance: Kirtonos the Herald (Mirah's Song)", None, '55-60', 1422,
  "mirah's song, kirtonos, eva sarkhoff, krastinov, bag of horrors, blood of innocents, scholomance",
  "Eva Sarkhoff's Scholomance chain: Kirtonos the Herald offers Mirah's Song.",
  "Eva Sarkhoff's three Scholomance quests to Mirah's Song.", "Mirah's Song, a fast one-handed sword", 'Needs the Skeleton Key and Scholomance runs',
  folder='Craphunt · Dungeon quest rewards', reward=15806, note="Mirah's Song: Doctor Theolen Krastinov, Krastinov's Bag of Horrors, Kirtonos the Herald"), 'scholomance')
g.chain([5382], tips={('a', 5382): 'Eva Sarkhoff lives at Caer Darrow, outside Scholomance. Everyone needs the Skeleton Key (see this pack\'s Scholomance key guide).', ('d', 5382): "Kill Doctor Theolen Krastinov in Scholomance and burn the remains of Eva and Lucien Sarkhoff in his room."})
g.chain([5515], tips={('d', 5515): "Jandice Barov in Scholomance drops Krastinov's Bag of Horrors."})
g.chain([5384], tips={('d', 5384): 'The Blood of Innocents from the bag summons Kirtonos the Herald at the brazier on the balcony of Scholomance.', ('t', 5384): "Choose Mirah's Song."})
g.write()

for fac, qs, tips, zone in [
  ('Horde', [98325, 4903, 4941, 4974], {('a', 98325): 'Warlord Goretooth in Kargath, Badlands. In Forever he first offers Blood and Thunder: accept it and talk to him to finish it. Only then does he offer Warlord\'s Command (talk to him again if it does not show).', ('a', 4903): 'Lower Blackrock Spire: Overlord Wyrmthalak, Highlord Omokk and War Master Voone.', ('a', 4941): 'Eitrigg stands in Grommash Hold, Orgrimmar.', ('d', 4974): 'Warchief Rend Blackhand in Upper Blackrock Spire.', ('t', 4974): "Choose Blackhand's Breadth."}, 1418),
  ('Alliance', [5089, 5102], {('a', 5089): "Overlord Wyrmthalak, the last boss of Lower Blackrock Spire, drops General Drakkisath's Command: it starts the quest for everyone in the group who loots it.", ('t', 5089): "Marshal Maxwell at Morgan's Vigil, Burning Steppes.", ('d', 5102): 'General Drakkisath, the last boss of Upper Blackrock Spire.', ('t', 5102): "Choose Blackhand's Breadth."}, 1428)]:
    gid = f'q-blackhands-breadth-{fac.lower()}'
    g = G(gid, H(gid, f"Blackhand's Breadth ({fac})", fac, '55-60', zone,
      "blackhand's breadth, trinket, for the horde, general drakkisath's demise, rend, drakkisath, blackrock spire",
      "A pre-raid trinket (+2% crit) from the Blackrock Spire chain of your faction.",
      "The Blackrock Spire chain to Blackhand's Breadth.", 'A pre-raid crit trinket', 'Needs Lower and Upper Blackrock Spire groups',
      folder='Craphunt · Dungeon quest rewards', reward=13965, note=f"Blackhand's Breadth ({fac})"), 'blackrock-spire')
    if fac == 'Alliance':
        g.step("General Drakkisath's Command", ['collect 12780 @34.8,85.3 era group 5'], zone=1427, tip=tips[('a', 5089)])
    g.chain(qs, tips=tips)
    g.write()

g = G('q-engraved-band', H('q-engraved-band', 'Blackmaw Reclamation (Engraved Band)', None, '47-60', 1447,
  'blackmaw reclamation, engraved band, ring, varrox bleakhoof, rageroar, korsa, legashi, blackmaw hold, timbermaw',
  "The Timbermaw chain of Azshara that ends with Varrox Bleakhoof in Blackmaw Hold: Blackmaw Reclamation offers four rings, the Engraved Band among them.",
  'From Ekkal to the Head of Varrox Bleakhoof.', 'A choice of four rings', 'The last quest needs a Blackmaw Hold group',
  folder='Craphunt · Dungeon quest rewards', reward=260219, note='Blackmaw Reclamation: The Legashi Threat, Report to Rageroar, Missing Blackmaw Scouts, Korsa, Blackmaw Counter-Offensive, Blackmaw Reclamation (order per Magic Game World\'s Forever guide)'), 'blackmaw-hold')
g.chain([86746, 86752, 86791, 86777, 86792, 86798, 87346, 86814], tips={
  ('a', 86746): 'Ekkal at the Ruins of Eldarath, Azshara. Players report the Timbermaw need you at Neutral first.',
  ('t', 86798): 'Gorn One Eye in Timbermaw Hold, on the Felwood side.',
  ('d', 87346): 'Chieftain Bloodmaw leads Felpaw Village in northern Felwood.',
  ('d', 86814): 'Plant the Timbermaw War Banner at Legashi Stronghold and kill Prince Halanox (elite).'})
g.chain([92065], tips={('d', 92065): 'Varrox Bleakhoof, the last boss of Blackmaw Hold: the dungeon portal lies deep in the furbolg tunnel above the Ruins of Eldarath (about 38.7,33.4).', ('t', 92065): 'Choose the Engraved Band or one of the other three rings.'})
g.write()
print('ok')
