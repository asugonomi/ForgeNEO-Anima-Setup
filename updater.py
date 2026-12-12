"""Pinned deployment. The journal covers both the manager and all active code."""
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
import tempfile
import time
import uuid
import zipfile
from manager import (ROOT, SOURCE, STATE, FORGE, MANIFEST, REPO, say, read, write,
                     digest, download, unpack, run, release_asset)

ACTIVE = STATE / "transaction.json"
INDEX = STATE / "deployment.json"


def safe(root, name):
    rel = PurePosixPath(name)
    if not name or rel.is_absolute() or '..' in rel.parts or ':' in name or '\\' in name:
        raise ValueError(name)
    p = root / rel
    if p.resolve() != p.absolute():
        raise ValueError("管理ファイルに外部リンクがあります / Link: " + name)
    return p


def stamp(p):
    return digest(p) if p.is_file() else None


def replace(p, src):
    p.parent.mkdir(exist_ok=True, parents=True)
    temp = p.with_name('.setup-' + uuid.uuid4().hex)
    try:
        shutil.copyfile(src, temp)
        os.replace(temp, p)
    finally:
        temp.unlink(missing_ok=True)


def restore(folder, journal, interrupted):
    # Also check the complete undo set before changing even one file.
    pending = []
    for name, before, after in reversed(journal):
        p = safe(ROOT, name)
        actual = stamp(p)
        if actual == before:
            continue
        if actual != after:
            raise RuntimeError("復元を保留 / File changed: " + name)
        backup = safe(folder / "old", name)
        if before and stamp(backup) != before:
            raise RuntimeError("破損したバックアップ / Bad backup: " + name)
        pending.append((p, backup, before, after))
    for p, backup, before, after in pending:
        if stamp(p) != after:
            raise RuntimeError("File changed during recovery: " + p.name)
        if before:
            replace(p, backup)
        else:
            p.unlink(missing_ok=True)
    (folder / "restored").touch()
    ACTIVE.unlink(missing_ok=True)
    say("中断した更新を復旧しました。" if interrupted else "更新を取り消しました。起動し直してください。")


def recover():
    if ACTIVE.is_file():
        folder = safe(ROOT / 'backups', read(ACTIVE))
        restore(folder, read(folder / "journal.json"), True)


def rollback():
    recover()
    for path in sorted((ROOT / 'backups').glob('release-*/journal.json'), reverse=True):
        if (path.parent / 'restored').exists() or not (path.parent / 'committed').exists():
            continue
        journal = read(path)
        if any(n == 'state/installed.json' and before is None for n,before,_ in journal):
            say("新規導入の前に戻す更新履歴はありません。")
            return
        # On restart recover() will also finish an interrupted undo.
        for n, before, after in journal:
            if stamp(safe(ROOT,n)) not in (before,after):
                raise RuntimeError("復元を保留 / File changed: " + n)
        write(ACTIVE, path.parent.name)
        restore(path.parent, journal, False)
        return
    say("復元できる更新履歴はありません。")


def commit(changes):
    if not changes:
        return
    ident = 'release-' + str(time.time_ns())
    folder = ROOT / "backups" / ident
    folder.mkdir(parents=True)
    rows = []
    for n, before, after, src in changes:
        p = safe(ROOT,n)
        if stamp(p) != before or (after and stamp(src) != after):
            raise RuntimeError('変更を検出 / Concurrent change: '+n)
        if before:
            backup = safe(folder / "old",n)
            backup.parent.mkdir(exist_ok=True,parents=True)
            shutil.copyfile(p,backup)
            if digest(backup) != before:
                raise IOError(n)
        rows.append([n,before,after])
    write(folder/'journal.json',rows)
    write(ACTIVE,ident)
    try:
        for n, before, after, src in changes:
            target = safe(ROOT,n)
            if stamp(target) != before:
                raise RuntimeError('Concurrent change: '+n)
            if src is None:
                target.unlink()
            else:
                replace(target,src)
            if stamp(target) != after:
                raise IOError(n)
        (folder/'committed').touch()
        ACTIVE.unlink()
    except BaseException:
        recover()
        raise


def mutable(n):
    return (any(part in n for part in ('/wildcards/','/storage/','/tags/','/presets/','/random_res_config/'))
            and not n.endswith(('.py','.js','.mjs','.css'))) or n.endswith(('/presets.json','/translate_apis.json'))


