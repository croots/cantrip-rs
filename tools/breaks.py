"""breaks.py [--repo DIR] [--jobs N] [--manual FILE.json] CARD...
Breaks of meaning, many cards per build. For each card, one break at a time, its own scenarios must go red.
Automatic: every colour of mana in a cost string, every generic amount +1, Color::, Subtype::, CardType::, CounterKind::
swapped for another, each keyword of the content JSON removed. Manual: [{"card","in"(optional),"old","new","what"}].
Break i of every card is made in the same build; a build that fails is split until the culprit is alone.
"""
import sys, os, re, json, subprocess, argparse, importlib.util, unicodedata
ap = argparse.ArgumentParser(); ap.add_argument("--repo", default=os.getcwd()); ap.add_argument("--jobs", default="4")
ap.add_argument("--manual"); ap.add_argument("cards", nargs="+"); a = ap.parse_args()
R = os.path.abspath(a.repo); CD = R + "/crates/cantrip-cards/src/cards/"; CJ = R + "/content/mtg/cards/"
sys.path.insert(0, R + "/tools/maintenance")
sp = importlib.util.spec_from_file_location("card_mutate", R + "/tools/maintenance/card-mutate.py")
cm = importlib.util.module_from_spec(sp); sp.loader.exec_module(cm)
stem = cm.new_card.file_stem
def rd(p): return open(p, encoding="utf-8").read()
def wr(p, t): open(p, "w", encoding="utf-8", newline="\n").write(t)
EXE = ".exe" if os.name == "nt" else ""
NEXTC = dict(zip("WUBRG", "UBRGW"))
COL = ["White", "Blue", "Black", "Red", "Green"]
def swap(kind, v):
    if kind == "Color": return COL[(COL.index(v) + 1) % 5] if v in COL else None
    if kind == "Subtype": return "Elf" if v != "Elf" else "Goblin"
    if kind == "CardType": return {"Creature": "Artifact", "Artifact": "Enchantment", "Enchantment": "Artifact", "Land": "Creature",
                                   "Instant": "Sorcery", "Sorcery": "Instant", "Planeswalker": "Creature"}.get(v)
    if kind == "CounterKind": return "PlusOne" if v != "PlusOne" else "MinusOne"
def auto(card):
    out = []; p = CD + stem(card) + ".rs"
    if os.path.exists(p):
        src = rd(p); masked = re.sub(r"//[^\n]*", lambda m: " " * len(m[0]), src)
        def add(s, e, rep, what): out.append((p, s, e, rep, f"{what} [line {src.count(chr(10), 0, s) + 1}]"))
        for m in re.finditer(r'\w+!?\s*\(\s*"((?:\{[^}"]+\})+)"', masked):
            s0 = m.start(1); t = m[1]
            c = re.search(r"\{([WUBRG])\}", t)
            if c: add(s0 + c.start(1), s0 + c.end(1), NEXTC[c[1]], f'cost "{t}": {{{c[1]}}} as {{{NEXTC[c[1]]}}}')
            n = re.search(r"\{(\d+)\}", t)
            if n: add(s0 + n.start(1), s0 + n.end(1), str(int(n[1]) + 1), f'cost "{t}": {{{n[1]}}} as {{{int(n[1]) + 1}}}')
        for m in re.finditer(r"\b(Color|Subtype|CardType|CounterKind)::(\w+)", masked):
            if masked[masked.rfind("\n", 0, m.start()) + 1:m.start()].lstrip().startswith("use "): continue
            new = swap(m[1], m[2])
            if new: add(m.start(2), m.end(2), new, f"{m[1]}::{m[2]} as {m[1]}::{new}")
    j = CJ + stem(card).replace("_", "-") + ".json"
    if os.path.exists(j):
        src = rd(j)
        try: kws = json.loads(src).get("keywords") or []
        except ValueError: kws = []
        for k in kws:
            d = json.loads(src); d["keywords"] = [x for x in kws if x != k]
            if not d["keywords"]: del d["keywords"]
            out.append((j, 0, len(src), json.dumps(d, ensure_ascii=False, indent=2) + "\n", f"keyword {k} removed"))
    return out
plan = {c: [] for c in a.cards}
bad = []; skipped = set()
if a.manual and os.path.exists(a.manual):
    for b in json.load(open(a.manual, encoding="utf-8")):
        c = next((c for c in plan if stem(c.split(" // ")[0]) == stem((b.get("card") or "").split(" // ")[0])), None)
        if c is None: skipped.add(b.get("card")); continue
        b["card"] = c
        p = os.path.join(R, b["in"]) if b.get("in") else CD + stem(b["card"]) + ".rs"
        src = rd(p) if os.path.exists(p) else ""
        if src.count(b["old"]) != 1:
            bad.append(f"NOT MADE {b['card']}: {b['what']} (old text found {src.count(b['old'])} times in {os.path.relpath(p, R)})"); continue
        s = src.index(b["old"]); plan[b["card"]].append((p, s, s + len(b["old"]), b["new"], "MANUAL " + b["what"]))
