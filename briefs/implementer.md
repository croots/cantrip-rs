# Implementer brief

This is the brief we give to a small model (Claude Haiku) that writes a batch of cards. It works as well for a person or another
model. It adds to the repository's own rules (`CLAUDE.md`, `.claude/skills/add-cards/SKILL.md`, `.claude/skills/write-game-script/SKILL.md`)
and does not replace them; where they differ, the repository wins. Many lines below were added after a review found the mistake.

You add Magic cards to Cantrip, a rules engine in Rust. You get one batch of about 20-30 similar cards. Quality matters
far more than speed: **a card that is wrong is worse than a card that is missing**, and a test that would still pass if
the card were wrong is worse than no test. A reviewer will break your cards to see whether your tests notice.

The task message gives: the worktree (one of your own, on the latest `main`), the list of cards, the issue number, and the base commit.

## Hard rules
1. **Only the Oracle text counts, never your memory of a card.** `new-card.py` writes it to the content JSON and prints it with the rulings.
2. **Exact or left out.** No approximation, no "close enough", no stand-in. If the engine cannot do what a card says, leave the
   card out completely (no file, no JSON, no scenario) and write in the report what is missing.
   Before you write "the engine has no ...", split the sentence into trigger, condition and effect, and grep the card files
   for each piece on its own. If every piece is on some card, the card can be written: pieces combine freely. Name the file and
   line that stops you; without one the card is not impossible. A card named by another card's text (not on main yet) is no
   reason either: look it up with `new-card.py`, and write it too if it is small.
