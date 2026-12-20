"""Rebuild the v1.4.1 UI archives using the public v1.4.0 ZIPs and checked-in sources."""
import hashlib
from pathlib import Path
import json
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
BASE = {
    'forge-ui.zip': 'b8e8df069d4ee58cf57bb4ba17dd986e45f198b64bbe450fd872fb9e35ce3a98',
    'extensions-ui.zip': 'bfd2ea083f3ed7931130fc47e9cce405ab4cd7be3ed308a30bcf8abf8347f341',
}


def repack(previous, output):
    if previous.resolve() == output.resolve():
        raise ValueError('Keep the original archives in a separate directory')
    files = json.loads((ROOT / 'files.json').read_bytes())
    output.mkdir(parents=True, exist_ok=True)
    for name, digest in BASE.items():
        with (previous / name).open('rb') as stream:
            if hashlib.file_digest(stream, 'sha256').hexdigest() != digest:
                raise ValueError('Expected v1.4.0 ' + name)
        extensions = name == 'extensions-ui.zip'
        with zipfile.ZipFile(previous / name) as archive, zipfile.ZipFile(output / name, 'w') as dest:
            for key, expected in sorted(files.items()):
                if key.startswith(('extensions/', 'extensions-disabled/')) != extensions:
                    continue
                if key.startswith('extensions/forge-uwqhd-layout/'):
                    data = (ROOT / 'local-extensions' / key.removeprefix('extensions/')).read_bytes()
                else:
                    override = ROOT / 'ui-overrides' / key
                    data = override.read_bytes() if override.is_file() else archive.read(key)
                if hashlib.sha256(data).hexdigest() != expected:
                    raise ValueError('Unexpected file content ' + key)
                dest.writestr(zipfile.ZipInfo(key), data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=5)
        print('Rebuilt', name, flush=True)


if __name__ == '__main__':
    repack(*map(Path, sys.argv[1:]))
