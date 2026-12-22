#!/usr/bin/env python3
"""Apply everything waiting in drop/ to the repository, one commit per drop, then clear drop/.

A "drop" is either
  * a .zip (paths inside are relative to the repo root; one wrapper folder such as Gregg-Mountain-main/ is stripped), or
  * the loose files in drop/ (a flat name like scripts__trace_v2.py means scripts/trace_v2.py; sub-folders map as they are).
Every drop needs a message file: <zipname>.txt next to a zip, or MESSAGE.txt for the loose files. First line = commit subject,
the rest = body. A line  ALLOW: some/path  lets that one drop overwrite a protected file.

Safety: allow-list of target folders, hard-blocked paths (.github/, drop/, this script, its config), add-only paths
(events.jsonl, generated files), path-traversal / symlink / size checks, syntax checks, and a build+validate gate that rejects a drop
which breaks a repository that validated before. A failed drop changes nothing and stays in drop/ for you to fix.
"""
import os, sys, io, re, json, shutil, subprocess, tempfile, zipfile, fnmatch, time, hashlib, py_compile

ROOT = os.getcwd()
DROP = os.path.join(ROOT, 'drop')
CFG = json.load(open(os.path.join(ROOT, 'scripts', 'drop-config.json'), encoding='utf-8'))
KNOWN_ROOT = {'scripts', 'data', 'tests', 'drop', '.github'}
NOPUSH = os.environ.get('DROP_NO_PUSH') == '1'
UP_NAME = (os.environ.get('UPLOADER_NAME') or 'drop-bot').strip() or 'drop-bot'
UP_MAIL = (os.environ.get('UPLOADER_EMAIL') or 'drop-bot@users.noreply.github.com').strip() or 'drop-bot@users.noreply.github.com'
BOT = ('drop-bot', 'drop-bot@users.noreply.github.com')
log_md = []


def say(s=''):
    print(s, flush=True)
    log_md.append(s)


def git(*a, check=True, env=None, input=None):
    r = subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True, env=env, input=input)
    if check and r.returncode:
        raise RuntimeError(f'git {" ".join(a)} failed: {r.stderr.strip() or r.stdout.strip()}')
    return r.stdout


def match(path, pats):
    return any(fnmatch.fnmatch(path, p) or (p.endswith('/**') and path.startswith(p[:-2])) or path == p for p in pats)


def clean_path(p):
    p = p.replace('\\', '/').lstrip('/')
    while p.startswith('./'):
        p = p[2:]
    parts = p.split('/')
    if not p or any(s in ('', '..') for s in parts) or re.match(r'^[A-Za-z]:', p) or any(s.startswith('.git') and s == '.git' for s in parts):
        return None
    return p


def allowed(path):
    if '/' in path:
        return any(path.startswith(x) for x in CFG['allow_prefixes'])
    return any(fnmatch.fnmatch(path, g) for g in CFG['allow_root_globs'])


def parse_message(text):
    lines = text.replace('\r\n', '\n').split('\n')
    allow = [l.split(':', 1)[1].strip() for l in lines if l.strip().upper().startswith('ALLOW:')]
    body = [l for l in lines if not l.strip().upper().startswith('ALLOW:')]
    while body and not body[0].strip():
        body.pop(0)
    if not body:
        return None, [], allow
    return body[0].strip(), '\n'.join(body[1:]).strip(), allow


