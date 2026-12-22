# Engine brief: one missing piece, plus the cards that wait on it

For the cards marked "engine first", and for a gap that a batch runs into. This is work for a strong model or an experienced person. Read
[reviewer.md](reviewer.md) and [implementer.md](implementer.md) first; unlike an implementer you may change the core crates.

1. Search main for the piece first, and for a partial version of it. Extend what is there; no second path for one rule.
2. The change is as small as the rule allows and correct for every card, not only yours. Read the CR sections (`cr.py`), quote them in
   the doc comments, and think of the AI, the legal-action offer, the auto-payer ("can this be paid"), cost reductions, copies, and
   undo/replay, wherever your piece touches them.
3. Unit tests for the engine change where its neighbours have them, and scenarios that fail before it. Run them:
   `cargo test --profile checked -p cantrip-api -p cantrip-state -p cantrip-rules -p cantrip-mechanics --lib` and
   `cargo test --profile checked -p cantrip-host -p cantrip-ai -p cantrip-api`. (A test board starts with `turn_began` =
   `controlled_since` = 0, which reads as summoning sick: set `turn_began = 1`.)
4. A wire shape changes only if it must: then bump the protocol once, update `docs/host-protocol.md`, the wire-shape tests and the client,
   and say so at the top of the pull request. Prefer a design that needs none.
5. Commits: `Engine: <piece>` first (each builds alone), then `Mechanics:`, then one `Card: Name` per card, each `Part of #<ISSUE>`.
6. Look for cards on main that worked around the missing piece, and move them over.
7. A card that needs another, larger piece: leave it out and name the piece. Don't stall the rest.
8. The pull request also has `## Engine`: what, why, which CR rules, and how it is one path.
9. Never change the parameters of a function that is on main.

What works well: write the mechanic and the hardest 5-10 cards first, then leave the rest of the cluster to an implementer on the same
branch, with a short note on how the new helper is used.