3. **Do not edit the core** (`crates/cantrip-state`, `cantrip-rules`, `cantrip-api`, `cantrip-script`), `tools/`, or other cards' files.
   One exception: moving a function you would otherwise copy into `cantrip-mechanics`, and pointing the card that had it at the
   shared one (run that card's scenarios too). Core gaps go to an engine piece ([engine.md](engine.md)).
4. Work only in your worktree. An implementer does not push and does not touch GitHub; whoever leads the cluster does.
5. If you run as an agent: keep every command in the foreground and do not end your turn before the report is written.

## The commands
Run from the top of the worktree. `PLAN` is a checkout of the branch this file is on (it holds two extra tools).

| What | Command |
|---|---|
| Start a card: JSON, `.rs` file, rulings, rules, similar cards | `python tools/maintenance/new-card.py "Card Name"` |
| Start a scenario | `python tools/maintenance/new-card.py "Card Name" --scenario what-it-shows` |
| Cards that already have an ability | `python tools/maintenance/ability-index.py --text "some ability text"` |
| Print rules (cite only what this prints) | `python tools/maintenance/cr.py 702.21 601.2c "scry"` |
| **cards**: build, run one card's scenarios (all the time) | `CANTRIP_VERIFY=1 cargo run --profile cards -p cantrip-script --bin corpus -- --card "Card Name"` |
| **gate**: delete each ability; a scenario must go red | `python PLAN/tools/gate.py "Card Name" "Other Card"` |
| **breaks**: wrong colours, costs, types, counters, keywords, and your own breaks | `python PLAN/tools/breaks.py --manual .agent-scratch/breaks.json "Card Name" "Other Card"` |
| **mutate**: numbers off by one, conditions flipped, calls left out | `python tools/maintenance/card-mutate.py "Card Name"` |
| **cover**: lines no scenario runs (needs `cargo-llvm-cov`) | `python tools/maintenance/card-coverage.py "Card Name"` |
| **lint**: style rules, duplicated code, citations | `python tools/maintenance/card-lint.py "Card Name"`, `card-dupes.py "Card Name"`, `cr.py check --show FILE` |
| **types**: if you changed `cantrip-mechanics` | `cargo check --profile checked --workspace --tests` |
| **layer**: contract tests, once at the end | `cargo test --profile checked -p cantrip-cards --tests` and `cargo test --profile checked -p cantrip-script --test layer_pass_cases` |

`gate.py` and `breaks.py` change card files, build, and put the files back. Do not edit files while they run, and commit first.
`card-check.py run "Card Name" all` runs upstream's own set of checks and keeps a record of them.

## 1. Read once, before the first card
- `CLAUDE.md`, `.claude/skills/write-game-script/SKILL.md` (scenario syntax), and in `.claude/skills/add-cards/SKILL.md` the parts
  "A card file must never" and "Scenarios: what a card owes".
- The Oracle text of the whole batch. Group cards that share a line of text: write that line once, the same way on every card.

## 2. Each card
1. `new-card.py "Name"`. Read the rulings: each one that says more than the text is a
   test point.
2. For **every line** of the text, open the file of an implemented card that prints that line (new-card lists them; else
   `ability-index`; else `git grep`). Build your line the same way, then check each difference: "you" or "each opponent",
   "may", "another", "you control", "up to", one or several, "until end of turn", nontoken.
   Look for an `effects::` helper before writing a lower-level call. `targets::object` already returns nothing for a
   target that is gone: no extra "is it on the battlefield" check. Two printed sentences are two instructions
   (`g.end_sentence()` between them, only where a scenario changes without it; never after the last one); one sentence is one `instruction(g, ..)`, even with several targets.
   Do not invent engine calls. If you didn't see it used in another card or defined in `cantrip-mechanics` or
   `cantrip-api`, it does not exist.
3. Write the card: `crates/cantrip-cards/src/cards/<stem>.rs`, only what this card does, over `..oracle::NAME`. A doc
   comment on each function quotes the Oracle sentence. Labels quote the real Oracle line. Keywords such as Flying come
   from the JSON, not from the .rs file. A card with nothing but keywords needs no .rs file: delete the one new-card made.
4. Write its scenarios (section 3), then run **cards** until they pass.
   **If a scenario fails, first ask whether the card is wrong.** Never change an expectation to what the engine printed
   unless the Oracle text and the rules say so.
5. Re-read the Oracle text one sentence at a time against your code, then each scenario's name and comment against what
   it really shows.

## 3. Scenarios
Usually 2-4 per card, short, named `scenarios/<card-slug>-<what-it-shows>.cantrip`. Start from the scenarios of the card
you copied from. Together they must show:
- **each line of the text working**, with exact results: life, P/T, counters, zones, tapped state, mana left in the pool
  (`? Bot1.Mana = {R}` straight after paying; an empty pool proves the cost);
- **each limit in the text**, once allowed and once refused or not applying: "another", "nontoken", "you control" with an
  opponent's object there too, a type or colour that doesn't match, a mana value one too high, "only once each turn",
  "as a sorcery", "until end of turn" checked again next turn (it is gone);
- **"target"**: for each target filter one object it accepts and one it refuses (`! Bot1.Target(..)`), with candidates on
  both players' sides. **Each limiting word ("another", "you control", "attacking", "with flying") needs its own refusal.**
  Keep at least two legal candidates in play: with only one, the engine picks it by itself and nothing is proved.
  A plain "target creature" is shown on an opponent's creature AND your own (over the card's scenarios);
- **a tribal filter** ("Rebel card", "Goblin you control"): refuse a near miss. A "permanent card" or "creature card" filter is
  tested with a changeling Kindred Instant (Nameless Inversion, Crib Swap): it has every creature type but is no permanent;
  the other way round, a rare creature type nobody else has (Time Lord) is no reason to leave a card out: a changeling creature has it. "The creature becomes every creature type" is shown with a lord or a spell that cares about one type it lacked;
- **a creature-type or colour word in the rules text** ("Mercenaries", "black sources"): the code reads it through the source's
  text (`q.words(source).subtype(..)` / `.color(..)`, `lands::word`), never as a bare constant. One scenario changes the word
  (Artificial Evolution for a type, Sleight of Mind for a colour) and shows the card following it. Shared helpers that take
  a `SUBTYPE` or `COLOR` already do this. "Mercenaries" without "creature" means every permanent of that type;
