"""Refresh only the AutoCast runtime. Never import or run downloaded code."""
import http.client
import time
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import zipfile
from datetime import datetime, timezone, timedelta

from verify_release import verify, check, digest, sha

ROOT = Path(__file__).resolve().parents[1]
REPO = 'asugonomi/ForgeNEO-Anima-Setup'
UPSTREAM = 'asugonomi/forge-autocast'
PREFIX = 'extensions/forge-autocast/'
BAT = 'Install-ForgeNEO.bat'
EXT = 'extensions-ui.zip'
SUMS = 'SHA256SUMS.txt'
ASSETS = {BAT, EXT, SUMS, 'setup.zip', 'forge-ui.zip', 'python-common.zip', 'ForgeNEO-LoRA.exe'}
CHANGED = ['manifest.json', 'files.json', 'provenance.json']
DOCS = ['BASELINE.md', 'CHANGELOG.md', 'RELEASE.md']


def command(*args):
    return subprocess.check_output(args, text=True).strip()


def api(path):
    return json.loads(command('gh', 'api', 'repos/' + path))


def read(name):
    return json.loads((ROOT / name).read_bytes())


def write(name, data):
    path = ROOT / name
    newline = '\r\n' if b'\r\n' in path.read_bytes() else '\n'
    path.write_text(data, encoding='utf8', newline=newline)


def pin(m):
    return next(x for x in m['repos'] if x['path'] + '/' == PREFIX)


def runtime(repo, rev):
    git = ['git', '-C', repo]
    tree = {}
    for line in command(*git, 'ls-tree', '-r', rev, '--', 'forge_autocast', 'javascript',
                        'scripts', 'LICENSE', 'PROVENANCE.md', 'metadata.ini', 'style.css').splitlines():
        info, name = line.split('\t')
        check(info.startswith(('100644 blob ', '100755 blob ')), 'Not a regular file')
        check(re.fullmatch(r'(?:forge_autocast|scripts)/(?:\w+/)*\w+\.py|javascript/[\w.-]+\.js|LICENSE|PROVENANCE\.md|metadata\.ini|style\.css', name), name)
        data = subprocess.check_output([*git, 'show', rev + ':' + name])
        if name.endswith('.py'):
            compile(data, name, 'exec')
        if name.endswith('.js'):
            subprocess.run(['node', '--check'], input=data, check=True)
        tree[name] = data
    check({'scripts/forge_autocast_ui.py', 'forge_autocast/__init__.py', 'metadata.ini', 'LICENSE',
           'PROVENANCE.md', 'style.css'} <= tree.keys(), 'Incomplete runtime')
    check(len({n.lower() for n in tree}) == len(tree), 'Windows path collision')
    check(sha(tree['LICENSE']) == read('files.json')[PREFIX + 'LICENSE'], 'Review license change')
    return {PREFIX + n: data for n, data in tree.items()}


def subset(index):
    return {k: v for k, v in index.items() if k.startswith(PREFIX)}


def replace(index, new):
    for key in subset(index):
        del index[key]
    index.update(new)


def repack(src, dst, blobs):
    with zipfile.ZipFile(src) as old, zipfile.ZipFile(dst, 'w') as new:
        for name in old.namelist():
            if not name.startswith(PREFIX):
                new.writestr(zipfile.ZipInfo(name), old.read(name), zipfile.ZIP_DEFLATED, 5)
        for name in sorted(blobs):
            new.writestr(zipfile.ZipInfo(name), blobs[name], zipfile.ZIP_DEFLATED, 5)


