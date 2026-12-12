"""Offline verification of a built release and, optionally, its installed files."""
import hashlib
import json
from pathlib import Path
import sys
import zipfile

SOURCE = Path(__file__).resolve().parents[1]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def check(ok, label):
    if not ok:
        raise ValueError(label)


def verify(folder, installed=None):
    setup = folder/'setup.zip'
    batch = (folder/'Install-ForgeNEO.bat').read_bytes()
    check(batch == (SOURCE/'Install-ForgeNEO.bat').read_bytes(), 'BAT')
    check(digest(setup).encode() in batch, 'setup.zip hash')
    with zipfile.ZipFile(setup) as z:
        spec = json.loads(z.read('manifest.json'))
        lock = json.loads(z.read('runtime.json'))
        files = json.loads(z.read('files.json'))
        owned = json.loads(z.read('setup-files.json'))
        for name, expected in owned.items():
            check(sha(z.read(name)) == expected, name)
            if not name.endswith('.exe'):
                check(digest(SOURCE/name) == expected, name)
        check(sha(z.read('python/python313.dll')) == lock['pythonDll'], 'Python')
        check(sha(z.read('ForgeNEO-LoRA.exe')) == digest(folder/'ForgeNEO-LoRA.exe'), 'LoRA')
        check(('/download/'+spec['version']+'/setup.zip').encode() in batch, 'release')
        changes = json.loads(z.read('provenance.json'))
        for name, (_, after) in changes['patches'].items():
            check(files[name] == after, name)
        for name, expected in changes['assets'].items():
            check(files[name] == expected, name)
        owned['setup-files.json'] = sha(z.read('setup-files.json'))
    actual = {}
    for item in [*spec['code'], lock['common']]:
        path = folder/item['name']
        check(path.stat().st_size == item['size'] and digest(path) == item['sha'], path)
        with zipfile.ZipFile(path) as z:
            items = {n: sha(z.read(n)) for n in z.namelist()}
            check(len(items) == len(z.namelist()), 'Duplicate paths')
            if item == lock['common']:
                check(sha(json.dumps(items, sort_keys=True).encode()) == lock['recordTree'], 'RECORD')
            else:
                check(not actual.keys() & items.keys(), 'Overlapping archives')
                actual.update(items)
    check(actual == files, 'Forge or extensions')
    print(spec['id'], len(files), 'source files,', len(changes['assets']), 'frontend assets,',
          lock['common']['files'], 'common files verified')
    if installed:
        deployed = json.loads((installed/'state/deployment.json').read_bytes())
        check(deployed['id'] == spec['id'] and deployed['repos'] == spec['repos'], 'Release mismatch')
        owned.update({'forge/'+k: v for k,v in files.items()})
        for name, expected in deployed['files'].items():
            check(owned[name] == expected == digest(installed/name), name)
        for n in sorted(owned.keys() - deployed['files'].keys()):
            print('Excluded by installation plan (check retained data):', n)
        print(len(deployed['files']), 'installed files verified')


if __name__ == '__main__':
    verify(*map(Path, sys.argv[1:]))