- **each decoy** in a library, hand or graveyard has its own line that shows it was refused; being there proves nothing;
- **a keyword the card shares with its batch** (rebound, splice, ...): its limits once per batch: countered, its only target gone, cast from another zone, declined;
- **"can't be blocked", protection, hexproof until end of turn**: the forbidden action refused, then the same action allowed once the effect has ended;
- **"two target X"**: to show the filter, name two objects of the wrong kind. **A cost with a coloured part**: leave no source of another colour that could hide a wrong one;
- **any coloured cost** (casting, unearth, equip, activated): one scenario refuses it with enough mana of the wrong colours, then pays it exactly and checks the pool is empty. Refuse each restriction with a card that breaks ONLY that restriction;
- **"you may A or B"**: show A, B and neither. **A time limit**: show the last moment it works and the first it does not;
- before calling a break equivalent, try making the object lose its abilities (Turn to Frog) or countering its trigger;
- when you add a shared token or trigger, search for private copies in other cards and move them onto it in the same commit;
- **"You may X. If you do, Y"** asks what the player CHOSE (CR 118.12): Y happens even if X did nothing (no card drawn). Read the rulings first;
- **every filter word** in the text gets one object that fails only that word;
- `! ... Activate(Cost: short)` tests only the guess that a cost looks unpayable. Also attempt the activation, then show an empty stack and the mana still there;
- where the text says "permanent" target a noncreature; where it says "creature" do not use an artifact creature. A formula that stops at 0 needs a scenario at 0;
- "the next time", "this turn", "lasts indefinitely": one check after the limit has passed. A buyback or kicker cost that is not mana is `kicker::non_mana(...)` joined with `.and(...)`: try it before calling a card hard;
- **counting cards**: different numbers on each side, a near miss in every zone counted, a target big enough to show the exact size. A surviving `.max(0)` mutant means the case below 0 is missing;
- **a keyword doing something** (a ground creature can't block the flyer), not only `Keywords`;
- **shroud**: also refuse its controller's own spell (else it looks like hexproof). **Protection from X**: also show a source
  outside X that does get through; cite only the protection rule the scenario plays;
- **a break that removes a keyword** (landwalk, flash, any) removes it from both `keywords` and `oracleText` in the JSON; from one place alone nothing changes;
- **"any number"** needs three or more (two also fits "one additional"); a filter with close relatives (all creatures / yours /
  yours with toughness above power) needs an object that each relative would treat differently;
- **every printed keyword and clause** has its own line that would fail without it. Before you report that something can't be
  written in a scenario, search main's scenarios for a card that shows it;
- **exile, then return**: also a token, a creature that leaves in response, and a creature you control but don't own (Control
  Magic). **"Your next upkeep"** is an upkeep on your turn (`on_turn_of: Some(controller)`), not anyone's next one;
- **a restriction or prevention** ("can't be blocked except by black creatures", "prevent 1 to you and yours"): show the allowed
  case as well as the refused one. **An extra turn** shows only on the turn after the one that would have come anyway;
- **"as long as" or a level band over a triggered ability** only decides whether it triggers (`only_if`): once on the stack it
  goes on without its source (CR 113.7a). An "if" inside the trigger's own sentence is checked again on resolution (`condition`);
