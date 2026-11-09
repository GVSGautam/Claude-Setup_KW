import json, os, re, glob, sys
HOME = os.path.expanduser('~')
WORK = os.environ.get('VAULT_WORK') or os.path.expanduser('~/claude-vault-work')
os.makedirs(os.path.join(WORK,'out'), exist_ok=True)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extract import redact, textof

V = os.path.join(os.path.expanduser(os.environ.get('VAULT_ROOT', '~/Data Vault')), '08 Transcripts')
os.makedirs(V, exist_ok=True)
MAXCHARS = 160000

def build(sid, title, date, project, note):
    p = glob.glob(os.path.expanduser('~/.claude/projects/*/'+sid+'.jsonl'))
    if not p: return None
    out=[]; n=0; truncated=False
    for line in open(p[0], errors='replace'):
        try: o=json.loads(line)
        except Exception: continue
        t=o.get('type'); msg=o.get('message') or {}; c=msg.get('content')
        if t=='user':
            txt=textof(c).strip()
            if not txt or txt.startswith('<system-reminder') or txt.startswith('Caveat:'): continue
            if txt.startswith('<local-command') or txt.startswith('<task-notification'): continue
            if 'Base directory for this skill' in txt[:200]:
                txt = '_(skill prompt loaded: ' + txt.split('#')[1].split('\n')[0].strip()[:60] + ')_' if '#' in txt else '_(skill prompt loaded)_'
            block = '## 👤 ' + os.environ.get('USER_LABEL','Me') + '\n\n' + redact(txt)
        elif t=='assistant' and isinstance(c, list):
            parts=[]; tools=[]
            for b in c:
                if not isinstance(b,dict): continue
                if b.get('type')=='text' and b.get('text','').strip():
                    parts.append(b['text'])
                elif b.get('type')=='tool_use':
                    tools.append(b.get('name',''))
            if not parts and not tools: continue
            block='## 🤖 Claude\n\n'
            if parts: block += redact('\n\n'.join(parts))
            if tools:
                uniq=[]
                for x in tools:
                    if x not in uniq: uniq.append(x)
                block += ('\n\n' if parts else '') + '`[tools: ' + ', '.join(uniq[:8]) + ']`'
        else:
            continue
        if n + len(block) > MAXCHARS:
            truncated=True; break
        out.append(block); n += len(block)

    head = (f'---\ndate: {date}\ntype: transcript\nproject: {project}\n'
            f'session: "{note}"\nredacted: true\n---\n\n'
            f'# Transcript — {title}\n\n'
            f'Redacted transcript of the Claude Code session on {date}. '
            f'Tool calls are summarised, not reproduced in full.\n'
            f'Session note: [[{note}]]\n\n---\n\n')
    body = '\n\n---\n\n'.join(out)
    if truncated:
        body += ('\n\n---\n\n> **Truncated.** This transcript was cut at ~160k characters. '
                 'The session continued beyond this point; the outcome is captured in the session note.\n')
    fn = os.path.join(V, f'{date} {title}.md')
    open(fn,'w').write(head+body)
    return fn, len(head+body)

if __name__=='__main__':
    for row in json.load(open(sys.argv[1])):
        r = build(*row)
        print(f'{r[1]//1024:5}KB  {os.path.basename(r[0])}' if r else f'MISSING {row[0]}')
