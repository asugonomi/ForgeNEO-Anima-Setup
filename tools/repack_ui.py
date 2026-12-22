"""Rebuild v1.4.4 UI archives from the verified v1.4.3 archives and pinned AutoCast source."""
import hashlib
import json
from pathlib import Path
import shutil
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
BASE = {
    'forge-ui.zip': '7b990ee04fd0800e67fbbbba3c47c16f3a561950caa536ffdaf5e9e3547a66a5',
    'extensions-ui.zip': '887a91120cf18216983920f4d1bd44430b4ba620930abb542b1d9d9b58b91b78',
}
PREFIX = 'extensions/forge-autocast/'


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def repack(previous, output, autocast):
    if previous.resolve() == output.resolve():
        raise ValueError('Keep the original archives in a separate directory')
    files = json.loads((ROOT / 'files.json').read_bytes())
    manifest = json.loads((ROOT / 'manifest.json').read_bytes())
    for name, expected in BASE.items():
        if digest(previous / name) != expected:
            raise ValueError('Expected v1.4.3 ' + name)
    output.mkdir(parents=True, exist_ok=True)
    for name in BASE:
        shutil.copyfile(previous / name, output / name)
    with zipfile.ZipFile(output / 'extensions-ui.zip', 'a') as archive:
        for key in sorted(files):
            if not key.startswith(PREFIX):
                continue
            data = (autocast / key.removeprefix(PREFIX)).read_bytes()
            if hashlib.sha256(data).hexdigest() != files[key]:
                raise ValueError('Unexpected file content ' + key)
            archive.writestr(zipfile.ZipInfo(key), data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=5)
    for item in manifest['code']:
        if digest(output / item['name']) != item['sha']:
            raise ValueError('Archive mismatch ' + item['name'])


if __name__ == '__main__':
    repack(*map(Path, sys.argv[1:]))
