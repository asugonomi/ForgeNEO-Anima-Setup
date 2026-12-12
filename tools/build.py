"""Build BAT + setup.zip with the hash-verified v1.3 launcher binaries and matching CPython."""
from pathlib import Path
import zipfile,hashlib,json,sys
S=Path(__file__).resolve().parents[1]
def sha(b):return hashlib.sha256(b).hexdigest()
def build(bootstrap, dest):
    if sha(bootstrap.read_bytes())!='26e593a47833ab85087924fc4202e4c11b3eb293ab08f81818111466e7a22b3e':
        raise ValueError('Use the original v1.3.0 setup.zip')
    manifest=json.loads((S/'manifest.json').read_bytes())
    lock=json.loads((S/'runtime.json').read_bytes())
    dest.mkdir(parents=True,exist_ok=True)
    for item in [*manifest['code'],lock['common']]:
        with (dest/item['name']).open('rb') as f:
            assert hashlib.file_digest(f,'sha256').hexdigest()==item['sha']
    files={n:(S/n).read_bytes()for n in ('manager.py','gpu.py','updater.py','upgrade_setup.py','ignavia.json','amd-build.txt','runtime.json','manifest.json','files.json','legacy.json','hardware.json','provenance.json','defaults/config.json','defaults/ui-config.json')}
    with zipfile.ZipFile(bootstrap)as z:
        assert sha(z.read('python/python313.dll'))==lock['pythonDll']
        for n in z.namelist():
            if n.startswith('python/') or n.endswith('.exe'):files[n]=z.read(n)
    payload={k:sha(v)for k,v in files.items()if not k.startswith('python/')}
    files['setup-files.json']=json.dumps(payload,indent=2).encode()
    # The copy of this checksum list is also required for menu-based redetection.
    (dest/'ForgeNEO-LoRA.exe').write_bytes(files['ForgeNEO-LoRA.exe'])
    with zipfile.ZipFile(dest/'setup.zip','w') as z:
        for n,b in sorted(files.items()):
            z.writestr(zipfile.ZipInfo(n),b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
    h=sha((dest/'setup.zip').read_bytes())
    text=(S/'tools/install.template').read_text(encoding='utf-8-sig').replace('@SHA@',h).replace('@TAG@',manifest['version'])
    for folder in (dest,S):
        (folder/'Install-ForgeNEO.bat').write_bytes(text.replace('\n','\r\n').encode())
    print(manifest['version'],h)
if __name__=='__main__':
    build(*map(Path,sys.argv[1:]))