# ------------------------------------------------------------------ collecting drops
def collect():
    drops = []
    if not os.path.isdir(DROP):
        return drops
    files = []
    for dp, dn, fn in os.walk(DROP):
        dn[:] = [d for d in dn if not d.startswith('.')]
        for f in fn:
            if f.startswith('.') or f == 'README.md':
                continue
            full = os.path.join(dp, f)
            files.append(os.path.relpath(full, DROP).replace(os.sep, '/'))
    zips = sorted(f for f in files if '/' not in f and f.lower().endswith('.zip'))
    msgs = {}
    for z in zips:
        m = z[:-4] + '.txt'
        if m in files:
            msgs[z] = m
    used = set(zips) | set(msgs.values())
    loose = sorted(f for f in files if f not in used and f != 'MESSAGE.txt')
    for z in zips:
        drops.append(dict(kind='zip', name=z, files=[z] + ([msgs[z]] if z in msgs else []), msgfile=msgs.get(z)))
    if loose:
        drops.append(dict(kind='loose', name='loose files', files=loose + (['MESSAGE.txt'] if 'MESSAGE.txt' in files else []), msgfile='MESSAGE.txt' if 'MESSAGE.txt' in files else None, loose=loose))
    elif 'MESSAGE.txt' in files:
        drops.append(dict(kind='orphan', name='MESSAGE.txt', files=['MESSAGE.txt'], msgfile=None))
    return drops


def entries_of(d):
    """-> (list of (target_path, bytes), list of (name, reason) rejected)"""
    out, rej = [], []
    if d['kind'] == 'loose':
        for f in d['loose']:
            data = open(os.path.join(DROP, f), 'rb').read()
            t = f.replace('__', '/') if '/' not in f and '__' in f else f
            c = clean_path(t)
            (out.append((c, data)) if c else rej.append((f, 'unsafe path')))
        return out, rej
    z = zipfile.ZipFile(os.path.join(DROP, d['name']))
    infos = [i for i in z.infolist() if not i.is_dir()]
    total = sum(i.file_size for i in infos)
    if total > CFG['max_total_mb'] * 1048576:
        raise ValueError(f'zip expands to {total // 1048576} MB (limit {CFG["max_total_mb"]})')
    keep = []
    for i in infos:
        n = i.filename.replace('\\', '/')
        base = n.split('/')[-1]
        if n.startswith('__MACOSX/') or base in ('.DS_Store', 'Thumbs.db') or base.startswith('._'):
            continue
        if (i.external_attr >> 16) & 0o170000 == 0o120000:
            rej.append((n, 'symlink')); continue
        if i.file_size > CFG['max_file_mb'] * 1048576:
            rej.append((n, f'larger than {CFG["max_file_mb"]} MB')); continue
        keep.append((n, i))
    firsts = {n.split('/')[0] for n, _ in keep}
    strip = len(firsts) == 1 and all('/' in n for n, _ in keep) and next(iter(firsts)) not in KNOWN_ROOT
    for n, i in keep:
        m = n.split('/', 1)[1] if strip else n
        c = clean_path(m)
        if not c:
            rej.append((n, 'unsafe path')); continue
        out.append((c, z.read(i)))
    return out, rej


# ------------------------------------------------------------------ checks
def syntax_error(path, data):
    try:
        if path.endswith('.py'):
            with tempfile.NamedTemporaryFile(suffix='.py', delete=False) as t:
                t.write(data); n = t.name
            try:
                py_compile.compile(n, doraise=True)
            finally:
                os.unlink(n)
        elif path.endswith('.json'):
            json.loads(data.decode('utf-8'))
        elif path.endswith('.jsonl'):
            for k, l in enumerate(data.decode('utf-8').split('\n'), 1):
                if l.strip():
                    json.loads(l)
        elif path.endswith('.js') and shutil.which('node'):
            with tempfile.NamedTemporaryFile(suffix='.js', delete=False) as t:
                t.write(data); n = t.name
            try:
                r = subprocess.run(['node', '--check', n], capture_output=True, text=True)
                if r.returncode:
                    return r.stderr.strip().split('\n')[-1][:200]
            finally:
                os.unlink(n)
    except Exception as e:
        return f'{type(e).__name__}: {str(e)[:160]}'
    return None


