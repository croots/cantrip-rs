# Card sprint: every remaining card, by cluster

The engine still lacks about 19,000 cards. We sorted them into groups of cards that work alike, so that one person or one agent can write a
whole group with the same few helpers. This page says how to take a group, how we work, and what is left.

Lists made on 22 December 2026, from `main` at `28ef216b8a`. Claims are made on [the sprint issue](https://github.com/cantrip-rs/cantrip-rs/issues/4406): **the comments there are always newer than the tables here.**

| | Cards |
|---|---|
| Sorted on 21 December | 20,921 |
| Landed on `main` since | 1,624 |
| In an open pull request, or being written now | 1,274 |
| **Free to claim** | **17,838 in 314 clusters** |
| Set aside, not part of the sprint (stickers, attractions, conspiracies, draft and ante cards) | 185 |

- [Claim a cluster](#claim-a-cluster)
- [How we work](#how-we-work)
- [What a pull request needs](#what-a-pull-request-needs)
- [So that branches do not collide](#so-that-branches-do-not-collide)
- [The clusters](#the-clusters)
- Briefs: [implementer](briefs/implementer.md) (Haiku), [reviewer](briefs/reviewer.md) (Opus), [engine piece](briefs/engine.md) (Opus)

## Claim a cluster

1. **Choose** a cluster marked `open` in [the tables](#the-clusters), and look through the comments on [the sprint issue](https://github.com/cantrip-rs/cantrip-rs/issues/4406) for
   anyone who took it since. For a first one, take a small cluster with few "harder" cards and none that wait on the engine.
   A cluster of more than about 60 cards is claimed one batch at a time (`M001-03`); the batches are in the cluster's file.
2. **Comment** on the sprint issue: `Claiming F112` (or `Claiming M001-03`). If two people claim the same one, the earlier comment has it.
3. **Open an issue** for it in `cantrip-rs/cantrip-rs`: a title that says what the cards share and how many there are, the checklist from the
   bottom of the cluster's file, and `Claimed by` with your login. Add its number to your comment. Your commits say `Part of #N`, your pull
   request `Closes #N`.
4. **Check single cards.** Someone may already hold one of them by itself: search the open issues for its name
   (`gh issue list --repo cantrip-rs/cantrip-rs --search '"Card Name" in:title'`). Leave those out. Cards marked "Commander chunk" also stand on
   one of those lists (#3275 to #3315), where people claim card by card: search for these in particular.
5. **Keep it alive.** As everywhere in this repository, a claim lasts 24 hours from the last sign of work. Open a draft pull request as soon as you have a
   commit, and push to it. After 24 hours without a push, others may take the cluster.
6. **Give it back** with a comment (`Releasing F112`) if you stop. Say which cards are done.

Take one cluster at a time, and the next when the first is in review.

## How we work

1. **Implement.** One implementer writes 20 to 35 cards that are alike, each with its own scenarios, one commit per card. The checks must notice every
   ability deleted, every number changed and every condition flipped. A card the engine can't do exactly is left out, never approximated.
2. **Review.** Somebody else (another person, or a stronger model in a fresh session) goes through every card against its Oracle text and rulings, breaks it to see whether
   the scenarios notice, fixes what is wrong, and tries the cards that were left out.
3. **Full run.** Every scenario in the repository and the contract tests, on the finished branch.
4. **One pull request per cluster** (or batch).

We use Claude Haiku for step 1 and Claude Opus for step 2, and Opus for both when the engine lacks a piece. The review is not optional:
it has found real mistakes in nearly every batch. Any model or none will do, as long as the checks and the second pair of eyes stay.

Order of work: the "straightforward" cards of the mechanics and functions first, because they give the most cards per hour; then clusters where one engine piece
frees many cards; then the "harder" cards. You are free to pick in any order.

To hand a batch to an agent, give it this and nothing more from memory:

```
You implement Magic cards in the Cantrip engine. First read, whole: PLAN/briefs/implementer.md. Follow it exactly, to the end.
WORKTREE: <its own worktree, on the latest main>
CARDS: <the names from one batch>
ISSUE: #<N>
BASE: <commit>
Hints: <cards on main that are close; helpers to use; traps you know of>
```

`PLAN` is a checkout of this branch: `git clone -b card-sprint --single-branch https://github.com/croots/cantrip-rs PLAN`

## What a pull request needs

- The repository's own rules come first: `CLAUDE.md`, `docs/adding-cards.md` and `.claude/skills/add-cards/`.
- Commits in this order: `Engine:` (if any), `Mechanics:` (if any), then one `Card: Name` per card with its JSON, its Rust file and its scenarios.
- The text starts with `Closes #N.` and has these parts: Cards, Shared mechanics, Left out, Honest gaps, Verification. The [reviewer brief](briefs/reviewer.md#pull-request-body)
  says what goes in each. State exactly what you ran, and what you did not.
- Cards left out are listed with the one missing piece. They go back to the pool.

## So that branches do not collide

Many branches are open at once, and git merges some conflicts without a word into a tree that does not build.

- Never change the parameters of a function that is on `main`, not even to add one. Write a new function beside it.
- Do not put every new helper at the same place. `effects.rs` right after `draw` is where everybody's collide.
- Put `INERT` entries (`crates/cantrip-script/tests/layer_pass_cases.rs`) at a random place in the list, not at the end.
- Before you write a shared helper, search `main`, and the open pull requests, for the sentence. Two versions of one helper is the most common reason
  for a second round.
- Rebase onto `main` before you open the pull request, then type-check the whole workspace: helpers sometimes get new names.
- Edit files by name, never with a pattern over `cards/` or `scenarios/`.

## The clusters

- **Straightforward**: a script judged that cards already in the engine show how to do every line. Good for a small model.
- **Harder**: something about the card is unusual. Better for a strong model, or by hand.
- **Engine first**: waits on the mechanic in brackets. Take these together with the [engine brief](briefs/engine.md), and tell the sprint issue which piece you build.
- These levels are a guess made by script, partly on 21 December. Main moves fast: search it before you believe that something is missing.
- **Taken** clusters show the number of cards being worked on. **Leftovers** are clusters that landed except for a few cards; each of those has a reason, so read the pull request first.

### Tribal

| ID | Cluster | Left | Straightforward | Harder | Engine first | Status |
|---|---|---|---|---|---|---|
| [T001](clusters/T001.md) | Tribal: Zombie | 134 | 95 | 39 | 0 | open |
| [T002](clusters/T002.md) | Tribal: Spirit | 121 | 76 | 45 | 0 | open |
| [T003](clusters/T003.md) | Tribal: Human | 124 | 88 | 36 | 0 | open |
| [T004](clusters/T004.md) | Tribal: choose a creature type | 124 | 66 | 58 | 0 | open |
| [T005](clusters/T005.md) | Tribal: small types | 124 | 69 | 55 | 0 | open |
| [T006](clusters/T006.md) | Tribal: Slivers | 4 | 0 | 2 | 2 (Encore, Fateseal) | leftovers |
| [T007](clusters/T007.md) | Tribal: Elf, Druid, Archer | 94 | 77 | 17 | 0 | open |
| [T008](clusters/T008.md) | Tribal: Pirate, Ninja, Rogue, Assassin, Outlaw | 88 | 56 | 32 | 0 | open |
| [T009](clusters/T009.md) | Tribal: Goblin | 86 | 71 | 15 | 0 | open |
| [T010](clusters/T010.md) | Tribal: Dragon | 83 | 58 | 25 | 0 | open |
| [T011](clusters/T011.md) | Tribal: Ally | 69 | 59 | 10 | 0 | open |
| [T012](clusters/T012.md) | Tribal: Vampire | 67 | 54 | 13 | 0 | open |
| [T013](clusters/T013.md) | Tribal: Rat, Squirrel, Spider, Insect, Cat and similar | 66 | 44 | 22 | 0 | open |
| [T014](clusters/T014.md) | Tribal: Phyrexian, Myr, Golem, Construct, Thopter and similar | 63 | 30 | 33 | 0 | open |
| [T015](clusters/T015.md) | Tribal: Soldier | 58 | 46 | 12 | 0 | open |
| [T016](clusters/T016.md) | Tribal: Treefolk, Saproling, Fungus, Plant, Dryad and similar | 56 | 35 | 21 | 0 | open |
| [T017](clusters/T017.md) | Tribal: Giant, Ogre, Dwarf, Minotaur | 55 | 44 | 11 | 0 | open |
| [T018](clusters/T018.md) | Tribal: Warrior, Berserker | 53 | 37 | 16 | 0 | open |
| [T019](clusters/T019.md) | Tribal: Wizard | 53 | 41 | 12 | 0 | open |
| T020 | Tribal: Merfolk | 0 | 0 | 0 | 0 | done |
| [T021](clusters/T021.md) | Tribal: Hero, Villain, Mutant, Avenger, Gamma | 46 | 33 | 13 | 0 | open |
| [T022](clusters/T022.md) | Tribal: Beast, Kavu, Bear, Hydra, Wurm | 45 | 35 | 10 | 0 | open |
| [T023](clusters/T023.md) | Tribal: Wolf, Werewolf | 43 | 31 | 12 | 0 | open |
| [T024](clusters/T024.md) | Tribal: Angel, Bird, Griffin, Pegasus | 41 | 26 | 15 | 0 | open |
| [T025](clusters/T025.md) | Tribal: Knight | 40 | 34 | 6 | 0 | open |
| [T026](clusters/T026.md) | Tribal: Demon, Devil, Horror, Imp, Nightmare and similar | 38 | 22 | 16 | 0 | open |
| [T027](clusters/T027.md) | Tribal: several tribes at once | 36 | 9 | 27 | 0 | open |
| [T028](clusters/T028.md) | Tribal: Dinosaur | 32 | 27 | 5 | 0 | open |
| [T029](clusters/T029.md) | Tribal: Elemental | 32 | 23 | 9 | 0 | open |
| T030 | Party | 0 | 0 | 0 | 0 | done |
| [T031](clusters/T031.md) | Tribal: Wall | 30 | 18 | 12 | 0 | open |
| [T032](clusters/T032.md) | Tribal: Kithkin, Faerie, Shapeshifter | 30 | 24 | 6 | 0 | open |
| T033 | Tribal: Rebel, Mercenary | 0 | 0 | 0 | 0 | done |
| [T034](clusters/T034.md) | Tribal: Samurai, Snake, Fox, Monk, Shaman and similar | 29 | 20 | 9 | 0 | open |
| [T035](clusters/T035.md) | Tribal: Cleric | 27 | 21 | 6 | 0 | open |
| [T036](clusters/T036.md) | Tribal: Eldrazi, Drone | 26 | 16 | 10 | 0 | open |
| [T037](clusters/T037.md) | Tribal: Serpent, Leviathan, Octopus, Kraken, Fish and similar | 18 | 13 | 5 | 0 | open |
| [T038](clusters/T038.md) | Shrines | 17 | 13 | 4 | 0 | open |
| [T039](clusters/T039.md) | Tribal: Dalek, Cyberman, Alien, Astartes, Tyranid and similar | 15 | 4 | 11 | 0 | open |
| [T040](clusters/T040.md) | Tribal: Orc, Army, Goat | 8 | 6 | 2 | 0 | open |

### Mechanic

| ID | Cluster | Left | Straightforward | Harder | Engine first | Status |
|---|---|---|---|---|---|---|
| [M001](clusters/M001.md) | Kicker and multikicker | 196 | 161 | 35 | 0 | open |
| [M002](clusters/M002.md) | Double-faced and flip cards | 196 | 146 | 50 | 0 | open |
| [M003](clusters/M003.md) | Cycling (all kinds) | 194 | 166 | 28 | 0 | open |
| [M004](clusters/M004.md) | Clue, Food, Blood, Map, Powerstone tokens | 181 | 133 | 48 | 0 | open |
| [M005](clusters/M005.md) | Face-down: morph, megamorph, disguise, manifest, cloak | 160 | 120 | 40 | 0 | open |
| [M006](clusters/M006.md) | Graveyard-count conditions: threshold, delirium, undergrowth, spell mastery | 152 | 147 | 5 | 0 | open |
| [M007](clusters/M007.md) | Flashback | 140 | 122 | 18 | 0 | open |
| [M008](clusters/M008.md) | Energy and rad counters | 137 | 93 | 44 | 0 | open |
| [M009](clusters/M009.md) | Poison: toxic, corrupted, infect, proliferate | 134 | 101 | 33 | 0 | open |
| [M010](clusters/M010.md) | Hellbent, domain, chroma, fateful hour, lieutenant, addendum (counted or gated bonuses) | 133 | 110 | 23 | 0 | open |
| [M011](clusters/M011.md) | Bloodthirst, renown, monstrosity, tribute, bolster, support (one-time growth) | 129 | 22 | 40 | 67 (Bloodthirst, Bolster, Convert, Living metal, More Than Meets the Eye, Partner with, Renown, Support) | open |
| [M012](clusters/M012.md) | Graft, modular, evolve, adapt, outlast, fabricate (counter bodies) | 125 | 54 | 62 | 9 (Amplify) | open |
| [M013](clusters/M013.md) | Annihilator, ingest, devoid (Eldrazi) | 121 | 98 | 23 | 0 | open |
| [M014](clusters/M014.md) | Attack-group conditions: battalion, pack tactics, raid, formidable, ferocious, coven | 98 | 83 | 15 | 0 | open |
| [M015](clusters/M015.md) | Rally, cohort, alliance, landfall | 97 | 85 | 12 | 0 | open |
| [M016](clusters/M016.md) | Convoke, assist, delve, undaunted, offering (cost helpers) | 97 | 85 | 12 | 0 | open |
| [M017](clusters/M017.md) | Sagas | 97 | 54 | 43 | 0 | open |
| [M018](clusters/M018.md) | Heroic, inspired, radiance | 94 | 76 | 18 | 0 | open |
| [M019](clusters/M019.md) | Combat keywords: flanking, provoke, rampage, melee, myriad, battle cry, dethrone, exalted | 89 | 77 | 12 | 0 | open |
| [M020](clusters/M020.md) | Vanishing, fading, echo, cumulative upkeep | 89 | 66 | 23 | 0 | open |
| [M021](clusters/M021.md) | Spell-copy keywords: replicate, conspire, casualty, demonstrate, storm, cipher | 89 | 58 | 22 | 9 (Demonstrate, Gravestorm) | open |
| [M022](clusters/M022.md) | Dice | 87 | 13 | 74 | 0 | open |
| [M023](clusters/M023.md) | Modal cost keywords: entwine, escalate, overload, cleave, strive | 86 | 40 | 14 | 32 (Entwine) | open |
| [M024](clusters/M024.md) | Improvise, affinity, metalcraft | 85 | 65 | 20 | 0 | open |
| [M025](clusters/M025.md) | Snow | 2 | 2 | 0 | 0 | leftovers |
| [M026](clusters/M026.md) | Hand-ability keywords: bloodrush, reinforce, forecast, transmute, channel, grandeur | 82 | 54 | 28 | 0 | open |
| [M027](clusters/M027.md) | Prowl, freerunning, spectacle, surge (alternative costs) | 2 | 1 | 1 | 0 | leftovers |
| M028 | Time counters: suspend, time travel | 74 | – | – | – | **taken** (PR #4384) |
| M029 | Goad | 68 | – | – | – | **taken** (issue #4356) |
| [M030](clusters/M030.md) | Cast from graveyard: retrace, escape, jump-start, dredge, recover | 1 | 0 | 1 | 0 | leftovers |
| M031 | Evasion keywords: shadow, horsemanship, skulk, unleash, riot | 0 | 0 | 0 | 0 | done |
| M032 | Monarch and initiative | 55 | – | – | – | **taken** (issue #4360) |
| M033 | Adventures | 0 | 0 | 0 | 0 | done |
| [M034](clusters/M034.md) | Madness | 2 | 1 | 1 | 0 | leftovers |
| M035 | Partner with pairs | 48 | – | – | – | **taken** (issue #4370) |
| M036 | Coin flips | 47 | – | – | – | **taken** (PR #4385) |
| M037 | Hideaway, imprint, learn | 47 | – | – | – | **taken** (issue #4365) |
| M038 | Votes and group choices | 46 | – | – | – | **taken** (PR #4386) |
| [M039](clusters/M039.md) | Unearth | 4 | 1 | 3 | 0 | leftovers |
| [M040](clusters/M040.md) | Cascade, discover, miracle | 1 | 0 | 1 | 0 | leftovers |
| M041 | Split cards | 44 | – | – | – | **taken** (PR #4382) |
| [M042](clusters/M042.md) | Amass | 2 | 1 | 1 | 0 | leftovers |
| M043 | Converge, sunburst, adamant | 43 | – | – | – | **taken** (issue #4368) |
| M044 | Bestow | 0 | 0 | 0 | 0 | done |
| [M045](clusters/M045.md) | Foretell | 2 | 0 | 2 | 0 | leftovers |
| [M046](clusters/M046.md) | Living weapon, For Mirrodin!, reconfigure | 1 | 1 | 0 | 0 | leftovers |
| M047 | Morbid and revolt | 37 | – | – | – | **taken** (issue #4366) |
| [M048](clusters/M048.md) | Fuse and aftermath split cards | 1 | 1 | 0 | 0 | leftovers |
| [M049](clusters/M049.md) | Venture into the dungeon | 37 | 0 | 0 | 37 (Venture into the dungeon) | open |
| M050 | Buyback | 0 | 0 | 0 | 0 | done |
| M051 | Bushido | 36 | – | – | – | **taken** (issue #4399) |
| M052 | The Ring tempts you | 35 | – | – | – | **taken** (issue #4374) |
| M053 | Battles (Sieges) | 34 | – | – | – | **taken** (issue #4377) |
| M054 | Persist, undying, wither | 0 | 0 | 0 | 0 | done |
| [M055](clusters/M055.md) | Daybound | 1 | 0 | 1 | 0 | leftovers |
| M056 | Mutate | 32 | – | – | – | **taken** (issue #4376) |
| [M057](clusters/M057.md) | Constellation | 1 | 1 | 0 | 0 | leftovers |
| M058 | Exert | 31 | – | – | – | **taken** (issue #4375) |
| [M059](clusters/M059.md) | Afterlife, afflict, soulshift, haunt | 31 | 0 | 20 | 11 (Afterlife) | open |
| M060 | Clash and kinship | 29 | – | – | – | **taken** (issue #4401) |
| M061 | Rebound | 0 | 0 | 0 | 0 | done |
| M062 | Splice | 0 | 0 | 0 | 0 | done |
| [M063](clusters/M063.md) | Doctor's companion | 27 | 0 | 0 | 27 (Doctor's companion, Partner with) | open |
| M064 | Populate | 26 | – | – | – | **taken** (issue #4392) |
| M065 | Soulshift | 26 | – | – | – | **taken** (issue #4402) |
| M066 | Choose a background | 25 | – | – | – | **taken** (issue #4378) |
| [M067](clusters/M067.md) | Encore | 25 | 0 | 0 | 25 (Encore) | open |
| M068 | Disturb | 25 | – | – | – | **taken** (issue #4400) |
| M069 | Exploit | 23 | – | – | – | **taken** (issue #4391) |
| M070 | Level Up | 0 | 0 | 0 | 0 | done |
| [M071](clusters/M071.md) | Soulbond | 1 | 1 | 0 | 0 | leftovers |
| [M072](clusters/M072.md) | Incubate | 21 | 8 | 13 | 0 | open |
| M073 | Evoke | 20 | – | – | – | **taken** (issue #4383) |
| [M074](clusters/M074.md) | Split second | 1 | 1 | 0 | 0 | leftovers |
| M075 | Traps | 19 | – | – | – | **taken** (issue #4381) |
| M076 | Backup | 0 | 0 | 0 | 0 | done |
| M077 | Connive | 17 | – | – | – | **taken** (issue #4389) |
| M078 | Enrage | 17 | – | – | – | **taken** (issue #4380) |
| M079 | Ninjutsu | 17 | – | – | – | **taken** (issue #4379) |
| M080 | Classes and Cases | 17 | – | – | – | **taken** (issue #4390) |
| M081 | Embalm, eternalize, scavenge | 0 | 0 | 0 | 0 | done |
| [M082](clusters/M082.md) | Awaken | 15 | 0 | 15 | 0 | open |
| [M083](clusters/M083.md) | Explore | 15 | 12 | 3 | 0 | open |
| [M084](clusters/M084.md) | Boast | 15 | 11 | 4 | 0 | open |
| [M085](clusters/M085.md) | Meld pairs | 15 | 9 | 6 | 0 | open |
| [M086](clusters/M086.md) | Umbra armor | 15 | 0 | 0 | 15 (Umbra armor) | open |
| [M087](clusters/M087.md) | Transformers: living metal, convert | 14 | 0 | 0 | 14 (Convert, Living metal, More Than Meets the Eye) | open |
| [M088](clusters/M088.md) | Prototype | 13 | 11 | 2 | 0 | open |
| [M089](clusters/M089.md) | One-off mechanics, engine work first | 13 | 0 | 2 | 11 (Aura Swap, Fateseal, Fortify, Rulebreaker) | open |
| [M090](clusters/M090.md) | One-off mechanics | 13 | 4 | 9 | 0 | open |
| [M091](clusters/M091.md) | Champion | 12 | 0 | 12 | 0 | open |
| [M092](clusters/M092.md) | Detain | 12 | 0 | 0 | 12 (Detain) | open |
| [M093](clusters/M093.md) | Extort | 8 | 7 | 1 | 0 | open |
| [M094](clusters/M094.md) | Read Ahead | 8 | 4 | 4 | 0 | open |

### Function

| ID | Cluster | Left | Straightforward | Harder | Engine first | Status |
|---|---|---|---|---|---|---|
| [F001](clusters/F001.md) | Spells: Destroy or exile one target | 347 | 285 | 62 | 0 | open |
| [F002](clusters/F002.md) | Spells: Deal damage | 283 | 243 | 40 | 0 | open |
| [F003](clusters/F003.md) | Planeswalkers | 236 | 153 | 79 | 4 (Partner with, Rulebreaker, Venture into the dungeon) | open |
| [F004](clusters/F004.md) | Auras with triggers | 228 | 191 | 37 | 0 | open |
| [F005](clusters/F005.md) | Spells: modal (choose one) | 213 | 165 | 48 | 0 | open |
| [F006](clusters/F006.md) | Creatures: stop or force attacks, blocks, spells, always on | 210 | 180 | 30 | 0 | open |
| [F007](clusters/F007.md) | Artifacts: mixed small effects | 209 | 149 | 60 | 0 | open |
| [F008](clusters/F008.md) | Spells: Draw cards | 208 | 163 | 45 | 0 | open |
| [F009](clusters/F009.md) | Spells: Affect every creature or permanent at once | 198 | 152 | 46 | 0 | open |
| [F010](clusters/F010.md) | Creatures: pump one creature, activated | 188 | 187 | 1 | 0 | open |
| [F011](clusters/F011.md) | Creatures: put or move counters, on other triggers | 188 | 164 | 24 | 0 | open |
| [F012](clusters/F012.md) | Lands: utility | 185 | 159 | 26 | 0 | open |
| [F013](clusters/F013.md) | Enchantments: mixed small effects | 183 | 113 | 70 | 0 | open |
| [F014](clusters/F014.md) | Creatures: grant abilities, activated | 165 | 152 | 13 | 0 | open |
| [F015](clusters/F015.md) | Vehicles and vehicle support | 156 | 121 | 35 | 0 | open |
| [F016](clusters/F016.md) | Artifacts: mana rocks | 142 | 122 | 20 | 0 | open |
| [F017](clusters/F017.md) | Spells: Counter spells | 141 | 119 | 22 | 0 | open |
| [F018](clusters/F018.md) | Creatures: deal damage, activated | 141 | 132 | 9 | 0 | open |
| [F019](clusters/F019.md) | Auras: lock down, shrink or steal | 137 | 115 | 22 | 0 | open |
| [F020](clusters/F020.md) | Legendary and historic matter | 134 | 110 | 24 | 0 | open |
| [F021](clusters/F021.md) | Auras: buffs and keywords | 134 | 120 | 14 | 0 | open |
| [F022](clusters/F022.md) | Equipment with triggers | 130 | 104 | 26 | 0 | open |
| [F023](clusters/F023.md) | Spells: Search a library | 129 | 112 | 17 | 0 | open |
| [F024](clusters/F024.md) | Creatures: put or move counters, always on | 127 | 104 | 23 | 0 | open |
| [F025](clusters/F025.md) | Equipment: stats and keywords | 120 | 103 | 17 | 0 | open |
| [F026](clusters/F026.md) | Spells: Return permanents to hand | 118 | 106 | 12 | 0 | open |
| [F027](clusters/F027.md) | Creatures: destroy or exile one target, activated | 116 | 97 | 19 | 0 | open |
| [F028](clusters/F028.md) | Equipment and Aura support | 110 | 81 | 29 | 0 | open |
| [F029](clusters/F029.md) | Choose a colour | 108 | 85 | 23 | 0 | open |
| [F030](clusters/F030.md) | Creatures: draw cards, on other triggers | 107 | 80 | 27 | 0 | open |
| [F031](clusters/F031.md) | Creatures: put or move counters, activated | 104 | 88 | 16 | 0 | open |
| [F032](clusters/F032.md) | Creatures: grant abilities, always on | 106 | 66 | 40 | 0 | open |
| [F033](clusters/F033.md) | Creatures: pump one creature, always on | 102 | 98 | 4 | 0 | open |
| [F034](clusters/F034.md) | Commander matters | 99 | 68 | 31 | 0 | open |
| [F035](clusters/F035.md) | Spells: Pump one creature | 98 | 96 | 2 | 0 | open |
| [F036](clusters/F036.md) | Creatures: create tokens, on other triggers | 94 | 75 | 19 | 0 | open |
| [F037](clusters/F037.md) | Spells: Create tokens | 93 | 76 | 17 | 0 | open |
| [F038](clusters/F038.md) | Spells: Return cards from graveyard to hand or library | 92 | 80 | 12 | 0 | open |
| [F039](clusters/F039.md) | Creatures: destroy or exile one target, when it enters | 91 | 83 | 8 | 0 | open |
| [F040](clusters/F040.md) | Creatures: buff a group, always on | 91 | 75 | 16 | 0 | open |
| [F041](clusters/F041.md) | Creatures: change what things cost, always on | 86 | 76 | 10 | 0 | open |
| [F042](clusters/F042.md) | Auras with activated or granted abilities | 84 | 81 | 3 | 0 | open |
| [F043](clusters/F043.md) | Creatures: mana dorks | 82 | 64 | 18 | 0 | open |
| [F044](clusters/F044.md) | Creatures: deal damage, on other triggers | 79 | 64 | 15 | 0 | open |
| [F045](clusters/F045.md) | Spells: Look at or play cards from the library top | 78 | 71 | 7 | 0 | open |
| [F046](clusters/F046.md) | Creatures: search a library, when it enters | 77 | 71 | 6 | 0 | open |
| [F047](clusters/F047.md) | Creatures: mill and graveyard hate, mixed timing | 75 | 63 | 12 | 0 | open |
| [F048](clusters/F048.md) | Creatures: size that counts something, always on | 74 | 61 | 13 | 0 | open |
| [F049](clusters/F049.md) | Creatures: animate or change types and colours, activated | 74 | 37 | 37 | 0 | open |
| [F050](clusters/F050.md) | Spells: Put or move counters | 74 | 68 | 6 | 0 | open |
| [F051](clusters/F051.md) | Creatures: return permanents to hand, when it enters | 74 | 72 | 2 | 0 | open |
| [F052](clusters/F052.md) | Creatures: create tokens, when it enters | 73 | 64 | 9 | 0 | open |
| [F053](clusters/F053.md) | Spells: Discard and hand attack | 72 | 62 | 10 | 0 | open |
| [F054](clusters/F054.md) | Spells: Make a player sacrifice | 71 | 60 | 11 | 0 | open |
| [F055](clusters/F055.md) | Creatures: create tokens, activated | 70 | 58 | 12 | 0 | open |
| [F056](clusters/F056.md) | Creatures: put or move counters, when it enters | 70 | 50 | 20 | 0 | open |
| [F057](clusters/F057.md) | Spells: Return creatures from graveyard to battlefield | 69 | 60 | 9 | 0 | open |
| [F058](clusters/F058.md) | Creatures: draw cards, activated | 65 | 52 | 13 | 0 | open |
| [F059](clusters/F059.md) | Lands: mana only | 6 | 6 | 0 | 0 | leftovers |
| [F060](clusters/F060.md) | Spells: Buff a group | 62 | 57 | 5 | 0 | open |
| [F061](clusters/F061.md) | Creatures: pump one creature, on other triggers | 62 | 59 | 3 | 0 | open |
| [F062](clusters/F062.md) | Creatures: life loss and drain, on other triggers | 62 | 48 | 14 | 0 | open |
| [F063](clusters/F063.md) | Spells: Life loss and drain | 62 | 50 | 12 | 0 | open |
| [F064](clusters/F064.md) | Spells: Gain life | 61 | 45 | 16 | 0 | open |
| [F065](clusters/F065.md) | Creatures: tap, untap, freeze, activated | 59 | 54 | 5 | 0 | open |
| [F066](clusters/F066.md) | Creatures: unusual effects, always on | 60 | 29 | 31 | 0 | open |
| [F067](clusters/F067.md) | Creatures: copy spells, permanents, tokens, on other triggers | 60 | 29 | 31 | 0 | open |
| [F068](clusters/F068.md) | Auras on other things | 59 | 41 | 18 | 0 | open |
| [F069](clusters/F069.md) | Spells: Gain or exchange control | 58 | 40 | 18 | 0 | open |
| [F070](clusters/F070.md) | Spells: Tap, untap, freeze | 58 | 51 | 7 | 0 | open |
| [F071](clusters/F071.md) | Spells: Prevent or redirect damage | 57 | 47 | 10 | 0 | open |
| [F072](clusters/F072.md) | Creatures: prevent or redirect damage, activated | 55 | 47 | 8 | 0 | open |
| [F073](clusters/F073.md) | Artifacts: put or move counters | 56 | 38 | 18 | 0 | open |
| [F074](clusters/F074.md) | Spells: Fight or bite | 52 | 51 | 1 | 0 | open |
| [F075](clusters/F075.md) | Creatures: life loss and drain, mixed timing | 52 | 40 | 12 | 0 | open |
| [F076](clusters/F076.md) | Creatures: gain or exchange control | 52 | 33 | 19 | 0 | open |
| [F077](clusters/F077.md) | Creatures: create tokens, when it dies | 52 | 47 | 5 | 0 | open |
| [F078](clusters/F078.md) | Artifacts: deal damage | 52 | 45 | 7 | 0 | open |
| [F079](clusters/F079.md) | Creatures: return permanents to hand, activated | 49 | 47 | 2 | 0 | open |
| [F080](clusters/F080.md) | Auras on lands | 50 | 42 | 8 | 0 | open |
| F081 | Enchantments: buff a group | 0 | 0 | 0 | 0 | done |
| [F082](clusters/F082.md) | Creatures: life loss and drain, activated | 48 | 44 | 4 | 0 | open |
| [F083](clusters/F083.md) | Spells: Copy spells, permanents, tokens | 48 | 36 | 12 | 0 | open |
| [F084](clusters/F084.md) | Creatures: return creatures from graveyard to battlefield, mixed timing | 48 | 41 | 7 | 0 | open |
| [F085](clusters/F085.md) | Creatures: library and graveyard order | 46 | 27 | 19 | 0 | open |
| [F086](clusters/F086.md) | Creatures: look at or play cards from the library top, when it enters | 47 | 42 | 5 | 0 | open |
| [F087](clusters/F087.md) | Creatures: stop or force attacks, blocks, spells, activated | 46 | 43 | 3 | 0 | open |
| [F088](clusters/F088.md) | Creatures: gain life, mixed timing | 46 | 34 | 12 | 0 | open |
| [F089](clusters/F089.md) | Enchantments: create tokens, on other triggers | 46 | 34 | 12 | 0 | open |
| [F090](clusters/F090.md) | Creatures: return cards from graveyard to hand or library, when it enters | 45 | 44 | 1 | 0 | open |
| [F091](clusters/F091.md) | Enchantments: deal damage, on other triggers | 44 | 35 | 9 | 0 | open |
| [F092](clusters/F092.md) | Creatures: discard and hand attack, mixed timing | 45 | 42 | 3 | 0 | open |
| [F093](clusters/F093.md) | Creatures: tap, untap, freeze, in combat | 43 | 30 | 13 | 0 | open |
| [F094](clusters/F094.md) | Creatures: counter spells | 43 | 38 | 5 | 0 | open |
| F095 | Creatures: regenerate | 42 | – | – | – | **taken** (issue #4397) |
| F096 | Creatures: return creatures from graveyard to battlefield, activated | 40 | – | – | – | **taken** (issue #4396) |
| F097 | Creatures: deal damage, when it enters | 41 | – | – | – | **taken** (issue #4395) |
| F098 | Artifacts: draw cards, activated | 41 | – | – | – | **taken** (issue #4398) |
| [F099](clusters/F099.md) | Enchantments: destroy or exile one target | 39 | 33 | 6 | 0 | open |
| [F100](clusters/F100.md) | Creatures: put or move counters, in combat | 41 | 27 | 14 | 0 | open |
| [F101](clusters/F101.md) | Creatures: draw cards, when it enters | 41 | 34 | 7 | 0 | open |
| [F102](clusters/F102.md) | Creatures: pump one creature, in combat | 40 | 34 | 6 | 0 | open |
| [F103](clusters/F103.md) | Spells: Unusual effects | 40 | 22 | 18 | 0 | open |
| [F104](clusters/F104.md) | Enchantments: draw cards, on other triggers | 40 | 30 | 10 | 0 | open |
| [F105](clusters/F105.md) | Creatures: stop or force attacks, blocks, spells, mixed timing | 39 | 30 | 9 | 0 | open |
| [F106](clusters/F106.md) | Creatures: tap, untap, freeze, on other triggers | 39 | 30 | 9 | 0 | open |
| [F107](clusters/F107.md) | Creatures: return cards from graveyard to hand or library, activated | 1 | 1 | 0 | 0 | leftovers |
| [F108](clusters/F108.md) | Creatures: fight or bite | 38 | 32 | 6 | 0 | open |
| [F109](clusters/F109.md) | Creatures: search a library, mixed timing | 38 | 30 | 8 | 0 | open |
| [F110](clusters/F110.md) | Creatures: grant abilities, on other triggers | 38 | 29 | 9 | 0 | open |
| F111 | Creatures: affect every creature or permanent at once, activated | 38 | – | – | – | **taken** (issue #4405) |
| [F112](clusters/F112.md) | Creatures: look at or play cards from the library top, activated | 35 | 33 | 2 | 0 | open |
| [F113](clusters/F113.md) | Artifacts: create tokens | 37 | 27 | 10 | 0 | open |
| [F114](clusters/F114.md) | Enchantments: put or move counters, on other triggers | 29 | 14 | 15 | 0 | open |
| [F115](clusters/F115.md) | Creatures: add mana, activated | 1 | 1 | 0 | 0 | leftovers |
| F116 | Creatures: tap, untap, freeze, when it enters | 37 | – | – | – | **taken** (issue #4393) |
| [F117](clusters/F117.md) | Creatures: animate or change types and colours, in combat | 37 | 35 | 2 | 0 | open |
| [F118](clusters/F118.md) | Creatures: mixed small effects | 35 | 21 | 14 | 0 | open |
| [F119](clusters/F119.md) | Creatures: draw cards, in combat | 34 | 19 | 15 | 0 | open |
| F120 | Creatures: gain life, on other triggers | 34 | – | – | – | **taken** (issue #4403) |
| F121 | Creatures: return permanents to hand, on other triggers | 34 | – | – | – | **taken** (issue #4404) |
| [F122](clusters/F122.md) | Creatures: make a player sacrifice, mixed timing | 34 | 24 | 10 | 0 | open |
| [F123](clusters/F123.md) | Creatures: draw cards, on damage | 33 | 28 | 5 | 0 | open |
| [F124](clusters/F124.md) | Creatures: add mana, mixed timing | 33 | 28 | 5 | 0 | open |
| [F125](clusters/F125.md) | Everything else | 33 | 20 | 13 | 0 | open |
| [F126](clusters/F126.md) | Creatures: deal damage, in combat | 33 | 25 | 8 | 0 | open |
| [F127](clusters/F127.md) | Enchantments: life loss and drain | 33 | 26 | 7 | 0 | open |
| [F128](clusters/F128.md) | Curses | 33 | 20 | 13 | 0 | open |
| [F129](clusters/F129.md) | Creatures: deal damage, mixed timing | 33 | 29 | 4 | 0 | open |
| [F130](clusters/F130.md) | Creatures: change combat rules, always on | 4 | 0 | 4 | 0 | leftovers |
| [F131](clusters/F131.md) | Spells: Add mana | 32 | 28 | 4 | 0 | open |
| [F132](clusters/F132.md) | Creatures: buff a group, activated | 31 | 29 | 2 | 0 | open |
| [F133](clusters/F133.md) | Creatures: prevent or redirect damage, always on | 32 | 25 | 7 | 0 | open |
| [F134](clusters/F134.md) | Creatures: return cards from graveyard to hand or library, on other triggers | 32 | 29 | 3 | 0 | open |
| [F135](clusters/F135.md) | Creatures: copy spells, permanents, tokens, mixed timing | 32 | 17 | 15 | 0 | open |
| [F136](clusters/F136.md) | Artifacts: tap, untap, freeze | 31 | 27 | 4 | 0 | open |
| [F137](clusters/F137.md) | Creatures: destroy or exile one target, in combat | 31 | 26 | 5 | 0 | open |
| [F138](clusters/F138.md) | Creatures: copy spells, permanents, tokens, activated | 31 | 24 | 7 | 0 | open |
| F139 | Creatures: search a library, activated | 29 | – | – | – | **taken** (issue #4394) |
| [F140](clusters/F140.md) | Enchantments: look at or play cards from the library top | 31 | 23 | 8 | 0 | open |
| [F141](clusters/F141.md) | Creatures: draw then discard (loot, rummage, wheel) | 30 | 27 | 3 | 0 | open |
| [F142](clusters/F142.md) | Enchantments: gain life | 30 | 21 | 9 | 0 | open |
| [F143](clusters/F143.md) | Creatures: create tokens, mixed timing | 30 | 21 | 9 | 0 | open |
| [F144](clusters/F144.md) | Creatures: make a player sacrifice, on other triggers | 30 | 25 | 5 | 0 | open |
| [F145](clusters/F145.md) | Creatures: grant abilities, in combat | 29 | 23 | 6 | 0 | open |
| [F146](clusters/F146.md) | Creatures: change combat rules, mixed timing | 29 | 15 | 14 | 0 | open |
| [F147](clusters/F147.md) | Enchantments: deal damage, activated | 29 | 25 | 4 | 0 | open |
| [F148](clusters/F148.md) | Creatures: gain life, activated | 29 | 25 | 4 | 0 | open |
| [F149](clusters/F149.md) | Creatures: scry and surveil | 29 | 26 | 3 | 0 | open |
| [F150](clusters/F150.md) | Creatures: buff a group, in combat | 29 | 26 | 3 | 0 | open |
| [F151](clusters/F151.md) | Creatures: unusual effects, activated | 27 | 16 | 11 | 0 | open |
| [F152](clusters/F152.md) | Creatures: put cards from hand onto the battlefield | 28 | 23 | 5 | 0 | open |
| [F153](clusters/F153.md) | Enchantments: unusual effects | 28 | 13 | 15 | 0 | open |
| [F154](clusters/F154.md) | Creatures: draw cards, mixed timing | 28 | 21 | 7 | 0 | open |
| [F155](clusters/F155.md) | Spells: Stop or force attacks, blocks, spells | 28 | 21 | 7 | 0 | open |
| [F156](clusters/F156.md) | Enchantments: put or move counters, mixed timing | 27 | 20 | 7 | 0 | open |
| [F157](clusters/F157.md) | Spells: Library and graveyard order | 27 | 21 | 6 | 0 | open |
| [F158](clusters/F158.md) | Creatures: drawbacks: sacrifice it unless, sacrifice when, on other triggers | 27 | 16 | 11 | 0 | open |
| [F159](clusters/F159.md) | Enchantments: animate or change types and colours | 27 | 8 | 19 | 0 | open |
| [F160](clusters/F160.md) | Creatures: gain life, when it enters | 27 | 24 | 3 | 0 | open |
| [F161](clusters/F161.md) | Creatures: size that counts something, mixed timing | 27 | 25 | 2 | 0 | open |
| [F162](clusters/F162.md) | Spells: Mill and graveyard hate | 27 | 16 | 11 | 0 | open |
| [F163](clusters/F163.md) | Enchantments: draw cards, mixed timing | 27 | 15 | 12 | 0 | open |
| [F164](clusters/F164.md) | Creatures: discard and hand attack, when it enters | 26 | 22 | 4 | 0 | open |
| [F165](clusters/F165.md) | Creatures: look at or play cards from the library top, on other triggers | 26 | 22 | 4 | 0 | open |
| [F166](clusters/F166.md) | Creatures: affect every creature or permanent at once, mixed timing | 26 | 20 | 6 | 0 | open |
| [F167](clusters/F167.md) | Enchantments: prevent or redirect damage | 26 | 24 | 2 | 0 | open |
| F168 | Spells: Size that counts something | 0 | 0 | 0 | 0 | done |
| [F169](clusters/F169.md) | Artifacts: draw cards, mixed timing | 26 | 14 | 12 | 0 | open |
| [F170](clusters/F170.md) | Artifacts: gain life | 26 | 24 | 2 | 0 | open |
| [F171](clusters/F171.md) | Enchantments: deal damage, mixed timing | 26 | 11 | 15 | 0 | open |
| [F172](clusters/F172.md) | Spells: Exile and return (flicker) | 25 | 19 | 6 | 0 | open |
| [F173](clusters/F173.md) | Creatures: look at or play cards from the library top, always on | 25 | 19 | 6 | 0 | open |
| [F174](clusters/F174.md) | Creatures: drawbacks: sacrifice it unless, sacrifice when, when it enters | 25 | 23 | 2 | 0 | open |
| [F175](clusters/F175.md) | Creatures: return permanents to hand, mixed timing | 25 | 20 | 5 | 0 | open |
| [F176](clusters/F176.md) | Enchantments: stop or force attacks, blocks, spells | 25 | 15 | 10 | 0 | open |
| [F177](clusters/F177.md) | Creatures: life loss and drain, when it enters | 1 | 0 | 1 | 0 | leftovers |
| [F178](clusters/F178.md) | Enchantments: return permanents to hand | 24 | 18 | 6 | 0 | open |
| [F179](clusters/F179.md) | Creatures: destroy or exile one target, on damage | 24 | 18 | 6 | 0 | open |
| [F180](clusters/F180.md) | Creatures: size that counts something, activated | 24 | 22 | 2 | 0 | open |
| [F181](clusters/F181.md) | Creatures: tap, untap, freeze, mixed timing | 24 | 22 | 2 | 0 | open |
| [F182](clusters/F182.md) | Creatures: unusual effects, when it enters | 24 | 16 | 8 | 0 | open |
| [F183](clusters/F183.md) | Creatures: look at or play cards from the library top, mixed timing | 24 | 20 | 4 | 0 | open |
| F184 | Creatures: mill and graveyard hate, when it enters | 0 | 0 | 0 | 0 | done |
| [F185](clusters/F185.md) | Creatures: animate or change types and colours, mixed timing | 24 | 18 | 6 | 0 | open |
| [F186](clusters/F186.md) | Creatures: discard and hand attack, activated | 24 | 23 | 1 | 0 | open |
| [F187](clusters/F187.md) | Artifacts: destroy or exile one target | 24 | 22 | 2 | 0 | open |
| [F188](clusters/F188.md) | Creatures: buff a group, mixed timing | 23 | 19 | 4 | 0 | open |
| F189 | Spells: Draw then discard (loot, rummage, wheel) | 0 | 0 | 0 | 0 | done |
| [F190](clusters/F190.md) | Creatures: deal damage, always on | 23 | 18 | 5 | 0 | open |
| [F191](clusters/F191.md) | Artifacts: affect every creature or permanent at once | 23 | 14 | 9 | 0 | open |
| [F192](clusters/F192.md) | Creatures: make a player sacrifice, when it enters | 23 | 21 | 2 | 0 | open |
| [F193](clusters/F193.md) | Enchantments: copy spells, permanents, tokens | 22 | 14 | 8 | 0 | open |
| [F194](clusters/F194.md) | Enchantments: pump one creature | 22 | 18 | 4 | 0 | open |
| [F195](clusters/F195.md) | Creatures: return cards from graveyard to hand or library, mixed timing | 22 | 19 | 3 | 0 | open |
| [F196](clusters/F196.md) | Creatures: affect every creature or permanent at once, when it enters | 22 | 15 | 7 | 0 | open |
| [F197](clusters/F197.md) | Creatures: when spells can be cast, how permanents enter | 22 | 20 | 2 | 0 | open |
| [F198](clusters/F198.md) | Artifacts: animate or change types and colours | 22 | 11 | 11 | 0 | open |
| [F199](clusters/F199.md) | Creatures: doubling and replacement effects | 22 | 10 | 12 | 0 | open |
| [F200](clusters/F200.md) | Creatures: exile and return (flicker) | 21 | 17 | 4 | 0 | open |
| [F201](clusters/F201.md) | Creatures: return permanents to hand, in combat | 21 | 13 | 8 | 0 | open |
| [F202](clusters/F202.md) | Enchantments: tap, untap, freeze | 21 | 18 | 3 | 0 | open |
| F203 | Creatures: pump one creature, when it enters | 0 | 0 | 0 | 0 | done |
| [F204](clusters/F204.md) | Creatures: create tokens, on damage | 21 | 17 | 4 | 0 | open |
| [F205](clusters/F205.md) | Enchantments: affect every creature or permanent at once | 20 | 11 | 9 | 0 | open |
| [F206](clusters/F206.md) | Creatures: put or move counters, on damage | 20 | 14 | 6 | 0 | open |
| [F207](clusters/F207.md) | Enchantments: create tokens, activated | 20 | 14 | 6 | 0 | open |
| [F208](clusters/F208.md) | Creatures: return creatures from graveyard to battlefield, on other triggers | 20 | 14 | 6 | 0 | open |
| F209 | Artifacts: search a library | 0 | 0 | 0 | 0 | done |
| [F210](clusters/F210.md) | Creatures: destroy or exile one target, always on | 20 | 15 | 5 | 0 | open |
| [F211](clusters/F211.md) | Creatures: destroy or exile one target, when it dies | 20 | 18 | 2 | 0 | open |
| [F212](clusters/F212.md) | Creatures: put or move counters, when it dies | 1 | 0 | 1 | 0 | leftovers |
| [F213](clusters/F213.md) | Enchantments: discard and hand attack | 19 | 13 | 6 | 0 | open |
| [F214](clusters/F214.md) | Creatures: copy spells, permanents, tokens, always on | 19 | 16 | 3 | 0 | open |
| [F215](clusters/F215.md) | Artifacts: grant abilities | 19 | 9 | 10 | 0 | open |
| [F216](clusters/F216.md) | Spells: Grant abilities | 1 | 0 | 1 | 0 | leftovers |
| [F217](clusters/F217.md) | Lands: creature lands | 19 | 18 | 1 | 0 | open |
| [F218](clusters/F218.md) | Creatures: add mana, on other triggers | 19 | 15 | 4 | 0 | open |
| [F219](clusters/F219.md) | Vanilla and keyword-only | 2 | 2 | 0 | 0 | leftovers |
| [F220](clusters/F220.md) | Creatures: look at or play cards from the library top, on damage | 18 | 16 | 2 | 0 | open |
| [F221](clusters/F221.md) | Creatures: unusual effects, mixed timing | 18 | 12 | 6 | 0 | open |
| [F222](clusters/F222.md) | Enchantments: grant abilities | 18 | 12 | 6 | 0 | open |
| [F223](clusters/F223.md) | Artifacts: look at or play cards from the library top | 18 | 13 | 5 | 0 | open |
| [F224](clusters/F224.md) | Creatures: unusual effects, on other triggers | 18 | 14 | 4 | 0 | open |
| [F225](clusters/F225.md) | Creatures: change what things cost, mixed timing | 18 | 10 | 8 | 0 | open |
| [F226](clusters/F226.md) | Equipment that grants abilities | 17 | 11 | 6 | 0 | open |
| [F227](clusters/F227.md) | Spells: Extra turns, phases, combats | 16 | 10 | 6 | 0 | open |
| [F228](clusters/F228.md) | Creatures: grant abilities, mixed timing | 15 | 9 | 6 | 0 | open |
| [F229](clusters/F229.md) | Creatures: drawbacks: sacrifice it unless, sacrifice when, mixed timing | 13 | 9 | 4 | 0 | open |
| F230 | Lands: fetching | 0 | 0 | 0 | 0 | done |
| [F231](clusters/F231.md) | Spells: Put cards from hand onto the battlefield | 12 | 7 | 5 | 0 | open |
| [F232](clusters/F232.md) | Creatures: destroy or exile one target, mixed timing | 12 | 5 | 7 | 0 | open |
| [F233](clusters/F233.md) | Spells: Animate or change types and colours | 10 | 8 | 2 | 0 | open |
| [F234](clusters/F234.md) | Spells: Doubling and replacement effects | 9 | 6 | 3 | 0 | open |
| [F235](clusters/F235.md) | Spells: Change what things cost | 9 | 7 | 2 | 0 | open |
| F236 | Creatures: pump one creature, mixed timing | 0 | 0 | 0 | 0 | done |
| [F237](clusters/F237.md) | Spells: Regenerate | 8 | 7 | 1 | 0 | open |