if skipped: print("SKIPPED manual breaks of cards not in this run:", ", ".join(sorted(map(str, skipped))))
for c in plan: plan[c] += auto(c)
# rounds: at most one break a card, no file twice, shared files and JSON apart
rounds = []
own = lambda c: {CD + stem(c) + ".rs", CJ + stem(c).replace("_", "-") + ".json"}
for shared in (False, True):
    todo = {c: [b for b in bs if (b[0] not in own(c)) == shared] for c, bs in plan.items()}
    if shared: rounds += [[(c, b)] for c, bs in todo.items() for b in bs]
    else:
        for js in (False, True):
            t = {c: [b for b in bs if b[0].endswith(".json") == js] for c, bs in todo.items()}
            for i in range(max((len(x) for x in t.values()), default=0)): rounds.append([(c, bs[i]) for c, bs in t.items() if i < len(bs)])
# cards that meet in a scenario are never broken in the same build: the other card's break would answer for this one's
seen = {c: cm.played(c) for c in a.cards}; groups = []
for c in a.cards:
    g = next((g for g in groups if all(stem(c) not in seen[o] and stem(o) not in seen[c] for o in g)), None)
    if g is None: groups.append([c])
    else: g.append(c)
rounds = [p for r in rounds for g in groups if (p := [x for x in r if x[0] in g])]
stems = set()
for c in a.cards: stems |= cm.played(c)
FEW = R + "/target/breaks-cards.txt"; os.makedirs(R + "/target", exist_ok=True)
text = "\n".join(sorted(stems)) + "\n"
if not os.path.exists(FEW) or rd(FEW) != text: wr(FEW, text)
env = dict(os.environ, CANTRIP_VERIFY="1", CANTRIP_CARDS_ONLY=FEW)
def build():
    r = subprocess.run(["cargo", "build", "-q", "--profile", "mutate", "-p", "cantrip-script", "--bin", "corpus", "-j", a.jobs],
                       cwd=R, capture_output=True, text=True, env=env)
    return r.returncode == 0, r.stderr
class Stopped(str): pass  # the runner stopped before it played: nothing was judged, so it is never "no failure"
def play(c):
    try: r = subprocess.run([R + "/target/mutate/corpus" + EXE, "--card", c, "--brief"], cwd=R, capture_output=True, text=True, env=env, timeout=240)
    except subprocess.TimeoutExpired: return ["(did not finish)"]
    f = [l.split()[1].rstrip(":") for l in r.stdout.splitlines() if l.strip().startswith("FAIL")]
    if f: return f
    needs = [l.strip() for l in r.stdout.splitlines() if l.strip().startswith("needs ")]
    if needs: return [Stopped("(not played: " + needs[0] + ")")]
    if r.returncode:
        err = [l.strip() for l in r.stderr.splitlines() if l.strip() and not l.startswith("note:")]
        i = next((i for i, l in enumerate(err) if "panicked at" in l), None)
        why = " ".join(err[i:i + 2]) if i is not None else (err or r.stdout.strip().splitlines() or ["no output"])[-1]
        return [Stopped(f"(runner stopped, rc {r.returncode}: {why[:200]})")]
    return []
res = {c: [] for c in a.cards}
def run(rnd):
    keep = {b[0]: rd(b[0]) for _, b in rnd}
    try:
        for c, b in rnd:
            t = keep[b[0]]; wr(b[0], t[:b[1]] + b[3] + t[b[2]:])
        ok, err = build()
        if ok:
            got = {c: play(c) for c, _ in rnd}
            # one card's break can stop the runner for every card of the build (a name defined twice): each is then built alone
            split = len(rnd) > 1 and any(isinstance(x, Stopped) and x not in base[c] for c, f in got.items() for x in f)
            for c, b in rnd if not split else []:
                f = [x for x in got[c] if x not in base[c]]
                res[c].append((("caught", f[0]) if f else ("SURVIVED", ""), b[4]))
    finally:
        for p, t in keep.items(): wr(p, t)
    if ok and split:
        run(rnd[:len(rnd) // 2]); run(rnd[len(rnd) // 2:])
    if not ok:
        if len(rnd) == 1: res[rnd[0][0]].append((("NO BUILD", (re.search(r"error[^\n]*", err) or [""])[0][:120]), rnd[0][1][4]))
        else: run(rnd[:len(rnd) // 2]); run(rnd[len(rnd) // 2:])
ok, err = build()
if not ok: sys.exit("BUILD FAILED before any break:\n" + err[-3000:])
base = {c: play(c) for c in a.cards}
for c, f in base.items():
    if any("panicked at" in x for x in f if isinstance(x, Stopped)): sys.exit(f"BUILD FAILED before any break: {c}: {f[0]}")
    if f: print(f"WARNING {c}: already failing with no break: {f}")
for r in rounds: run(r)
build()
n = s = 0
for c, rs in res.items():
    sv = [x for x in rs if x[0][0] == "SURVIVED"]; nb = [x for x in rs if x[0][0] == "NO BUILD"]
    man = sum(x[1].startswith("MANUAL") for x in rs)
    n += len(rs); s += len(sv)
    print(f"{'FAIL' if sv else 'PASS'} {c}: {len(rs)} breaks ({man} manual), {len(sv)} survived, {len(nb)} did not build")
    for (k, d), w in rs: print(f"  {k:8} {w}" + (f"  <- {d}" if d else ""))
for b in bad: print(b)
print(f"TOTAL {n} breaks, {s} survived, {len(bad)} manual breaks not made")
