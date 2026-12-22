"""gate.py [--repo DIR] [--jobs N] CARD_NAME...

Mutation gate for scenarios. For each named card, every element of its array fields (abilities, statics, triggers, ...)
is deleted in turn; the corpus must then fail at least one of that card's own scenarios (files named <card-slug>-*).
An element whose removal fails nothing is a SURVIVOR: no scenario actually tests it.

Cards are mutated together, one element per card per round, so it costs one build + one corpus run per round (the
number of rounds is the largest element count). Card files are always restored, even on error or Ctrl-C.
Exit status 0 only when every element of every card was killed and every card has at least one scenario.
"""
import sys, os, re, subprocess, unicodedata, argparse
T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, T)
import rsparse

ap = argparse.ArgumentParser(); ap.add_argument("--repo", default=os.getcwd()); ap.add_argument("--jobs", default="6")
ap.add_argument("--whole", action="store_true", help="build every card and run the whole corpus each round (slow)")
ap.add_argument("cards", nargs="+"); a = ap.parse_args()
R = os.path.abspath(a.repo); CD = R + "/crates/cantrip-cards/src/cards/"

def stem(n): return re.sub(r"[^a-z0-9]+", "_", unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower().replace("'", "")).strip("_")
def slug(n): return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower().replace("'", ""))).strip("-")

def split_top(src, a0, a1):
    """[(start, end_incl_comma)] of the top-level comma-separated parts of src[a0:a1]."""
    out = []; p = a0
    while p < a1:
        q = rsparse.scan(src, p, ",")
        q = min(q, a1)
        part = src[p:q]
        if part.strip():
            lead = len(part) - len(part.lstrip())
            out.append((p + lead, q + 1 if q < a1 else q))
        p = q + 1
    return out

def element_spans(src):
    """Mutations of the CARD static: [(label, start, end, replacement)].
    `field: &[..]` and `keywords: Keywords::of(&[..])` -> delete each element; `spell: spell(T, effect)` -> effect
    becomes no_effect; any other field (but the `..oracle` base) -> delete the field."""
    i = src.index("pub static CARD"); j = src.index("{", src.index("CardDef", i + 20)); k = rsparse.scan(src, j + 1)
    out = []
    for fs, fe in split_top(src, j + 1, k):
        part = src[fs:fe]
        m = re.match(r"([a-z_]+)\s*:\s*", part)
        if not m: continue
        f = m.group(1); v0 = fs + m.end()
        if f in ("labels",): continue  # option texts for questions; not behaviour
        val = src[v0:fe].rstrip().rstrip(",")
        arr = None
        if val.startswith("&["): arr = v0 + 2
        elif val.startswith("Keywords::of(&["): arr = v0 + len("Keywords::of(&[")
        if arr is not None:
            a1 = rsparse.scan(src, arr)
            for idx, (s0, s1) in enumerate(split_top(src, arr, a1)):
                out.append((f"{f}[{idx}]", s0, s1, ""))
        elif f == "spell" and val.startswith("spell("):
            inner0 = v0 + len("spell("); inner1 = rsparse.scan(src, inner0)
            c = rsparse.scan(src, inner0, ",")  # the targets slice is bracketed; the effect may be a closure with commas
            if c < inner1:
                s0 = c + 1; s1 = inner1
                while src[s1 - 1] in " \n,": s1 -= 1
                out.append(("spell effect", s0, s1, " no_effect"))
        else:
            out.append((f, fs, fe, ""))
    return out

cards = {}
for n in a.cards:
    p = CD + stem(n) + ".rs"
    if not os.path.exists(p):  # the repo's own rule (new-card.py file_stem) drops non-ASCII letters: Ninpō -> ninp
        p = CD + re.sub(r"[^a-z0-9]+", "_", n.replace("'", "").lower()).strip("_") + ".rs"
    if not os.path.exists(p): sys.exit(f"no card file {p}")
    src = open(p, encoding="utf-8").read()
    sp = element_spans(src)
    scen = [f[:-8] for f in os.listdir(R + "/scenarios") if f.endswith(".cantrip") and any(f.startswith(x + "-") for x in
            {slug(n), re.sub(r"[^a-z0-9]+", "-", n.replace("'", "").lower()).strip("-")})]
    cards[n] = dict(path=p, src=src, spans=sp, scen=set(scen), killed={}, )

EXE = ".exe" if os.name == "nt" else ""
PROFILE = "cards" if a.whole else "mutate"
FEW = R + "/target/gate-cards.txt"
if not a.whole:
    # Fast mode: build only the cards the batch's scenarios play (the mutate profile, CANTRIP_CARDS_ONLY), and run only
    # each card's own scenarios (corpus --card). A round costs seconds instead of a full build and corpus run.
    import importlib.util
    sys.path.insert(0, R + "/tools/maintenance")
    _sp = importlib.util.spec_from_file_location("card_mutate", R + "/tools/maintenance/card-mutate.py")
    cm = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(cm)
    stems = set()
    for n in cards: stems |= cm.played(n)
    text = "\n".join(sorted(stems)) + "\n"
    os.makedirs(os.path.dirname(FEW), exist_ok=True)
    if not os.path.exists(FEW) or open(FEW).read() != text: open(FEW, "w").write(text)