def plan(stage):
    """Never infer ownership from an extension name or a repository date."""
    legacy = read(SOURCE/'legacy.json')
    previous = read(INDEX) if INDEX.exists() else {}
    baseline = previous.get('files',{})
    if not previous and (ROOT/'manifest.json').is_file():
        old = read(ROOT/'manifest.json')
        if old.get('version','v1.0.0') not in ('v1.0.0','v1.0.1','v1.1.0','v1.2.0','v1.3.0'):
            raise RuntimeError("Unknown deployment without ownership record")
    targets = read(SOURCE/'setup-files.json')
    targets['setup-files.json']=digest(SOURCE/'setup-files.json')
    targets.update({'forge/'+n:h for n,h in read(SOURCE/'files.json').items()})
    owned = dict(targets)
    changes = []
    conflicts = []
    if not previous and (STATE/'installed.json').is_file():
        baseline = {n:values[0] for n,values in legacy.items() if n.startswith('forge/')}
    for n in sorted(set(baseline)|set(targets)):
        h = targets.get(n)
        # Existing custom dictionaries, storage and externally linked data are never replaced.
        if mutable(n) and (ROOT/n).exists():
            local = ROOT/n
            linked = local.resolve()!=local.absolute()
            current = None if linked else stamp(local)
            if not linked and current == h:
                continue
            # Only an intact shipped dictionary can be advanced automatically.
            if linked or not (h and current and current==baseline.get(n) and '/tags/' in n):
                owned.pop(n,None)
                say("利用者データを保持 / Preserved: "+n)
                continue
        p = safe(ROOT,n)
        actual = stamp(p)
        if actual == h:
            continue
        if actual and actual != baseline.get(n) and (previous or actual not in legacy.get(n,[])):
            conflicts.append(n)
            continue
        if h is None and (not actual or mutable(n)):
            continue
        src = (stage/n if n.startswith("forge/") else SOURCE/n) if h else None
        changes.append((n,actual,h,src))
    if conflicts:
        for n in conflicts:
            say('競合 / Local or unknown version: '+n)
        raise RuntimeError("変更ファイルがあるため全体を保留しました。バックアップと差分を確認してください。")
    return changes, owned


def install(stage, backend, slot, device, prepared):
    changes, files = prepared
    needed = {n[6:] for n,_,h,_ in changes if h and n.startswith('forge/')}
    for item in MANIFEST['code']:
        extensions = item['name'].startswith('extensions')
        wanted = {n for n in needed if n.startswith(('extensions/','extensions-disabled/'))==extensions}
        if not wanted:
            continue
        cached = release_asset(item)
        with zipfile.ZipFile(cached) as z:
            for n in sorted(wanted):
                path=safe(stage/'forge', n)
                path.parent.mkdir(exist_ok=True,parents=True)
                with z.open(n) as src,path.open('xb') as dst:
                    shutil.copyfileobj(src,dst,1024*1024)
                if digest(path)!=files['forge/'+n]:
                    raise ValueError(n)
                if n.endswith('.py'):
                    compile(path.read_bytes(),n,'exec')
    info = dict(id=MANIFEST['id'],version=MANIFEST['version'],repos=MANIFEST['repos'],files=files)
    records = {
        'state/runtime-'+backend+'.json':slot,
        'state/backend.json':backend, 'state/device.json':device,
        'state/revisions.json':{r['path']:r['commit'] or r['tree'] for r in MANIFEST['repos']},
        'state/deployment.json':info, 'state/installed.json':MANIFEST['version'],
        '.setup-'+MANIFEST['version']:MANIFEST['id']
    }
    if backend=='cpu':
        records['state/cpu-manual.json']=True
    for n,obj in records.items():
        p=stage/n
        write(p,obj)
        before,after=stamp(safe(ROOT,n)),digest(p)
        if before!=after:
            changes.append((n,before,after,p))
    say(f"配布構成 / {MANIFEST['id']}    {len(changes)} changes")
    commit(changes)


def update(extensions):
    """Both launcher menu entries resolve the same public release, never upstream heads."""
    import urllib.request
    with urllib.request.urlopen(f'https://api.github.com/repos/{REPO}/releases/latest', timeout=30) as response:
        release=json.load(response)
    tag=release['tag_name']
    if not re.fullmatch(r'v\d+\.\d+\.\d+',tag) or release.get('prerelease'):
        raise ValueError('Not a stable release')
    version=lambda s:tuple(map(int,s[1:].split('.')))
    if version(tag)<=version(MANIFEST['version']):
        say('現在の配布構成が最新です / Already current.')
        return
    item=next(a for a in release['assets'] if a['name']=='setup.zip')
    alg, value=(item.get('digest') or ':').split(':',1)
    if alg!='sha256' or not re.fullmatch('[a-f0-9]{64}',value):
        raise ValueError('Cannot verify release. Use the new BAT.')
    cached=ROOT/'downloads'/('setup-'+tag+'.zip')
    download(dict(size=item['size'],sha=value,url=f'https://github.com/{REPO}/releases/download/{tag}/setup.zip'),cached)
    with tempfile.TemporaryDirectory(dir=ROOT/'temp') as tmp:
        stage=Path(tmp)
        unpack(cached,stage)
        if read(stage/'manifest.json')['version']!=tag:
            raise ValueError('Wrong release')
        # The parent manager retains its session lock until this child exits.
        run([stage/'python/python.exe','-E','-s','-B','-X','utf8',stage/'upgrade_setup.py',ROOT,'--held'])


