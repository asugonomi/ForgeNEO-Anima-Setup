"""Run in the candidate runtime. Require a real device and the selected build."""
import json
import re
import platform
import sys
from pathlib import Path


def canonical(name):
    return re.sub('[^a-z0-9]','',re.sub(r'\((?:R|TM)\)','',name,flags=re.I).lower())


def match(backend, name, arch, wanted, cuda, hip):
    if backend.startswith('rocm-'):
        return bool(hip) and not cuda and arch.split(':')[0] == backend[5:] and canonical(name)==canonical(wanted)
    if backend.startswith('cu'):
        return not hip and cuda == {'cu130':'13.0','cu126':'12.6'}[backend] and canonical(name)==canonical(wanted)
    return backend=='cpu' or backend=='xpu' and canonical(name)==canonical(wanted)


def candidates(controllers, build, hw):
    result = []
    for entry in controllers:
        name = entry['Name'] or ''
        driver = entry.get('DriverVersion','')
        if not driver or not re.fullmatch(r'\d+(\.\d+){2,}',driver) or entry.get('ConfigManagerErrorCode',0)!=0:
            continue
        if 'nvidia' in name.lower():
            result += [(0,'cu130',name),(2,'cu126',name)]
        elif re.search(r'Intel.*(Arc|Graphics)',name,re.I):
            result.append((3 if 'Arc' in name else 4,'xpu',name))
        elif build >= hw['windowsBuild']:
            for row in hw['gpus']:
                if row['tier']=='candidate' and re.fullmatch(row['pattern'],re.sub(r'\(TM\)','',name,flags=re.I).strip(),re.I):
                    result.append((1,'rocm-'+row['arch'],name))
                    break
    return list(dict.fromkeys((b,n) for _,b,n in sorted(result,key=lambda x:x[0])))


def probe(backend,wanted,lock):
    import importlib.metadata as meta
    if platform.python_version()!=lock['python'] or sys.maxsize<2**32 or platform.machine().lower() not in ('amd64','x86_64'):
        raise RuntimeError('Python ABI mismatch')
    installed={canonical(d.name):d.version for d in meta.distributions()}
    for name,spec in lock['packages'].items():
        if not spec.get('backend') and installed.get(canonical(name))!=spec['version']:
            raise RuntimeError('Dependency mismatch: '+name)
    versions=lock['variants'][backend]
    for name,v in versions['packages'].items():
        if installed.get(canonical(name))!=v:
            raise RuntimeError('Backend dependency mismatch: '+name)
    import torch, torchvision
    from torchvision.ops import nms
    kind='cpu' if backend=='cpu' else 'xpu' if backend=='xpu' else 'cuda'
    default={'backend':backend,'hip':torch.version.hip,'cuda':torch.version.cuda,'torch':torch.__version__,'vision':torchvision.__version__}
    dev=getattr(torch,kind)
    failures=[]
    for index in range(1 if kind=='cpu' else dev.device_count()):
        name='CPU' if kind=='cpu' else dev.get_device_name(index)
        arch=''
        if kind=='cuda':
            props=dev.get_device_properties(index)
            arch=props.gcnArchName if torch.version.hip else f'sm_{props.major}{props.minor}'
        if not match(backend,name,arch,wanted,torch.version.cuda,torch.version.hip):
            failures.append([index,name,arch,'driver/device mismatch'])
            continue
        try:
            d='cpu' if kind=='cpu' else f'{kind}:{index}'
            a=torch.ones((8,8),device=d)
            if (a@a).sum().item()!=512 or nms(torch.tensor([[0.,0.,1.,1.]],device=d),torch.ones(1,device=d),0.5).tolist()!=[0]:
                raise RuntimeError("GPU math / NMS failed")
            if '--launch' not in sys.argv:
                import gradio, cv2, fastapi, dynamicprompts, ultralytics, llama_cpp
            print("DEVICE="+json.dumps(dict(default,index=index,name=name,arch=arch)))
            return
        except Exception as exc:
            failures.append([index,name,arch,str(exc)])
    raise RuntimeError(f'GPU probe failed: {wanted}, {default}, {failures}')


if __name__=='__main__':
    probe(sys.argv[1],sys.argv[2],json.loads(Path(sys.argv[3]).read_bytes()))