def env():
    e = dict(os.environ, CANTRIP_VERIFY="1")
    if not a.whole: e["CANTRIP_CARDS_ONLY"] = FEW
    return e

def build():
    r = subprocess.run(["cargo", "build", "-q", "--profile", PROFILE, "-p", "cantrip-script", "--bin", "corpus", "-j", a.jobs],
                       cwd=R, capture_output=True, text=True, env=env())
    return r.returncode == 0 and "error[" not in r.stderr, r.stderr

def corpus_fails(names):
    exe = f"{R}/target/{PROFILE}/corpus{EXE}"
    if a.whole:
        outs = [subprocess.run([exe, "--failing", "--brief"], cwd=R, capture_output=True, text=True, env=env()).stdout]
    else:
        outs = []
        for n in (names if names is not None else list(cards)):
            try:
                outs.append(subprocess.run([exe, "--card", n, "--brief"], cwd=R, capture_output=True, text=True, env=env(), timeout=240).stdout)
            except subprocess.TimeoutExpired:
                outs.append("".join(f"  FAIL {x}: did not finish\n" for x in cards[n]["scen"]))
    fails = set()
    for o in outs:
        fails |= {l.split()[1].rstrip(":") for l in o.splitlines() if l.strip().startswith("FAIL")}
    return fails

def startup_panic():
    """The stderr of a binary that dies before any scenario (a mutant the engine's own card checks refuse), or None."""
    r = subprocess.run([f"{R}/target/{PROFILE}/corpus{EXE}", "--card", next(iter(cards)), "--brief"], cwd=R, capture_output=True, text=True, env=env())
    return r.stderr if r.returncode == 101 and "scenarios:" not in r.stdout else None

rounds = max((len(c["spans"]) for c in cards.values()), default=0)
try:
    ok, err = build()
    if not ok: sys.exit("unmutated build failed:\n" + err[-3000:])
    base = corpus_fails(None)
    for n, c in cards.items():
        bad = c["scen"] & base
        if bad: print(f"WARN {n}: scenarios already failing before mutation: {sorted(bad)}")
    for r in range(rounds):
        live = {n: c for n, c in cards.items() if r < len(c["spans"])}
        for n, c in live.items():
            lab, s, e, rep = c["spans"][r]
            open(c["path"], "w", encoding="utf-8", newline="\n").write(c["src"][:s] + rep + c["src"][e:])
        ok, err = build()
        # One card whose mutant is an invalid definition stops the binary for every card: set it aside and go on.
        while ok and (why := startup_panic()):
            hit = [n for n in live if f"\n{n}: " in why]
            if not hit: sys.exit(f"round {r}: the mutated corpus dies at start-up, no card named:\n{why[-1500:]}")
            for n in hit:
                c = live.pop(n); c["killed"][r] = None
                print(f"round {r}: {n}: definition refused without this element: {why.strip().splitlines()[1][:200]}")
                open(c["path"], "w", encoding="utf-8", newline="\n").write(c["src"])
            ok, err = build()
        if not ok:
            # an element another one refers to (helper import now unused is only a warning): treat as untestable
            for n, c in live.items(): c["killed"][r] = None
            print(f"round {r}: mutated build failed (elements marked 'build'):\n{err[-1500:]}")
        else:
            fails = corpus_fails(list(live))
            for n, c in live.items(): c["killed"][r] = bool(c["scen"] & (fails - base))
        for c in live.values(): open(c["path"], "w", encoding="utf-8", newline="\n").write(c["src"])
finally:
    for c in cards.values(): open(c["path"], "w", encoding="utf-8", newline="\n").write(c["src"])
    # Leave target/cards/corpus built from the restored sources: a stale mutant binary makes later corpus runs lie.
    print("rebuilding corpus from restored sources...", file=sys.stderr)
    build()
    if not a.whole:  # the cards binary too, since that is what you run by hand
        subprocess.run(["cargo", "build", "-q", "--profile", "cards", "-p", "cantrip-script", "--bin", "corpus", "-j", a.jobs],
                       cwd=R, capture_output=True, text=True)

allgood = True
for n, c in cards.items():
    res = []
    for r, (lab, s, e, rep) in enumerate(c["spans"]):
        k = c["killed"].get(r)
        tag = "killed" if k else "build" if k is None else "SURVIVED"
        txt = re.search(r'"((?:\\.|[^"\\])*)"\s*\)?[^"]*$', c["src"][s:e])
        res.append(f"  {tag:8} {lab} {txt.group(1)[:90] if txt else c['src'][s:e].strip()[:90]}")
        if tag == "SURVIVED": allgood = False
    if not c["scen"]: allgood = False
    print(f"{'PASS' if c['scen'] and all(c['killed'].get(r) is not False for r in range(len(c['spans']))) else 'FAIL'} {n} ({len(c['scen'])} scenarios)")
    print("\n".join(res))
sys.exit(0 if allgood else 1)
