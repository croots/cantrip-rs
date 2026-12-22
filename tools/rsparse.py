"""A small bracket-aware reader for card files: use lines, items, and CARD's fields split into elements."""
import re
def scan(s, i, closers=None):
    """Return the index just past a balanced expression region ending at a top-level char in closers (not consumed)."""
    depth=0; n=len(s)
    while i<n:
        c=s[i]
        if s.startswith("//",i):
            j=s.find("\n",i); i=n if j<0 else j; continue
        if s.startswith("/*",i):
            i=s.find("*/",i)+2; continue
        if c=='"' or (c=='r' and re.match(r'r#*"',s[i:i+4]) and (i==0 or not (s[i-1].isalnum() or s[i-1]=='_'))):
            if c=='r':
                m=re.match(r'r(#*)"',s[i:]); h=m.group(1); end='"'+h; i=s.find(end,i+len(m.group(0)))+len(end); continue
            i+=1
            while s[i]!='"':
                i+= 2 if s[i]=='\\' else 1
            i+=1; continue
        if c=="'":
            m=re.match(r"'(\\.|[^'\\])'",s[i:])
            if m: i+=len(m.group(0)); continue
            i+=1; continue
        if c in "([{": depth+=1
        elif c in ")]}":
            if depth==0: return i
            depth-=1
        elif depth==0 and closers and c in closers: return i
        i+=1
    return i
def strings(code):
    out=[]; i=0
    for m in re.finditer(r'"((?:\\.|[^"\\])*)"',code):
        out.append((m.start(),m.end(),m.group(1).replace('\\"','"').replace("\\\\","\\").replace("\\n","\n")))
    return out
def parse(src):
    m=re.search(r"pub static CARD: CardDef = CardDef \{",src)
    if not m: return None
    head=src[:m.start()]; i=m.end(); body_end=scan(src,i)
    body=src[i:body_end]; tail=src[body_end+1:]
    fields=[]; j=0
    while j<len(body):
        k=scan(body,j,",")
        part=body[j:k].strip()
        if part: fields.append(part)
        j=k+1
    F={}; base=None
    for p in fields:
        p2=re.sub(r"^(\s*(///|//)[^\n]*\n)*","",p).strip()
        if p2.startswith(".."): base=p2[2:].strip(); continue
        mm=re.match(r"([a-z_]+)\s*:\s*(.*)$",p2,re.S)
        if not mm: return None
        F[mm.group(1)]=mm.group(2).strip()
    uses=re.findall(r"^use [^;]+;",head,re.M)
    items_src=re.sub(r"^use [^;]+;\n?","",head,flags=re.M)
    return dict(uses=uses,items=items_src,fields=F,base=base,tail=tail)
def elements(val):
    v=val.strip()
    if not v.startswith("&["): return None
    inner=v[2:scan(v,2)]
    out=[]; j=0
    while j<len(inner):
        k=scan(inner,j,",")
        part=inner[j:k].strip()
        if part: out.append(part)
        j=k+1
    return out
def idents(code):
    return set(re.findall(r"\b[A-Za-z_][A-Za-z0-9_]*\b",re.sub(r'"(?:\\.|[^"\\])*"',"",code)))
def top_items(items_src):
    """Split the items region into named items: fn/const/static/struct/enum/impl with their preceding comments."""
    out=[]; i=0; s=items_src; pending=""
    pat=re.compile(r"^(?:pub(?:\([^)]*\))?\s+)?(fn|const|static|struct|enum|impl|type|mod|macro_rules!)\s*([A-Za-z_][A-Za-z0-9_]*)?",re.M)
    pos=0; starts=[(mm.start(),mm.group(1),mm.group(2)) for mm in pat.finditer(s)]
    # find attribute/doc lines above each item
    res=[]
    for idx,(st,kind,name) in enumerate(starts):
        # expand upward over contiguous comment/attr lines
        a=st
        while True:
            prev=s.rfind("\n",0,a-1)
            line=s[prev+1:a-1] if a>0 else ""
            if a>0 and re.match(r"\s*(///|//|#\[)",line): a=prev+1
            else: break
        # end: for fn/impl/struct/enum with braces -> matching brace; for const/static/type -> ';' at depth 0
        b=scan(s,st,";{")
        if b>=len(s): e=len(s)
        elif s[b]=="{" :
            e=scan(s,b+1)+1
            if kind in("const","static"):  # const X: T = Foo { .. };
                e=scan(s,e,";")+1
        else: e=b+1
        res.append(dict(kind=kind,name=name or "",code=s[a:e]))
    return res