def build(old, out, blobs, rev, version):
    verify(old)
    spec = read('manifest.json')
    files = read('files.json')
    prov = read('provenance.json')
    size = len(files)
    previous = spec['version']
    prior_id = spec['id']
    previous_rev = pin(spec)['commit']
    stamp = datetime.now(timezone(timedelta(hours=9)))
    day = f'anima-{stamp:%Y%m%d}'
    sequence = int(prior_id.split('.')[-1]) + 1 if prior_id.startswith(day + '.') else 1
    spec.update(version=version, id=f'{day}.{sequence}')
    hashes = {n: sha(b) for n, b in sorted(blobs.items())}
    check(not subset(prov['patches']), 'AutoCast has local patches')
    replace(files, hashes)
    replace(prov['assets'], {n: h for n, h in hashes.items() if n.endswith(('.js', '.css'))})
    pin(spec).update(commit=rev, files=len(hashes), tree=sha(json.dumps(hashes, sort_keys=True).encode()))
    out.mkdir()
    repack(old / EXT, out / EXT, blobs)
    next(x for x in spec['code'] if x['name'] == EXT).update(sha=digest(out / EXT), size=(out / EXT).stat().st_size)
    for n, data in zip(CHANGED, (spec, files, prov)):
        write(n, json.dumps(data, ensure_ascii=False, indent=2) + '\n')
    for n in ('forge-ui.zip', 'python-common.zip', 'ForgeNEO-LoRA.exe'):
        shutil.copyfile(old / n, out / n)
    # Retain the verified Windows executables and embedded Python byte-for-byte.
    with zipfile.ZipFile(old / 'setup.zip') as src, zipfile.ZipFile(out / 'setup.zip', 'w') as dst:
        owned = json.loads(src.read('setup-files.json'))
        updated = {n: (ROOT / n).read_bytes() for n in CHANGED}
        owned.update({n: sha(b) for n, b in updated.items()})
        updated['setup-files.json'] = json.dumps(owned, indent=2).encode()
        for n in src.namelist():
            dst.writestr(zipfile.ZipInfo(n), updated[n] if n in updated else src.read(n), zipfile.ZIP_DEFLATED, 6)
    bat = (old / BAT).read_bytes().replace(previous.encode(), version.encode())
    bat = bat.replace(digest(old / 'setup.zip').encode(), digest(out / 'setup.zip').encode())
    (ROOT / BAT).write_bytes(bat)
    (out / BAT).write_bytes(bat)
    (out / SUMS).write_text(''.join(digest(out / n) + '  ' + n + '\n' for n in sorted(ASSETS - {SUMS})), encoding='ascii', newline='\n')
    verify(out)
    url = f'https://github.com/{UPSTREAM}/compare/{previous_rev}...{rev}'
    notes = f"""## {version} · {spec['id']} · {stamp:%Y-%m-%d}

[Forge AutoCast]({url}) を更新しました。Forgeを終了し、ForgeNEO-Update.exe の 1 または 2 で更新できます。

Updated Forge AutoCast. Close Forge and select 1 or 2 in ForgeNEO-Update.exe.
"""
    head = read_text('RELEASE.md').split('## ', 1)[0]
    write('RELEASE.md', head.replace(previous, version) + notes)
    intro, tail = read_text('CHANGELOG.md').split('\n\n', 1)
    write('CHANGELOG.md', intro + '\n\n' + notes + '\n' + tail)
    base = read_text('BASELINE.md')
    base = base.replace(f'# {previous} · {prior_id}', f"# {version} · {spec['id']}", 1)
    base = base.replace(f'{size:,}ファイル', f'{len(files):,}ファイル')
    base = base.replace(previous_rev, rev).replace(previous_rev[:8], rev[:8])
    base = base.replace('新しい ' + chr(96) + previous + chr(96), '新しい ' + chr(96) + version + chr(96))
    write('BASELINE.md', base)
    capture = read_text('tools/capture.py')
    capture = capture.replace(f"VERSION='{previous}'", f"VERSION='{version}'").replace(prior_id, spec['id'])
    write('tools/capture.py', capture)


def read_text(name):
    return (ROOT / name).read_text(encoding='utf8')


def all_assets(release):
    return {x['name']: x.get('digest') for x in release['assets'] if x['state'] == 'uploaded'}


def validate(release, expected):
    check(all_assets(release) == expected and len(release['assets']) == len(ASSETS), 'Release digest mismatch')


def upload(draft, path):
    # Use the ID in the creation response. The tag and list APIs can lag behind.
    conn = http.client.HTTPSConnection('uploads.github.com', timeout=420)
    try:
        with path.open('rb') as stream:
            conn.request('POST', f"/repos/{REPO}/releases/{draft['id']}/assets?name={path.name}",
                         body=stream, headers={
                             'Authorization': 'Bearer ' + os.environ['GH_TOKEN'],
                             'User-Agent': 'ForgeNEO-Anima-Setup',
                             'Content-Type': 'application/octet-stream',
                             'Content-Length': str(path.stat().st_size),
                         })
        response = conn.getresponse()
        check(response.status == 201, f'{path.name}: HTTP {response.status}')
        return json.loads(response.read())
    finally:
        conn.close()


def publish(release, tag, commit):
    check(release['draft'] and release['tag_name'] == tag, 'Unexpected draft')
    check(command('git', 'ls-remote', 'origin', 'refs/heads/main').split()[0] == commit, 'main changed')
    result = json.loads(command('gh', 'api', '-X', 'PATCH', f"repos/{REPO}/releases/{release['id']}",
                                '-f', 'target_commitish=' + commit, '-F', 'draft=false', '-f', 'make_latest=true'))
    check(not result['draft'] and result['tag_name'] == tag, 'Publication failed')
    print('Published', tag, commit)