def run_gate():
    """build + validate in a scratch copy. -> (ok, output)"""
    g = CFG.get('gate', {})
    if not g.get('enabled') or not all(os.path.exists(os.path.join(ROOT, c[-1])) for c in g['commands']):
        return True, 'gate skipped'
    tmp = tempfile.mkdtemp(prefix='gate-')
    try:
        shutil.copytree(ROOT, tmp + '/r', ignore=shutil.ignore_patterns('.git', 'drop', '__pycache__'))
        outp = ''
        for cmd in g['commands']:
            c = [sys.executable if cmd[0] == 'python' else cmd[0], *cmd[1:]]
            r = subprocess.run(c, cwd=tmp + '/r', capture_output=True, text=True, timeout=g.get('timeout_s', 300))
            outp += f'$ {" ".join(cmd)}\n{r.stdout[-1500:]}{r.stderr[-1500:]}\n'
            if r.returncode:
                return False, outp
        return True, outp
    except Exception as e:
        return False, f'gate error: {e}'
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# ------------------------------------------------------------------ applying one drop
def apply(d, baseline_ok):
    res = dict(name=d['name'], status='failed', reason='', added=[], modified=[], unchanged=[], skipped=[], rejected=[], touched_build=False)
    if d['kind'] == 'orphan':
        res['reason'] = 'MESSAGE.txt with nothing to apply (add the files, or delete it)'; return res
    subject = body = None; allow = []
    if d['msgfile']:
        subject, body, allow = parse_message(open(os.path.join(DROP, d['msgfile']), encoding='utf-8', errors='replace').read())
    if CFG.get('require_message', True) and not subject:
        want = d['name'][:-4] + '.txt' if d['kind'] == 'zip' else 'MESSAGE.txt'
        res['reason'] = f'no commit message: add drop/{want} (first line = what changed and why)'; return res
    if not subject:
        subject = f'Apply drop: {d["name"]}'; body = ''
    try:
        ents, rej = entries_of(d)
    except Exception as e:
        res['reason'] = f'cannot read drop: {e}'; return res
    res['rejected'] = [f'{n} ({why})' for n, why in rej]
    todo = []
    for path, data in ents:
        if match(path, CFG['never']):
            res['rejected'].append(f'{path} (protected: drops may never change this)'); continue
        if not allowed(path):
            res['rejected'].append(f'{path} (outside the allowed folders)'); continue
        full = os.path.join(ROOT, path)
        exists = os.path.exists(full)
        if exists and match(path, CFG['no_overwrite']) and not match(path, allow) and path not in allow:
            res['skipped'].append(f'{path} (add-only file; put "ALLOW: {path}" in the message to overwrite)'); continue
        if exists and open(full, 'rb').read() == data:
            res['unchanged'].append(path); continue
        err = syntax_error(path, data)
        if err:
            res['reason'] = f'syntax check failed for {path}: {err}'; return res
        todo.append((path, data, exists))
    if not todo and not res['unchanged'] and not res['skipped']:
        res['reason'] = 'nothing usable in this drop' + (' (everything was rejected)' if res['rejected'] else ''); return res
    # write
    backup = {}
    for path, data, exists in todo:
        full = os.path.join(ROOT, path); os.makedirs(os.path.dirname(full), exist_ok=True)
        backup[path] = open(full, 'rb').read() if exists else None
        open(full, 'wb').write(data)
        (res['modified'] if exists else res['added']).append(path)
    def revert():
        for p, old in backup.items():
            f = os.path.join(ROOT, p)
            if old is None:
                os.path.exists(f) and os.remove(f)
            else:
                open(f, 'wb').write(old)
    if todo and any(p.startswith(('data/', 'scripts/')) for p, _, _ in todo):
        ok, outp = run_gate()
        if not ok and baseline_ok:
            revert(); res['added'], res['modified'] = [], []
            res['reason'] = 'build/validate failed with this drop applied (the repository passed before it):\n' + outp[-1800:]; return res
        if not ok:
            say('  (repository did not validate before this drop either; not blocking)')
    # commit
    touched = res['added'] + res['modified']
    res['touched_build'] = any(any(p.startswith(x) for x in CFG.get('dispatch_when_touching', [])) for p in touched)
    git('add', '--', *touched) if touched else None
    for f in d['files']:
        git('rm', '-q', '--ignore-unmatch', '--', 'drop/' + f)
        full = os.path.join(DROP, f)
        os.path.exists(full) and os.remove(full)
    msg = subject + ('\n\n' + body if body else '')
    lines = [f'  + {p}' for p in res['added']] + [f'  ~ {p}' for p in res['modified']]
    if res['skipped']:
        lines += [f'  skipped: {s}' for s in res['skipped']]
    if res['rejected']:
        lines += [f'  rejected: {s}' for s in res['rejected']]
    msg += '\n\nApplied from drop/' + d['name'] + (' by ' + UP_NAME) + '\n' + '\n'.join(lines)
    env = dict(os.environ, GIT_COMMITTER_NAME=BOT[0], GIT_COMMITTER_EMAIL=BOT[1])
    git('-c', f'user.name={BOT[0]}', '-c', f'user.email={BOT[1]}', 'commit', '-q', '--allow-empty', '--author', f'{UP_NAME} <{UP_MAIL}>', '-m', msg, env=env)
    res['status'] = 'applied'
    return res


