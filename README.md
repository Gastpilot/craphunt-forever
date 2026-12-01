# Craphunt Forever

A community addon for Polestar, the leveling guide addon for World of
Warcraft: Forever, by Craphunt. It is a separate addon with Craphunt's own
guides; it is not made by Polestar.

Everything here is for level 60 in WoW Forever and uses Forever's own content:
Mount Hyjal, the new reputations, Blackmaw Hold, Craftsman's Writs, Forever's
new consumables and its secrets.

## For players

1. Install Polestar first.
2. Download `PolestarPack_CraphuntForever-<version>.zip` from this project's releases and unzip
   it into the game's `Interface/AddOns/` folder, next to `Polestar`.
3. Restart the game (or `/reload` when updating). Its guides appear in Polestar's guide menu
   (`/polestar guides`) under Community guides; Options > Community guides
   (`/polestar packs`) turns the addon on or off.

Credits: Craphunt. Licence: CC-BY-4.0 (see `LICENSE`).

This addon is supported by Craphunt, not by Polestar: report its problems
here.

## Contents

Since 0.7.0 this addon also holds every guide of the older *Craphunt's Forever Expansion*: one
addon instead of two. All guides sit in folders that start with **Craphunt ·** in Polestar's
guide menu, so they are easy to tell from Polestar's own:

| Category | Folder | Guides |
|---|---|---|
| Miscellaneous | Craphunt · Start here | *Level 60: start here*: trainer and riding, then a menu of the level 60 routes below |
| Leveling | Craphunt · Leveling: Forever zones | Zephras Isle, Riverglades, Shen'dralas, Mount Hyjal (per faction) |
| Leveling | Craphunt · Leveling: 57-60 | 57-60 in two parts (Hyjal and Winterspring, then Azshara, Silithus, Un'Goro) and 59-60 by Auction House turn-ins |
| Reputation / Misc. | Craphunt · Mount Hyjal at 60 | Getting to Mount Hyjal, Guardians of Hyjal, Barkskin Burrow |
| Reputation | Craphunt · Reputation farms | Timbermaw, Kirin Tor / Earthen Ring motes, Craftsman's Writs, cloth donations |
| Dungeons | Craphunt · Dungeon quests | Every Forever dungeon's quests: Blackmaw Hold, Shaper's Terrace, Alcaz Prison, Krol'dok Stronghold, City of Dalaran, Excavation Site, Hall of Thanes, Ruins of Lordaeron, and Forever's new quests in the classic dungeons |
| Dungeons | Craphunt · Keys and attunements | Onyxia (per faction), Molten Core, Blackwing Lair, Naxxramas, Upper Blackrock Spire, Scholomance, Shadowforge, City of Dalaran, the dropped keys |
| Dungeons | Craphunt · Dungeon quest rewards | Mark of Fordring, Mirah's Song, Voodoo Feathers, Blackhand's Breadth, Engraved Band |
| Dungeons | Craphunt · Raid prequests | Zul'Gurub: Zandalar quests |
| Class | Craphunt · Tier 0.5 set quests | The whole Dungeon Set 2 chain for every class and faction |
| Miscellaneous | Craphunt · Raid preparation | Raid ready check, consumable checklists (Strength, Agility and Hunters, casters, healers, tanks) and *Jujus*: Mau'ari's quests in Everlook, then the E'ko farm for Juju Power and Juju Might |
| Miscellaneous | Craphunt · Gold making | Pix Xizzix's weekly, Devilsaur Leather, Frostsabers, elemental essences, Runecloth and Felcloth |
| Miscellaneous | Craphunt · Side quests: Eastern Kingdoms / Kalimdor | Forever's new side quests, 1-20, 20-40 and 40-60, per faction |
| Exploration | Craphunt · Exploration at 60 | Every unexplored area of each continent |
| Collectibles | Craphunt · Secrets | Bag guides: *Barkskin Satchel* (18 slots, the bead farm to Honored), *Hyjal Postal Satchel* (18 slots), *Nami's Red Bag* (16 slots); Dawn Waker, Cozy Sleeping Bag, small secrets |
| Collectibles | Craphunt · Collections | Library books, one sweep per faction |

**The way there is part of every guide.** Wherever a guide moves you to another zone or
continent, a *Travel to …* step leads the way first: the flight master and the flight, the boat
or zeppelin dock, and the zone crossings to walk, all from Polestar's own travel planner. Dungeon
objectives point at the dungeon's entrance, Auction House items at your faction's Auction House.

## Good to know

- Some Forever facts in the tips are early community findings (marked "players report"):
  check them in game and report what differs.
- Polestar's travel data does not know Mount Hyjal's flight paths or the Zephras Isle skycutters
  yet: from Hyjal the guides walk to the Tainted Foothills flight point (Bluebell), and the
  skycutter docks in Valanaar are beta coordinates. Report them if they are off.
- The travel steps assume a level 60 character who knows its flight paths. Missing one? Fly to
  the nearest one you know and walk the rest.
- Removing the old addon: delete the folder `PolestarPack_CraphuntsForeverExpansion` from
  `Interface/AddOns/`. This addon replaces it.
- Oura Stormspinner's runecloth quests (Windshapers) are ticked off by hand: the quest data
  lists them as Alliance-only.

## How it was made

Quests, NPCs, objects and items come from Polestar's Forever data build (`forge data build`
with a QuestieDB Forever release and the Forever client tables from wago.tools). Tips that go
beyond the data come from ConquestCapped, Method, RankedBoost, Warcraft Tavern, Mobalytics,
wowclassicforever.info and LFCarry, rewritten in our own words. Every guide passes
`forge guide lint` with no errors and plays to the end in `polestar playtest`. The older guides
were turned back into `.guide` files from the old addon's compiled guides; `gen/routes.py`
writes the travel steps from `polestar playtest --honest`'s findings and Polestar's travel planner.

## For authors

You need Node 24 or newer, Lua 5.1 and a Polestar clone with `npm link`
run in it (`polestar doctor` checks all of it), and `forge` built in the
clone (`cargo build --release -p forge` in its `rust/`) on your PATH. From
this folder:

- `polestar find <text>`: look up quest, NPC, object, item and guide ids.
- `forge guide lint`: check the guides.
- `polestar playtest`: play every guide to the end in the real addon.
- `forge release pack`: write the release zip to `dist/`.
