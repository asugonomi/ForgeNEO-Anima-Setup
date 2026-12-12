"""Capture only installed distribution files under purelib, never a virtualenv."""
from pathlib import Path
import sys, sysconfig, json, hashlib, re, zipfile, importlib.metadata as meta
from urllib.parse import urlparse

SOURCE = Path(__file__).resolve().parents[1]
def digest(data):
    return hashlib.sha256(data).hexdigest()

def pack(folder):
    assert sys.version_info[:3] == (3, 13, 15) and sysconfig.get_platform() == 'win-amd64'
    root = Path(sysconfig.get_path("purelib")).resolve()
    names = sorted(set(d.name for d in meta.distributions()), key=str.lower)
    files, inventory = {}, {}
    for name in names:
        d = meta.distribution(name)
        if name == 'pip':
            import pip
            d = next(i for i in meta.distributions() if i.name == name and i.version == pip.__version__)
        record = d.read_text('RECORD')
        if record is None:
            raise RuntimeError(name)
        s = inventory[name] = dict(version=d.version, source='installed RECORD', installer=(d.read_text("INSTALLER") or '').strip())
        direct = json.loads(d.read_text('direct_url.json') or '{}')
        if direct:
            url = urlparse(direct['url'])
            assert url.netloc == 'github.com' and not url.query
            s.update(source=direct['url'], sha=direct['archive_info']['hashes']['sha256'])
        if name in ('torch','torchvision','llama_cpp_python','nvidia-ml-py'):
            s['backend'] = True
            continue
        for item in d.files:
            path = d.locate_file(item).resolve()
            if not path.is_relative_to(root) or path.suffix in ('.pyc','.pyo') or '__pycache__' in path.parts:
                continue
            if not path.is_file():
                print('missing RECORD member',item)
                continue
            n = path.relative_to(root).as_posix()
            if '/.git/' in n or path.name in ('.env','auth.json','credentials.json'):
                raise ValueError(n)
            files[n] = path
    assert inventory['torch']['version']=='2.11.0+cu130' and inventory['torchvision']['version']=='0.26.0+cu130'
    index = {}
    archive = folder / 'python-common.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        for n,p in sorted(files.items()):
            body = p.read_bytes()
            if re.search(rb'(?i)(?:users[\\/]+%s[\\/]|[a-z]:[\\/]+easyforgeneo[\\/])' % re.escape(Path.home().name.encode()),body):
                raise ValueError('private path: '+n)
            index[n] = digest(body)
            z.writestr(zipfile.ZipInfo(n),body,compress_type=zipfile.ZIP_DEFLATED,compresslevel=5)
    with archive.open('rb') as stream:
        asset = dict(name=archive.name, sha=hashlib.file_digest(stream,'sha256').hexdigest(),size=archive.stat().st_size,files=len(files))
    spec = dict(python='3.13.15',abi='cp313-win_amd64',packages=inventory,common=asset,recordTree=digest(json.dumps(index,sort_keys=True).encode()))
    target=SOURCE/'runtime.json'
    pinned=json.loads(target.read_bytes())
    for key in ('python','abi','packages','recordTree'):
        if pinned[key]!=spec[key]:
            raise ValueError('Source changed. Review the lock and platform pins: '+key)
    if pinned['common']!=asset:
        raise ValueError('Archive differs from the release. Check Python and zlib versions.')
    print(len(inventory),asset)
if __name__=='__main__':
    pack(Path(sys.argv[1]))