def push():
    if NOPUSH:
        return True
    branch = git('rev-parse', '--abbrev-ref', 'HEAD').strip()
    for k in range(6):
        r = subprocess.run(['git', 'push', 'origin', f'HEAD:{branch}'], cwd=ROOT, capture_output=True, text=True)
        if r.returncode == 0:
            return True
        say(f'  push attempt {k + 1} failed: {r.stderr.strip().splitlines()[-1] if r.stderr.strip() else "?"}; rebasing')
        subprocess.run(['git', 'pull', '--rebase', '-q', 'origin', branch], cwd=ROOT)
        time.sleep(2 * (k + 1))
    return False


def main():
    drops = collect()
    if not drops:
        say('Nothing in drop/ to apply.'); return 0
    say(f'## Applying {len(drops)} drop(s)\n')
    baseline_ok, _ = run_gate()
    say(f'Repository validates before changes: {"yes" if baseline_ok else "NO (the gate will only warn)"}\n')
    results = []
    for d in drops:
        say(f'### {d["name"]}')
        try:
            r = apply(d, baseline_ok)
        except Exception as e:  # never leave a half-applied tree
            git('reset', '-q', '--hard', 'HEAD', check=False); git('clean', '-fdq', '--', 'scripts', 'data', 'tests', check=False)
            r = dict(name=d['name'], status='failed', reason=f'unexpected error: {e}', added=[], modified=[], unchanged=[], skipped=[], rejected=[], touched_build=False)
        results.append(r)
        if r['status'] == 'applied':
            say(f'- applied: {len(r["added"])} added, {len(r["modified"])} modified, {len(r["unchanged"])} unchanged')
        else:
            say(f'- **FAILED, nothing changed:** {r["reason"]}')
        for k, lab in (('skipped', 'skipped'), ('rejected', 'rejected')):
            for s in r[k]:
                say(f'  - {lab}: {s}')
        say()
    applied = [r for r in results if r['status'] == 'applied']
    if applied and not push():
        say('**Push failed after retries; commits were made locally only.**'); open('drop-dispatch.txt', 'w').write('no'); return 2
    open('drop-dispatch.txt', 'w').write('yes' if any(r['touched_build'] for r in applied) else 'no')
    sm = os.environ.get('GITHUB_STEP_SUMMARY')
    if sm:
        open(sm, 'a', encoding='utf-8').write('\n'.join(log_md) + '\n')
    return 1 if any(r['status'] != 'applied' for r in results) else 0


if __name__ == '__main__':
    sys.exit(main())
