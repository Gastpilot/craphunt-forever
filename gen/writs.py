import json,collections
R='/root/src/polestar/data/forever/'
Q=json.load(open(R+'quests.json'));N=json.load(open(R+'npcs.json'));I=json.load(open(R+'items.json'));Z=json.load(open(R+'zones.json'))
qd=json.load(open('/root/work/qdb/Quest.json'))
tier={75:'Journeyman',125:'Expert',200:'Artisan'}
rows=[]
O=json.load(open(R+'objects.json'))
def hasrc(i):
    dr=(I.get(str(i)) or {}).get('drops') or {}
    return any((N.get(k) or {}).get('spawns') for k in (dr.get('npc') or {})) or any((O.get(k) or {}).get('spawns') for k in (dr.get('object') or {}))
for x in Q.values():
    if not x['title'].startswith("Craftsman's Writ:"): continue
    r=qd.get(str(x['id'])); rep=int((r[25] if r and len(r)>25 and r[25] else [[0,0]])[0][1])
    if rep not in tier: continue
    if not x['start'].get('item') or not x['end'].get('npc'): continue
    npc=x['end']['npc'][0]; d=N.get(str(npc),{}); sp=d.get('spawns') or {}
    if not sp: continue
    m=next(iter(sp)); writ=x['start']['item'][0]; pt=sp[m]['pts'][0]; fr='era' if sp[m].get('f')=='e' else 'live'
    req=[(n,o) for n,o in enumerate(x['objectives'],1) if o['type']=='item' and o.get('id')!=writ]
    if not req: continue
    oi,req=req[0][0],[req[0][1]]
    rows.append(dict(q=x['id'],rep=rep,writ=writ,req=req[0]['id'],cnt=req[0].get('count') or 1,npc=npc,who=d['name'],map=int(m),zone=Z.get(m,{}).get('name',m),item=I.get(str(req[0]['id']),{}).get('name'),oi=oi,pt=pt,fr=fr,src=hasrc(req[0]['id'])))
# route order of zones (Kalimdor south->north, then EK north->south) roughly
order=[1442,1441,1413,1440,1443,1445,1444,1446,1449,1451,1448,1450,1447,1452, 1437,1417,1416,1424,1425,1423,1422,1427,1418,1428,1419,1430,1431,1435,1434,2548]
rows.sort(key=lambda r:(order.index(r['map']) if r['map'] in order else 99, r['who'], r['q']))
out=[]
out.append("""# Craftsman's Writ deliveries, generated from Forever's quest data (gen/writs.py): every writ quest with a
# known customer. A stop shows only while the bags hold both the named writ and the ordered item.
# Tiers by reputation: Journeyman 75, Expert 125, Artisan 200 (Azeroth Commerce Authority for the
# Alliance, Durotar Supply and Logistics for the Horde). Tips from ConquestCapped's writ guide.
guide craphunt-forever/rep-writs
title Craftsman's Writs: delivery route
category Reputation
folder Craphunt · Reputation farms
levels 10-60
zone map 1433
coords live
keywords writ, craftsman, sealed, journeyman, expert, artisan, azeroth commerce authority, durotar supply, merchant's favor, shipping label, waylaid crate
why Writs are the repeatable way to raise the trade companies' reputation; this route only stops where your writs go.
pitch Deliver every writ you carry, zone by zone, with the ordered goods.
pro Each different writ can be delivered once a day
con Expert and Artisan goods usually cost more than the coin pouch pays

step How writs work
  tip Sealed writs drop from any mob (more often from chests, and since 9 November in dungeons). Open the sealed writ into a named order, then craft or buy the ordered item. This route shows a stop only while you carry the named order together with its item: carry both in your bags, not the bank.
  note Each different order can be delivered once per day; a duplicate waits for the next day.

step Shipping Label
  only Alliance
  when has 280179
  tip Your first Waylaid Crate comes with a Shipping Label: a one-time quest worth 2,000 reputation.
  accept 98247
  turnin 98247

step Shipping Label
  only Horde
  when has 280180
  tip Your first Waylaid Crate comes with a Shipping Label: a one-time quest worth 2,000 reputation.
  accept 98248
  turnin 98248
""")
for r in rows:
    out.append(f"""step {r['who']}: {r['item']}
  zone map {r['map']}
  when has {r['writ']}
  when has {r['req']}{' x'+str(r['cnt']) if r['cnt']>1 else ''}
  tip {tier[r['rep']]} order: bring {r['item']}{' x'+str(r['cnt']) if r['cnt']>1 else ''} to {r['who']} in {r['zone']}. Some customers show no quest mark: right-click them anyway.
  accept {r['q']}
  collect {r['req']}{' x'+str(r['cnt']) if r['cnt']>1 else ''} quest {r['q']}.{r['oi']}{'' if r['src'] else ' @'+str(r['pt'][0])+','+str(r['pt'][1])+' '+r['fr']}
  turnin {r['q']}
""")
open('/root/work/craphunt-forever/guides/rep/writs.guide','w').write('\n'.join(out))
print(len(rows), collections.Counter(tier[r['rep']] for r in rows), collections.Counter(r['zone'] for r in rows))