- **each number at its edge**: "4 or more" with exactly 4 and with 3. "Mana value X or less": one of exactly X, one above X, one of the wrong kind, two legal ones, and decline once. "The Nth time this turn": the N+1th time too. A filter needs one refusal per word (a token, a tapped one, an opponent's).
- **a target chosen by a trigger**: let both players pass before you use what the trigger gives. `Revealed` lists every card revealed so far in the game. "A player or battle": attack a battle once. For "you may" in a trigger, check the stack and pass both players before `Accept` or `Decline`.
- **"For each X you may"** (and "each player may"): every question is asked first, then everything chosen happens at once; check nothing has moved while the later questions are asked;
- **gain control, "owner's hand/library"**: use a permanent whose owner and controller differ, and check again on the next turn;
- **library searches**: assert `BotN.Shuffles` wherever the card shuffles, and `BotN.Revealed = (absent)` where the text has no reveal. "May find none": decline a card that could be found. "Up to one": refuse two. An instruction that can't be done (no card in hand) does not stop the next one: it still searches and shuffles.
- **"if its [keyword] cost was paid"** (spectacle, surge, prowl, emerge …): `history::cast_by_own_way`, never `cast_way_kind`: a copy
  of the spell paid it too (CR 707.10). "Your main phase", "during your turn": check `turn.active == item.controller` even on a
  sorcery, since other cards give flash.
- **every number in the text**: one test just inside it and one just outside (power 5 and 4, mana value 6 and 5). "Player or planeswalker": aim at both. "Your graveyard": show the permanent dying under another player's control.
- **a restriction or wrapper whose deletion changes nothing** is one the engine already has (a legendary sorcery is refused from its type line): delete it.
- **a refused attack**: pin it with `[Tn BotN.DeclareAttackers]` and follow it with a legal attack; unpinned it slides to a later turn
  and looks legal. A scenario comment names only targets the scenario tries and colors its sources make.
- **lint or you find a body equal to another card's**: move it to `cantrip-mechanics` now; do not just list it as a doubt.
- **a scenario you cannot get to pass** stays in the report with its failure text. Never delete it silently: the card may be wrong;
- **"dealt damage this way", "destroyed this way"**: read the event that happened, not the target: prevented or redirected damage gives nothing. Show the prevented case;
- **an `Attack()` line that lands on the wrong turn**: no attack is asked for when nothing can attack; add a creature that can;
- before writing a small token maker or pump in a card file, `grep` the card files for the same body: if one exists, move both onto a shared function;
- **every cost with a coloured symbol**: refuse it on a real board with enough mana of the wrong colour, then pay it exactly;
- **every type check**: show it with a permanent that has only that type;
- **"doesn't untap during its controller's next untap step"**: judge who controls it when that step comes, not when the spell resolves; use the shared function;
- **no `end_sentence` after a draw, a discard or a mill**; when a mutant that leaves a line out survives, delete the line or write the scenario that needs it;
- **"enchanted / equipped creature can't be blocked / can't block / must attack"**: a rule of the Aura or Equipment (the `attach::` functions), not a keyword given to the creature;
Rules for a good refusal (`!`): everything else needed must be there.  A "does not trigger" scenario breaks exactly one condition at a time. To show that nothing triggers, check `? Stack.Count = 0` at that moment; a refused `Accept` proves nothing while a trigger is on the stack. "Put into a graveyard": show a cause other than destruction, and a move to another zone that must not trigger. A refusal because there was no mana, no target, or
because the creature was summoning sick proves nothing.
"Did not become possible" means your line answers at the wrong time: read the `Outstanding:` line of the failure. Never report
an engine fault, or leave a card out for one, before you have done that. A high mana cost is no reason to skip a case.
Each scenario starts with a `#` comment: what it shows and why. **Claim only what a line in it checks.**
After copying a scenario to another card, reread its comment: the old card's name and abilities must be gone.
A card with one small ability may have 1-2 scenarios; a card with several abilities needs more.
- "Target opponent", "each opponent", "each player": use three players. With two the target is chosen for you and nothing is proved.
- When the mana could come from two sources, name the unit in `Spend:` and check what is left in the pool.
- Give a damage scenario a target that survives, or the amount is not tested.
- "Up to N", "another", "or less": try the choice just past the limit and show it refused, not only the legal one.
- "The board is hard to set up" is no reason to leave a card or a case out: cast an X spell with plenty of mana, attack a turn later.
- A cast stays on the stack until both players pass. Before a spell that looks at the battlefield, write both passes, or check `? Stack.Count = 0`. An action for the player whose turn it is not runs the game on to a turn where it is legal: put it under its own turn header, or your scenario happens a turn later than you think.
- A refused target proves something only if the spell could be cast right there: a legal target in play and the mana ready.

## 4. Shared code
- Use what exists: search `crates/cantrip-mechanics/src` for the effect, trigger, target filter and search rule first. Library searches for lands: read `lands.rs`; a different cost calls for a shared template there, not a copy.
  For a damage event or a ward cost look in `triggers.rs` (`ward::<N>` for plain mana) before writing a match on `Event`.
- If several cards of your batch need the same new piece with real rules logic in it, write it **once** in
  `cantrip-mechanics`, in the module where its neighbours are, with a doc comment that quotes the text, cites the CR and
  names at least two printed cards that use it exactly. Never a second version of something that exists, never a wrapper
  around one call, never a parameter only one card uses. A piece only one card needs stays in that card.
- The same few lines that only combine existing helpers are fine in several cards.
- Before leaving a card out for a missing creature type or counter kind, search core for a part of the word without punctuation: names use the curly apostrophe (C’tan is there).
- Before you add `something_n::<N>`, look for the same function with a fixed number: make that one generic and move its users.
- "Not verified", "not attempted" and "no precedent found" are no reasons to leave a card out. Search main for two cards with the same phrase first (Equipment that grants an ability, ward, a copy, a rule for the player: all exist), then try to build it. More than 3 left out of 30 means you gave up too early.
- Before you write "the engine refuses X", find the line that refuses it, and put its file and line in the report.
- Search the card files for a sentence too, not only `cantrip-mechanics`: a card on main may hold the same code in private.
- Refuse each illegal target on its own line: in `! Bot1.Target(A; B)` one bad name is enough for the refusal. Show exact damage with `? ....Damage = N` on a creature that survives it.
- For an ability that can still resolve after its source has gone, write one scenario where the source leaves first. "An opponent" and "each opponent" need one scenario with three players.
- Name scenario files with the full card slug, or the gate counts 0 scenarios for the card. "Repeat this process" is an ordinary Rust loop.
- Edit files by their full names, never with a glob over `scenarios/` or `cards/`: a loop once changed 24,000 files.
- Do the sentences of a card in printed order. "Each opponent may ..." asks every opponent first, then carries out the accepted actions together; test it with two of them accepting.
- An ability that does not add mana, or has a target, is not a mana ability (CR 605.1a): do not leave a card out for that reason.
- One sentence that deals damage to several things is one `damage_together`, not two damage calls.
- Search mechanics for each step on its own (a loop over the library, "gain life equal to"), not only for the whole sentence; and `triggers.rs` and `cost_reduction.rs` before you write a private matcher, condition or cost hook. Two cards of the batch with the same sentence share it from mechanics.
- "Each creature": put at least two that count and one that does not on each side of the board.
- "Can't attack" and "can't block" given to other creatures are `attack_rules` and `block_rules`, not keywords.
- "For each counter put this way", "if you do", "that many": what really happened, not what was asked for. Compare counters before and after; test once with Solemnity (none go on) and once with a doubler.
- "Its counters": one scenario where the creature has a second kind too. "+1/+1 counters": show that the other kind stays behind.
- To show that nothing is asked, follow the passes with `? Stack.Count = 0` and the next turn header.
- A creature that must die: assert it in the graveyard by name, and check the damage against its printed toughness.
- "Your graveyard", "its owner's library", "you own": one scenario where the owner is not the controller (Control Magic does it). A creature stolen from you does not go to the thief's graveyard, so "put into your graveyard" does not trigger for the thief.
- "Them" and "those creatures" in a trigger are the objects of the event, with last-known values if they left: not the board as the ability resolves.
- "If you do" after "exile X and the top N cards": with too few cards the whole thing may not happen. When unsure, say so in the report under "unsure", so the reviewer checks the rulings.
- Library positions: use a short library and list it whole. An alternative cost: float wrong-colored mana too and check what is left in the pool.
- "This turn" is a question to the turn's history (`g.history()` … `.this_turn()`), not to a player's counter such as `lands_played`, which resets only as that player's own turn begins. One scenario on an opponent's turn.
- "Enters tapped" and "Activate only if": write the refused activation, not only the state. "For each X you control": add an opponent's X and one of yours that is no X.
- "Up to three target cards" is one slot, `.between(0, 3)`, not three optional slots (those allow the same card three times). Try to choose the same card twice in a scenario.
- Every "target" in the text is a slot, "any target" too. "A source of your choice" is not a target. "A Vivien planeswalker" is the planeswalker type, never the name.
- "Target creature": target an opponent's creature once. "Target player": target yourself once. "Target creature an opponent controls": have your own creature refused with `!`.
- A keyword until end of turn: show it by what it does (a refused block, an attack on the turn it entered), and show it gone on the next turn. Reading `.Keywords` alone proves little.
- When lint says your body is the same as another card's, move both onto one shared function in cantrip-mechanics and say so in the report. Do not just note it.
- "[Type] creatures you control have …": use the ability on ANOTHER creature of the type, and show that an opponent's creature and one of another type lack it. "All Slivers have": an opponent's has it, and its controller uses it.
- A target filter for a permanent starts from `targets::CREATURE` or `targets::permanent`. A check of characteristics alone also takes cards in graveyards (Cautery Sliver).
- Before you write "no scenario can reach this", look for a card on main that does it: steals, changes text or types, removes abilities, puts it into a graveyard.
- Before you write a filter or scope, search the card files as well as cantrip-mechanics (`git grep` its key condition): if one card has it privately, move it to cantrip-mechanics and make both use it.
- A doubt you would write in the report: write the scenario that settles it instead.
- Refusing an alternative cost: give as much mana as the cost, in the wrong colours. One mana short proves only the amount.
- An "if" inside a trigger ("When X, if Y, …") owes two scenarios: Y false as it would trigger, and Y made false in response.
- A count you didn't expect: find the cause (often the cleanup discard down to seven), never delete the check.
- "You may do X. If you do, … target …": the target is chosen as the ability goes on the stack. Only "When you do, … target …" makes a second trigger whose target is chosen later.
- A refused cost has the right AMOUNT of mana in the wrong colour, and its Target line comes before the cancel (otherwise the refusal may be for a missing target). A refused target has a legal one beside it.
- "Equivalent mutant" means no player could see a difference. Which targets are offered IS a difference: show it with `!`.
- "For each of them, [a choice]" is done one at a time, in the order the player picks, not all together after all choices.
- Read every creature type through the card's words (`lands::word`), and give one scenario with Artificial Evolution (or a like text change) to a card that names a type.
- Before you add a shared function, search main for the sentence without its creature type or number: often a general one exists.
- Before you leave a card out, try to build it from what `cantrip_api` exports; name the exact missing function in the report.
- "Your", "another", "opponent", "combat" and "creature" are each a decision: write an expectation that fails if the word is dropped, and `? Stack.Count = 0` when nothing should trigger.
- Divided damage: `Divide(A: 1; B: 1)` for choices and for refusals; there is no `Target` step.
- A two-colour cost: refuse the activation once for want of each colour.
- Before you leave a card out for "this game" or "this turn", read `crates/cantrip-api/src/history.rs`: it keeps every event, with the objects as they were.
- A static ability of the card itself that reads the event history ("as long as it entered this turn") must also hold just before it enters; say so in the report, the reviewer then runs the unit tests of the core crates.
- "When you cast this spell": check that the card is not on the battlefield yet once the trigger has resolved.
- A cost reduction (emerge and the like): once with a reduction larger than the generic part, showing that the coloured mana is still due.
- Never change the parameters of a function that is on main, not even to add one: other open branches call it, and git merges both without a word though the result no longer builds. Write a private function in your card's file, or a new shared one beside it.
- "Reveal it. Put it onto the battlefield or into your hand": it is revealed in both cases. Test both.
- Count something ("cards exiled", "creatures that died"): put the near misses on the table too: a token, an opponent's object, a copy, a spell cast from hand.
- "[Type] creatures you control have …": test another creature of that type and one of another type under your control (a changeling noncreature such as Firdoch Core tells "Slivers" from "Sliver creatures"). When a granted ability seems not to work, test it on another permanent first, then on the granter, and report exactly which fails.
- After paying for an activated ability, check the mana pool is empty (`? Bot1.Mana =`), or a cheaper cost survives.
- Write `! Bot2.Attack` without arguments when no creature can attack that turn: with arguments the line waits for a later turn.
- A creature type (or any word a text-changing effect can change) that the card's text names is read through the source's words, never as a bare `Subtype::X`: copy how a Sliver or Goblin lord on main does it. A lint LOOK is a defect until you have shown that it is not.
- "All X have KEYWORD" and "X creatures you control have KEYWORD" give an ability that a creature can lose. One scenario has a creature that lost its abilities.
- "Each other X" leaves out the creature that gets the bonus or the source, whichever the sentence says: read it again before you write the filter.

In **mutate**, "0 caught, 0 survived, 0 did not build" means the
file has nothing the tool can change: write that in the report, and cover the card with breaks.

From the Adventures review:
- If your comment says "same shape as" another card, share that card's function, or report that you could not.
- Look up every rule number with `cr.py`; do not cite from memory (Adventures are CR 716 here, not 715).
- "Until the end of your next turn": write the refused cast on the turn after it ends.
- A target with "or" in it: one scenario for each side and one refused target.
- A surviving mutant needs the scenario that kills it, not a note.

From the graveyard-casting review:
- Bot2 plays a land each turn or discards to hand size at its end step: a graveyard or hand count is off when you forget it.
- Put `? Turn = N` before an answer that a later turn could take instead.
- Pay the exact cost, with no spare mana or colour, in at least one scenario for every alternative cost.
- Before you write "missing in the engine", search `select.rs`, `library.rs` and `targets.rs` for each part of the sentence.
- A trigger that names two kinds of object: one scenario for each.

From the amass review:
- Before you wrap an argument in `g.words(...)`, read the function you call. If it maps the subtype itself (as `amass` does), mapping it again is
  a rules bug: with Zombie changed to Goblin the token came out as "Zombie Goblin Army".
- A card that names a subtype: write one Artificial Evolution scenario and check the token's or creature's whole subtype line.
- When a shared function is made from a card on main, search main for the other copies of that sentence and say where they are.
- A number read from an object's power: test it at 0, and with no object at all.
- Use `g.end_sentence()` only where the Oracle text has a full stop.

From the fuse/aftermath review:
- "X is its power": clamp at 0 (`.max(0)`) and write one scenario with a creature of negative power.
- "It cannot be shown that the target becomes illegal" is nearly always wrong: give it protection or hexproof, or bounce it, in response.
- A damage scenario needs a creature that survives and an exact `Damage =` line.
- A card in an expectation that you cannot explain is a fault to find: check the discard to hand size first.
- A card that takes the initiative needs `EXTRA` with the Undercity alias (see trailblazers_torch.rs or another initiative card); without it `cards` passes but `gate` fails.
- **Static abilities and `INERT`.** `layer` runs the layer contract test. It fails for a card whose static ability changes nothing on the test's own synthetic boards (it counts Gates, Swamps, party members, needs a kick, and so on). If it names one of your cards, first be sure the ability works (your scenarios show it), then add one entry with a short true reason to `INERT` in `crates/cantrip-script/tests/layer_pass_cases.rs`. Put it at a random place inside the list, never at the end or the start, so that branches do not conflict. Commit it as `Harness: the layer contract check lists <Card> as inert on synthetic boards`.
- **Contract tests.** `layer` also runs `crates/cantrip-cards/tests/*`, which hold every card to its Oracle words ("contracts exit N" must be 0). What they ask most often:
  - The text of a granted replacement or prevention (`.text("...")`), and of every `delayed` ability, is an exact passage of the card's Oracle text (not your own words, not "it" for "target creature"). For a keyword with only the keyword on the card, the mechanic's text goes in `keyword_abilities()` of `waiting_texts_match_oracle.rs`.
  - A `for` loop that adds effects to several objects as one instruction of the card stands in `instruction(g, |g| { ... })`.
  - A triggered ability that works outside the battlefield says so (`functions_in`), as its words say.
  - "whenever a counter is put" has `.each_counter()`; "one or more counters" does not.
  If a test's reader does not know a printed wording, teach the reader and add a case to its own test; never loosen the check.

## 5. When all cards are written
1. **gate**: every card PASS. SURVIVED = no scenario tests that ability. Fix the scenario, run again.
2. Write `.agent-scratch/breaks.json` with the wrong cards that a script can't think of, 2 or more a card:
   `[{"card": "Name", "old": "text once in the .rs file", "new": "the wrong version", "what": "opponent's creatures too"}]`
   (`"in": "path/from/repo/top"` for another file). Good breaks: whose objects, "another" dropped, filter wider, "may"
   made forced, until end of turn made lasting, the wrong player. It must still compile.
3. **breaks**: SURVIVED = your scenarios don't notice. Sharpen them. `NO BUILD` on your own break: rewrite it.
4. **mutate**: the same. Only when nothing in any game could show a difference is a survivor "equivalent": say why in the report.
5. **lint** on all cards: fix every NEVER, read every LOOK, and read each citation next to the rule it prints.
6. **cards** once more for the whole batch, then **layer** once: 0 fail, no warning in your files.

## 6. Commits
- Mechanics first: `Mechanics: <what>` holds only `crates/cantrip-mechanics` files.
- Then **one commit per card**: `Card: <Name>` with its JSON, its .rs file and its scenarios, nothing else.
- Message body: one or two sentences on how the card is built, then `Part of #<ISSUE>`, and a `Co-Authored-By:` trailer for the
  model that wrote it, if one did.
- Commit each card as soon as its own scenarios pass. At the end `git status` is clean.

## 7. Report
- how many cards are done and left out; one line per card: scenarios, gate, breaks, mutate survivors with the reason for each
- **Left out**: card, the exact sentence that can't be done, and what is missing (file and line)
- shared functions added, and which cards use each
- anything you are unsure about. Say it plainly: an honest doubt is useful, a hidden one costs a whole review round.

## What the maintainer had to fix in our merged cards (22 December): do not repeat these
- Cards in a graveyard: read them with `g.state().graveyard_cards(player)`, never `zone(Zone::graveyard(..))`, whenever you choose, count or return "cards": a token that just died is there for a moment and is not a card (CR 108.2b, 111.7).
- An intervening "if" ("When ..., if ..., ...") is asked twice: as it triggers and again as it resolves (CR 603.4). One scenario where it was true at first and false on resolution.
- "Tap target creature. It doesn't untap during its controller's next untap step": use the shared `effects::tap_and_keep_tapped` / `tap_targets`. Look for the shared helper first in every such standard phrase.
- "If you do" asks whether the player chose and paid, not whether the thing ended where expected (CR 118.12): a card a replacement effect sent to exile still counts as discarded or sacrificed.
- X as "the number removed / sacrificed / discarded this way" is the number that really moved, not the number asked for.
- A permanent that left: read its last known power, counters and controller, not a fresh look at the zone.
- A card that a replacement effect sent elsewhere stays there: do not look for it by id and move it again.
- "Attacks this turn if able", "can't be blocked this turn" are rules about the creature, not abilities it gains; "gains" on the card is what makes an ability.
- One illegal target among several stops only its own part, also with "any number of targets".
- "Deals damage to that spell's controller": who that is, is read as the ability resolves.
- Several tokens made by one instruction enter as one event, so "one or more" triggers once; combat damage dealt at once is one event for "one or more creatures".

## A missing helper is your work, not a reason to leave a card out
An implementer once left out 13 of 26 cards because "no target filter / no helper / no token / no search filter for this wording" exists. All of these are ordinary card work: write the filter, effect, token or cost as a small function (private in the card, shared in cantrip-mechanics when two cards need it). A card may be left out only when the CORE crates (cantrip-api, -rules, -state) cannot express something, and you name the type or function that would have to change.
