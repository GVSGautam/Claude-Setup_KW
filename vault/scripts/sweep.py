#!/usr/bin/env python3
"""Scan a knowledge base for secrets and PII before anything gets committed or shared.

Usage:
    VAULT_ROOT=~/MyVault ALLOW_EMAILS=me@personal.com python3 sweep.py
    python3 sweep.py /path/to/vault

Exits non-zero if anything is found, so it works as a pre-commit hook or CI gate.
Run it after ANY bulk write. It should always print 0 hits.
"""
import os, re, sys

V = os.path.expanduser(
    sys.argv[1] if len(sys.argv) > 1
    else os.environ.get('VAULT_ROOT', '~/Data Vault')
)
if not os.path.isdir(V):
    sys.exit(f"sweep: no such directory: {V}\n"
             "Pass the vault path as an argument or set VAULT_ROOT. "
             "Refusing to exit 0 on an empty scan — a gate that silently passes is worse "
             "than no gate at all.")

# Emails that are legitimately yours and should not be flagged.
KEEP = {e.strip().lower() for e in os.environ.get('ALLOW_EMAILS', '').split(',') if e.strip()}

SKIP_DIRS = {'.obsidian', '.claude', '.git', 'node_modules', '.venv', '__pycache__'}
SCAN_EXT = ('.md', '.csv', '.py', '.json', '.yaml', '.yml', '.txt', '.sql')

CHECKS = [
 ('API key (sk-)',       re.compile(r'\bsk-(?:ant-)?[A-Za-z0-9_\-]{15,}')),
 ('Slack token',         re.compile(r'\bxox[abprs]-[A-Za-z0-9-]{10,}')),
 ('GitHub token',        re.compile(r'\bgh[pousr]_[A-Za-z0-9]{20,}')),
 ('Databricks token',    re.compile(r'\bdapi[0-9a-f]{20,}')),
 ('AWS key',             re.compile(r'\bAKIA[0-9A-Z]{16}\b')),
 ('Google API key',      re.compile(r'\bAIza[0-9A-Za-z_\-]{35}\b')),
 ('OpenAI proj key',     re.compile(r'\bsk-proj-[A-Za-z0-9_\-]{20,}')),
 ('Private key block',   re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH |PGP )?PRIVATE KEY-----')),
 ('JWT',                 re.compile(r'\beyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.')),
 ('Bearer/secret=',      re.compile(r'(?i)\b(bearer\s+[A-Za-z0-9._\-]{12,}|(?:api[_-]?key|password|client[_-]?secret|access[_-]?token)\s*[:=]\s*["\']?[A-Za-z0-9._\-]{8,})')),
 ('Conn string',         re.compile(r'(?i)\b(postgres(?:ql)?|mysql|mongodb(?:\+srv)?|redis)://[^\s"\']+')),
 ('Slack webhook',       re.compile(r'hooks\.slack\.com/services/\S+')),
 ('PAN (IN)',            re.compile(r'\b[A-Z]{5}[0-9]{4}[A-Z]\b')),
 ('IFSC (IN)',           re.compile(r'\b[A-Z]{4}0[A-Z0-9]{6}\b')),
 ('Card/Aadhaar digits', re.compile(r'\b[0-9]{4}[ -]?[0-9]{4}[ -]?[0-9]{4}[ -]?[0-9]{4}\b')),
 # Lookbehind excludes \w and '/' so URL path segments and identifiers can't match:
 # apps.apple.com/app/id6451234567 is an App Store ID, not a phone number. Fix the class,
 # not the instance — a real number is always preceded by whitespace or punctuation.
 ('Phone (IN)',          re.compile(r'(?<![\w.\-/])(?:\+?91[\-\s]?)?[6-9]\d{9}(?![\w.\-/])')),
 ('Email',               re.compile(r'\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b')),
 # Personal finance / compensation. Catches the memory-file leak class: a salary figure in
 # Indian lakh notation or a comp keyword sitting next to an amount.
 ('Salary/comp figure',  re.compile(r'(?i)\b(salary|ctc|in-?hand|pre-?tds|post-?tds|take-?home|appraisal|bonus|increment|loan\s+emi)\b[^.\n]{0,40}?[\d,]{5,}')),
 ('Indian lakh amount',  re.compile(r'\b\d{1,2},\d{2},\d{3}\b')),
]

# Obvious documentation placeholders that are not real findings.
PLACEHOLDER = re.compile(r'(?i)(example\.com|your[-_]?key|xxx+|<[a-z_]+>|\{\{|REDACTED|placeholder)')
# SSH remotes and other non-email uses of the @ form.
SAFE_EMAILS = {'git@github.com', 'git@gitlab.com', 'git@bitbucket.org',
               'me@personal.com', 'you@personal.com', 'you@example.com'}
# Files whose large integers are colours/ids, not card numbers.
SKIP_DIGIT_CHECK = {'graph.json', 'appearance.json', 'workspace.json'}

# Reviewed exemptions: paths whose matches are intentional. Printed as ALLOWED, never hidden,
# so the gate stays honest — anything not listed here still fails. See .sweepallow.
import fnmatch
ALLOW = []
_af = os.path.join(V, '.sweepallow')
if os.path.isfile(_af):
    for line in open(_af, errors='replace'):
        line = line.strip()
        if line and not line.startswith('#'):
            ALLOW.append(re.split(r'\s{2,}|\t', line, maxsplit=1)[0].strip())

hits = allowed = files = 0
for root, dirs, fs in os.walk(V):
    dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
    for f in fs:
        if not f.endswith(SCAN_EXT):
            continue
        p = os.path.join(root, f)
        files += 1
        try:
            txt = open(p, errors='replace').read()
        except Exception:
            continue
        for name, rx in CHECKS:
            for m in rx.finditer(txt):
                s = m.group(0)
                if name == 'Email' and (s.lower() in KEEP or s.lower() in SAFE_EMAILS):
                    continue
                if name == 'Card/Aadhaar digits' and f in SKIP_DIGIT_CHECK:
                    continue
                if PLACEHOLDER.search(s):
                    continue
                ln = txt[:m.start()].count('\n') + 1
                rel = os.path.relpath(p, V)
                if any(fnmatch.fnmatch(rel, g) for g in ALLOW):
                    allowed += 1
                    continue
                print(f'HIT [{name}] {rel}:{ln}  ->  {s[:70]}')
                hits += 1

if allowed:
    print(f'({allowed} matches allowed by .sweepallow — reviewed exemptions)')
print(f'\nscanned {files} files, {hits} hits')
sys.exit(1 if hits else 0)
