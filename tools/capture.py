"""Build an allowlisted distribution from a live installation and verified v1 archives."""
from pathlib import Path
import hashlib,zipfile,json,subprocess,sys,re,os
from collections import defaultdict
S=Path(__file__).resolve().parents[1]
VERSION='v1.4.10'
def sha(data): return hashlib.sha256(data).hexdigest()
def write(n,obj):
    (S/n).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def git(d,*args):
    return subprocess.check_output(['git','-C',d,*args])
def collect(root,legacy,output):
    wide = 'forge-uwqhd-layout'
    layout_files = {'extensions/'+wide+'/'+p for p in ('javascript/uwqhd-layout.js', 'style.css')}
    old={}
    history=defaultdict(list)
    setup=zipfile.ZipFile(legacy/'v1.3.0-setup.zip')
    manifest=json.loads(setup.read('manifest.json'))
    if wide not in manifest['localExtensions']:
        manifest['localExtensions'].insert(manifest['localExtensions'].index('forge-video-studio'), wide)
    if not all((root/n).is_file() for n in layout_files):
        raise ValueError('Missing wide layout files')
    for entry in manifest['assets'][:2]:
        path=legacy/('v1.0.0-'+entry['name'])
        with path.open('rb') as f: assert hashlib.file_digest(f,'sha256').hexdigest()==entry['sha']
        with zipfile.ZipFile(path) as z:
            for n in z.namelist():
                old[n]=sha(z.read(n))
                history['forge/'+n].append(old[n])
    for path in sorted(legacy.glob('v*-setup.zip')):
        with zipfile.ZipFile(path) as z:
            for n in z.namelist():
                if n.startswith('python/') or n.endswith('/'):continue
                h=sha(z.read(n))
                if h not in history[n]:history[n].append(h)
    write('legacy.json',history)
    conf=json.loads((root/'config.json').read_bytes())
    defaults=json.loads(setup.read('defaults/config.json'))
    # Keep portable model references and output destinations. Never capture private prompts.
    for k in ['disabled_extensions','dp_wildcard_manager_no_sort','anima_show_shift','tac_dimUsedTags','tac_selectUsedTag','tac_formatMode','tac_formatTrailingComma','forge_unet_storage_dtype_moss']:
        if k in conf:defaults[k]=conf[k]
    defaults['forge_additional_modules_moss']=[]
    write('defaults/config.json',defaults)
    ui=json.loads(setup.read('defaults/ui-config.json'))
    local=json.loads((root/'ui-config.json').read_bytes())
    for n in ui:
        if n.endswith('/visible') and isinstance(local.get(n),bool):ui[n]=local[n]
    write('defaults/ui-config.json',ui)
    # The previous distribution is the public data allowlist, not the code baseline.
    include={n for n in old if (root/n).is_file()}
    include.add('tmp/gradio_themes/Taithrah_Minimal.json')
    repos=[]; owners={}; head={}; changes={}; extra={}
    for d in [root]+[d for group in ('extensions','extensions-disabled') for d in sorted((root/group).iterdir())if d.is_dir()]:
        path=d.relative_to(root).as_posix()
        spec=dict(path=path,enabled=d.name not in conf['disabled_extensions'] and d.parent.name!='extensions-disabled')
        if (d/'.git').exists():
            raw=git(d,'remote','get-url','origin').decode().strip()
            url=re.sub('^.*github.com[:/]','https://github.com/',raw).split('?')[0]
            if not re.fullmatch(r'https://github.com/[\w.-]+/[\w.-]+',url):raise ValueError(path)
            spec.update(url=url,branch=git(d,'branch','--show-current').decode().strip() or 'detached',commit=git(d,'rev-parse','HEAD').decode().strip())
            files=git(d,'ls-tree','-rz','HEAD').split(b'\0')
            for x in filter(None,files):
                info,name=x.decode().split('\t',1)
                if name.startswith(('.git','.vscode','models/','.pre-commit')) or '/.git' in name or name.endswith(('.backup.json','demo.zip','.pyc')):continue
                if d.name == 'forge-autocast' and not (name.startswith(('forge_autocast/', 'scripts/', 'javascript/')) or name in ('LICENSE', 'PROVENANCE.md', 'metadata.ini', 'style.css')):
                    continue
                p=d/name;n=p.relative_to(root).as_posix()
                if not p.is_file(): continue
                head[n]=info.split()[-1]
                include.add(n)
        else:
            if d.name not in manifest['localExtensions']:raise ValueError(path)
            spec.update(url=None,commit=None,branch=None)
            for p in d.rglob('*'):
                if not p.is_file() or set(p.parts)&{'logs','__pycache__'} or p.suffix in ('.bak','.log','.pyc'):continue
                n=p.relative_to(root).as_posix()
                if n not in old and n not in layout_files and p.name!='.gitignore':raise ValueError('Review additional local source: '+n)
                include.add(n)
        owners[path]=d
        repos.append(spec)
    extra['extensions/sd-webui-prompt-all-in-one-neo/src/package-lock.json']=(S/'tools/aio-package-lock.json').read_bytes()
    include.update(extra)
    index={};deploy={};transforms={};per=defaultdict(dict)
    def read(n):
        if n in extra:return extra[n]
        data=(root/n).read_bytes()
        out=data
        if n.endswith('plus_data/SOURCE.json'):
            j=json.loads(data);j.pop('source_directory',None)
            out=json.dumps(j,ensure_ascii=False,indent=2).encode()
        if n.endswith('/forge_video_studio.py'):
            out=re.sub(rb"Path\('[A-Za-z]:/EasyForgeNeo/Model'\)",b"ROOT.parents[1] / 'models'",data)
        if n.endswith(('.txt','.md','.json')):
            out=re.sub(rb'(?i)[A-Z]:[\\/]+(?:EasyForgeNeo|comfyui)(?:[\\/]+sd-webui-forge-neo)?',b'FORGE_ROOT',out)
            if n.endswith('.json') and out!=data:json.loads(out)
        if out!=data:transforms[n]={'input':sha(data),'distributed':sha(out)}
        if re.search(rb'(?i)(?:Users[\\/]+[^\\/:\s]+[\\/]|[A-Z]:[\\/]+EasyForgeNeo|[A-Z]:[\\/]+comfyui|ghp_[0-9A-Za-z]{32,}|hf_[A-Za-z0-9]{32,}|BEGIN [A-Z ]*PRIVATE KEY-----)',out):raise ValueError('Review path or credential: '+n)
        if n.startswith('extensions/') and n.split('/')[1] in manifest['localExtensions']:
            local=S/'local-extensions'/n[len('extensions/'):]
            local.parent.mkdir(parents=True,exist_ok=True)
            local.write_bytes(out)
        return out
    manifest.update(version=VERSION,id='anima-20261225.2',repos=repos,assets=manifest['assets'][2:-1])
    manifest.pop('localBaseline',None)
    manifest['code']=[]
    for ext,archive in [(False,'forge-ui.zip'),(True,'extensions-ui.zip')]:
        p=output/archive
        with zipfile.ZipFile(p,'w')as z:
            for n in sorted(include):
                if n.startswith(('extensions/','extensions-disabled/'))!=ext:continue
                assert not re.search(r'(?i)(^|/)(\.env|logs|__pycache__|\.git|history\..*\.json|favorite\..*\.json|tag_frequency\.db|node_modules|temp|venv)(/|$)',n),n
                data=read(n);h=sha(data)
                owner='/'.join(n.split('/')[:2])if ext and n.count('/')>1 else '.'
                if owner not in owners:raise ValueError(n)
                index[n]=h;per[owner][n]=h
                if n.endswith(('.js','.mjs','.css','.js.map')):deploy[n]=h
                if n in head:
                    raw=(root/n).read_bytes()
                    def blob(v):return hashlib.sha1(b'blob '+str(len(v)).encode()+b'\0'+v).hexdigest()
                    if head[n] not in (blob(raw),blob(raw.replace(b'\r\n',b'\n'))) or n in transforms:
                        orig=git(owners[owner],'cat-file','blob',head[n])
                        changes[n]=[sha(orig),h]
                else:changes[n]=[None,h]
                z.writestr(zipfile.ZipInfo(n),data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=5)
        with p.open('rb')as src:
            manifest['code'].append(dict(name=archive,sha=hashlib.file_digest(src,'sha256').hexdigest(),size=p.stat().st_size))
    for spec in repos:
        tree=per[spec['path']]
        spec.update(tree=sha(json.dumps(tree,sort_keys=True).encode()),files=len(tree),patch=sha(json.dumps({n:changes[n]for n in tree if n in changes},sort_keys=True).encode()))
    manifest['builtin']={p.name:p.name not in conf['disabled_extensions'] for p in sorted((root/'extensions-builtin').iterdir()) if p.is_dir()}
    write('files.json',index)
    write('provenance.json',dict(assets=deploy,patches=changes,portable=transforms))
    write('manifest.json',manifest)
    print(len(index),len(deploy),len(changes),list(transforms),manifest['code'])
if __name__=='__main__':
    collect(*map(Path,sys.argv[1:]))



