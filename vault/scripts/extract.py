import json, os, re, sys, glob

HOME=os.path.expanduser('~')
WORK = os.environ.get('VAULT_WORK') or os.path.expanduser('~/claude-vault-work')
os.makedirs(os.path.join(WORK,'out'), exist_ok=True)
OUT=os.path.join(HOME,'claude-vault-staging/out/digests')
os.makedirs(OUT, exist_ok=True)

# ---------- redaction ----------
RULES = [
 (re.compile(r'\b(?:sk-ant-[A-Za-z0-9_\-]{10,}|sk-[A-Za-z0-9]{20,})'), '[REDACTED-KEY]'),
 (re.compile(r'\bxox[abprs]-[A-Za-z0-9-]{10,}'), '[REDACTED-KEY]'),
 (re.compile(r'\bgh[pousr]_[A-Za-z0-9]{20,}'), '[REDACTED-KEY]'),
 (re.compile(r'\bdapi[0-9a-f]{20,}'), '[REDACTED-KEY]'),
 (re.compile(r'\bAKIA[0-9A-Z]{16}\b'), '[REDACTED-KEY]'),
 (re.compile(r'\beyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}'), '[REDACTED-KEY]'),
 (re.compile(r'(?i)\b(bearer|authorization|api[_-]?key|token|password|passwd|secret|client[_-]?secret)\b\s*[:=]\s*["\']?[^\s"\',;]{8,}'), r'\1=[REDACTED-KEY]'),
 (re.compile(r'(?i)\b(postgres(?:ql)?|mysql|mongodb(?:\+srv)?|jdbc:[a-z]+)://[^\s"\']+'), '[REDACTED-CONNSTR]'),
 (re.compile(r'\b[A-Z]{5}[0-9]{4}[A-Z]\b'), '[PAN]'),
 (re.compile(r'\b[0-9]{4}\s?[0-9]{4}\s?[0-9]{4}(?:\s?[0-9]{4})?\b'), '[CARD-OR-AADHAAR]'),
 (re.compile(r'\b[A-Z]{4}0[A-Z0-9]{6}\b'), '[IFSC]'),
 (re.compile(r'(?<![\d.])(?:\+?91[\-\s]?)?[6-9]\d{9}(?![\d.])'), '[PHONE]'),
 (re.compile(r'\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b'), '[EMAIL]'),
]
KEEP_EMAIL=os.environ.get('ALLOW_EMAIL', '')
def redact(s):
    if not s: return ''
    s=s.replace(KEEP_EMAIL,'<<KEEPMAIL>>')
    for rx,rep in RULES: s=rx.sub(rep,s)
    return s.replace('<<KEEPMAIL>>',KEEP_EMAIL)

SQL_RX=re.compile(r'((?:WITH|SELECT)\b[\s\S]{60,2500}?(?:;|\n\n))', re.I)

def textof(content):
    if isinstance(content,str): return content
    if isinstance(content,list):
        return '\n'.join(c.get('text','') for c in content if isinstance(c,dict) and c.get('type')=='text')
    return ''

def digest(path, sid, maxuser=40):
    users=[]; assts=[]; sqls=[]; files=set(); tools=set(); arts=set(); skills=set()
    for line in open(path, errors='replace'):
        try: o=json.loads(line)
        except Exception: continue
        t=o.get('type'); msg=o.get('message') or {}; c=msg.get('content')
        if t=='user':
            txt=textof(c)
            if txt and '<system-reminder' not in txt[:60] and not txt.startswith('Caveat:'):
                users.append(txt.strip())
        elif t=='assistant' and isinstance(c,list):
            for b in c:
                if not isinstance(b,dict): continue
                if b.get('type')=='text' and len(b.get('text',''))>180:
                    assts.append(b['text'])
                elif b.get('type')=='tool_use':
                    n=b.get('name',''); tools.add(n)
                    inp=b.get('input',{}) or {}
                    s=json.dumps(inp)
                    if n=='Skill': skills.add(str(inp.get('skill','')))
                    fp=inp.get('file_path') or inp.get('notebook_path')
                    if fp: files.add(str(fp))
                    for m in SQL_RX.finditer(s.replace('\\n','\n')): sqls.append(m.group(1))
        for m in re.finditer(r'https://claude\.ai/code/artifact/[A-Za-z0-9\-]+', line): arts.add(m.group(0))
    seen=set(); usq=[]
    for u in users:
        k=u[:80]
        if k in seen: continue
        seen.add(k); usq.append(u)
    sq=[]; sseen=set()
    for s in sqls:
        k=re.sub(r'\s+',' ',s)[:120]
        if k in sseen: continue
        sseen.add(k); sq.append(s)
    return dict(users=usq[:maxuser], assts=assts, sqls=sq[:12], files=sorted(files)[:40],
                tools=sorted(tools), arts=sorted(arts), skills=sorted(skills))

def write(sid, path, label):
    d=digest(path, sid)
    out=[f'# DIGEST {label} ({sid})','', '## USER ASKS']
    for i,u in enumerate(d['users'],1):
        out.append(f'--- u{i} ---'); out.append(redact(' '.join(u.split()))[:900])
    out.append(''); out.append('## ASSISTANT SUMMARIES (last 6 long blocks)')
    for a in d['assts'][-6:]:
        out.append('--- a ---'); out.append(redact(a)[:2200])
    out.append(''); out.append('## SQL FOUND')
    for s in d['sqls']:
        out.append('```sql'); out.append(redact(s)[:1600]); out.append('```')
    out.append(''); out.append('## FILES TOUCHED'); out += ['- '+redact(f) for f in d['files']]
    out.append(''); out.append('## TOOLS: '+', '.join(d['tools'][:25]))
    out.append('## SKILLS: '+', '.join(d['skills']))
    out.append('## ARTIFACTS: '+', '.join(d['arts']))
    open(os.path.join(OUT, f'{label}__{sid[:8]}.md'),'w').write('\n'.join(out))
    return len('\n'.join(out))

if __name__=='__main__':
    idx=json.load(open(os.path.join(WORK,'out','sessions_index.json')))
    byid={r['sid']:r for r in idx}
    tot=0
    for sid,label in json.load(open(sys.argv[1])):
        p=glob.glob(os.path.join(HOME,'.claude/projects/*/'+sid+'.jsonl'))
        if not p: print('MISSING',sid); continue
        n=write(sid,p[0],label); tot+=n
        print(f'{label:46} {n//1024:4}KB')
    print('total KB:',tot//1024)
