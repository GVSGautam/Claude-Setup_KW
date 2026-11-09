import json, os, glob, datetime, collections, re

HOME = os.path.expanduser('~')
WORK = os.environ.get('VAULT_WORK') or os.path.expanduser('~/claude-vault-work')
os.makedirs(os.path.join(WORK,'out'), exist_ok=True)
PROJ = os.path.join(HOME, '.claude/projects')
DESK = os.path.join(HOME, 'Library/Application Support/Claude/claude-code-sessions')

# desktop metadata: cliSessionId -> title/model/cwd
meta = {}
for f in glob.glob(os.path.join(DESK, '*/*/local_*.json')):
    try: d = json.load(open(f))
    except Exception: continue
    cid = d.get('cliSessionId')
    if cid: meta[cid] = d

rows = []
for f in sorted(glob.glob(os.path.join(PROJ, '*/*.jsonl'))):
    sid = os.path.basename(f)[:-6]
    projdir = os.path.basename(os.path.dirname(f))
    nuser = nasst = 0
    first_user = ''
    ts_first = ts_last = None
    cwd = ''
    tools = collections.Counter()
    skills = set()
    artifacts = set()
    sql = 0
    try:
        for line in open(f, errors='replace'):
            try: o = json.loads(line)
            except Exception: continue
            t = o.get('type')
            ts = o.get('timestamp')
            if ts:
                ts_first = ts_first or ts
                ts_last = ts
            cwd = o.get('cwd') or cwd
            msg = o.get('message') or {}
            content = msg.get('content')
            if t == 'user':
                if isinstance(content, str):
                    txt = content
                elif isinstance(content, list):
                    txt = ' '.join(c.get('text','') for c in content if isinstance(c,dict) and c.get('type')=='text')
                else: txt = ''
                if txt and not txt.startswith('<') and 'tool_result' not in txt:
                    nuser += 1
                    if not first_user: first_user = ' '.join(txt.split())[:220]
            elif t == 'assistant':
                nasst += 1
                if isinstance(content, list):
                    for c in content:
                        if isinstance(c,dict) and c.get('type')=='tool_use':
                            name = c.get('name','')
                            tools[name] += 1
                            inp = json.dumps(c.get('input',{}))
                            if name == 'Skill':
                                m = re.search(r'"skill"\s*:\s*"([^"]+)"', inp)
                                if m: skills.add(m.group(1))
                            if 'select ' in inp.lower() or 'SELECT ' in inp: sql += 1
            raw = line
            for m in re.finditer(r'https://claude\.ai/(?:public/)?artifacts?/[A-Za-z0-9\-]+', raw):
                artifacts.add(m.group(0))
    except Exception as e:
        pass
    m = meta.get(sid, {})
    rows.append(dict(
        sid=sid, projdir=projdir, cwd=cwd,
        title=m.get('title',''), model=m.get('model',''),
        size_mb=round(os.path.getsize(f)/1048576, 2),
        user_turns=nuser, asst_turns=nasst,
        first_user=first_user,
        ts_first=(ts_first or '')[:10], ts_last=(ts_last or '')[:10],
        top_tools=','.join(f'{k}:{v}' for k,v in tools.most_common(5)),
        skills=','.join(sorted(skills)), n_artifacts=len(artifacts),
        artifacts=sorted(artifacts), sql_hits=sql,
    ))

json.dump(rows, open(os.path.join(WORK,'out/sessions_index.json'),'w'), indent=1)
print('sessions parsed:', len(rows))