def main(tmp):
    check(os.environ.get('GITHUB_REPOSITORY') == REPO, 'Unexpected repository')
    spec = read('manifest.json')
    current = spec['version']
    latest = api(REPO + '/releases/latest')
    head = command('git', 'rev-parse', 'HEAD')
    if current != latest['tag_name']:
        # A previous run may have pushed the verified commit just before publication.
        msg = command('git', 'log', '-1', '--format=%B')
        check(msg.startswith(f'Sync Forge AutoCast {pin(spec)["commit"]} for {current}\n\n'), 'Manual release pending')
        expected = json.loads(msg.split('\n\n', 1)[1])
        draft = next(r for r in api(REPO + '/releases') if r['tag_name'] == current)
        validate(draft, expected)
        publish(draft, current, head)
        return
    releases = api(REPO + '/releases')
    pending = [r for r in releases if r['draft'] and r['name'] and ' — Forge AutoCast ' in r['name']]
    rev = api(UPSTREAM + '/git/ref/heads/main')['object']['sha']
    check(re.fullmatch('[0-9a-f]{40}', rev), 'Bad revision')
    # Resume our own interrupted draft at its original SHA even if upstream advanced.
    if pending:
        check(len(pending) == 1, 'Multiple pending releases')
        match = re.search(r'compare/[0-9a-f]{40}\.\.\.([0-9a-f]{40})', pending[0]['body'] or '')
        check(match, 'Review existing draft')
        rev = match[1]
        check(api(UPSTREAM + '/compare/' + rev + '...main')['status'] in ('identical', 'ahead'), 'Unmerged revision')
    if rev == pin(spec)['commit']:
        print('Already current')
        return
    repo = tmp / 'upstream'
    command('git', 'init', '-q', '--bare', repo)
    command('git', '-C', repo, 'fetch', '--depth=1', '--no-tags', 'https://github.com/' + UPSTREAM + '.git', rev)
    blobs = runtime(repo, rev)
    if subset(read('files.json')) == {k: sha(b) for k, b in blobs.items()}:
        print('No runtime changes')
        return
    major, minor, patch = current.split('.')
    version = f'{major}.{minor}.{int(patch)+1}'
    old, out = tmp / 'old', tmp / 'out'
    expected = all_assets(latest)
    check(set(expected) == ASSETS, 'Review changes to release assets')
    command('gh', 'release', 'download', current, '--dir', old)
    for n in ASSETS:
        check('sha256:' + digest(old / n) == expected[n], n)
    build(old, out, blobs, rev, version)
    pins = {n: 'sha256:' + digest(out / n) for n in ASSETS}
    title = 'ForgeNEO Anima Setup ' + version + ' — Forge AutoCast ' + rev[:8]
    command('git', 'add', '--', *CHANGED, BAT, *DOCS, 'tools/capture.py')
    command('git', '-c', 'core.whitespace=cr-at-eol', 'diff', '--cached', '--check')
    command('git', '-c', 'user.name=github-actions[bot]', '-c',
            'user.email=41898282+github-actions[bot]@users.noreply.github.com',
            'commit', '-m', f'Sync Forge AutoCast {rev} for {version}', '-m', json.dumps(pins, sort_keys=True))
    commit = command('git', 'rev-parse', 'HEAD')
    check(not command('git', 'ls-remote', 'origin', 'refs/tags/' + version), 'Tag already exists')
    notes = read_text('RELEASE.md').split('## ', 1)[1]
    drafts = [r for r in releases if r['tag_name'] == version]
    if drafts:
        draft = drafts[0]
        check(draft['draft'] and draft['name'] == title and draft['body'].splitlines()[2:] == notes.rstrip().splitlines()[2:], 'Unrelated draft')
    else:
        draft = json.loads(command('gh', 'api', '-X', 'POST', 'repos/' + REPO + '/releases',
                                   '-f', 'tag_name=' + version, '-f', 'target_commitish=main',
                                   '-F', 'draft=true', '-f', 'name=' + title, '-f', 'body=' + notes))
    endpoint = REPO + '/releases/' + str(draft['id'])
    check(draft['draft'] and draft['tag_name'] == version and draft['name'] == title, 'Wrong draft')
    if draft['body'].strip() != notes.strip():
        command('gh', 'api', '-X', 'PATCH', 'repos/' + endpoint, '-f', 'body=' + notes)
    for name in sorted(ASSETS):
        if all_assets(draft).get(name) == pins[name]:
            continue
        for asset in draft['assets']:
            if asset['name'] == name:
                command('gh', 'api', '-X', 'DELETE', f"repos/{REPO}/releases/assets/{asset['id']}")
        saved = upload(draft, out / name)
        check(saved['state'] == 'uploaded' and saved['digest'] == pins[name], name)
        print('Verified', name, flush=True)
    for attempt in range(6):
        draft = api(endpoint)
        if all_assets(draft) == pins:
            break
        time.sleep(2 ** attempt)
    validate(draft, pins)
    command('git', 'push', 'origin', 'HEAD:refs/heads/main')
    publish(draft, version, commit)


if __name__ == '__main__':
    os.chdir(ROOT)
    with tempfile.TemporaryDirectory() as folder:
        main(Path(folder))
