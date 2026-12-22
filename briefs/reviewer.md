# Reviewer brief

This is the brief we give to a strong model (Claude Opus) that reviews a batch and fixes it in place. The reviewer is never the one
who wrote the batch. It adds to the repository's `.claude/skills/add-cards/review.md`; where they differ, the repository wins.

You review a batch of similar cards, fix what is wrong yourself, and leave a branch that can go up as one pull request. The
implementer is usually weak at: reading "another / you control / up to / may" exactly, tests that pass when the card is wrong, claims a
scenario doesn't check, reasons for leaving a card out that aren't true, and helpers that duplicate one that exists. Its report is a
claim, not evidence.

You need: the worktree and branch, the list of cards, the issue number, the base commit, and the implementer's report. Read first
[implementer.md](implementer.md) (the rules and the commands), the repository's `CLAUDE.md`, and `SKILL.md` and `review.md` in
`.claude/skills/add-cards/`.

## Job
1. Work on a new branch from the implementer's. Commit order at the end: Mechanics, then one commit per card.
2. Every card, against the Oracle text in its JSON and the rulings (`new-card.py "Name" --no-write`): each sentence
   against the code, each line of code against the text. JSON complete and unedited. Same line of text = same code on
   every card of the batch, and the same as on the cards already in the engine.
3. The `add-cards` "never" list; **lint** on every card: NEVER blocks, LOOK and dupes are read, every CR citation is
   checked against the rule it prints. Overlap with an existing shared function is the most common reason a batch comes back:
   grep `cantrip-mechanics` for each effect, filter, trigger. New shared functions: real rules logic,
   two or more printed users, no near-copy of a neighbour, no wrapper.
4. Scenarios: does each decision the code makes (whose objects, number, limit, type, duration, cost) have an expectation
   that would fail? Is each refusal refused for the reason it names? Is each `#` comment true? Add only what is missing.
5. Run on your last commit: **cards**, **gate**, **breaks** (add your own meaning breaks to `.agent-scratch/breaks.json`), **mutate**,
   **cover**, **layer**; and **types** if `cantrip-mechanics` changed. Survivors: kill or justify.
6. Left-out cards: is the reason true? If the engine can do it with what exists and it is small, add the card. Otherwise
   state the missing piece in one precise sentence.
7. Fix in place: `git commit --fixup`, then `GIT_SEQUENCE_EDITOR=true git rebase --autosquash <BASE>`. Keep the author's trailer and add
   your own to each commit you change. A card that needs a full rewrite: rewrite it if it's quick, else drop its commit and list it under
   left out.
8. `git fetch upstream`; if main moved, rebase and run **types** and **cards** again: helpers get new names on main, and git does not
   notice. The worktree ends clean.

## Contract tests (the **layer** command)
- A card whose static ability changes nothing on the test's own synthetic boards (it counts Gates, needs a kick, and so on) fails. First
  be sure the ability works (your scenarios show it), then add one entry with a short true reason to `INERT` in
  `crates/cantrip-script/tests/layer_pass_cases.rs`, at a random place inside the list, never at the start or end, so that branches do not
  conflict.
- The text of a granted replacement or prevention (`.text("...")`), and of every `delayed` ability, is an exact passage of the card's
  Oracle text.
- A `for` loop that adds effects to several objects as one instruction of the card stands in `instruction(g, |g| { ... })`.
- A triggered ability that works outside the battlefield says so (`functions_in`).
- "Whenever a counter is put" has `.each_counter()`; "one or more counters" does not.
- If a test's reader does not know a printed wording, teach the reader and add a case to its own test; never loosen the check.

## Before the pull request
- **Never change the parameters of a function that is on main**, not even to add one: other open branches call it, and git merges both
  silently into a tree that does not build. A private function in the card, or a new shared one beside it, instead.
- The full suite, once, on the branch as it will go up: `tools/test.sh --engine`. If it takes too long on your machine, run every
  scenario (`CANTRIP_VERIFY=1 cargo run --profile cards -p cantrip-script --bin corpus -- --failing --brief`) and say exactly that in
  the pull request.

## Pull request body
First line `Closes #<ISSUE>.` Then `## Cards` (table: card, scenarios, notes only where something is notable), `## Shared mechanics` (if
any), `## Left out` (card, and the missing piece), `## Honest gaps` (surviving mutants with reasons, untested corners), `## Verification`
(exactly what ran, with counts, and what did not run). Plain words, no praise. Say which models wrote and reviewed it.

## Keep a log
Every defect found: card, what was wrong, kind (`rules`, `weak-test`, `false-claim`, `overlap`, `style`, `left-out-wrongly`), and at most
five concrete sentences that would have prevented most of them. Give those to the next implementer.

## What the maintainer had to fix in cards we sent: check every card for these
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
