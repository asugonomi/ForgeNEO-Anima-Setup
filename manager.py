"""Windows x64 Forge Neo distribution manager (Python 3.13)."""

import hashlib
import json
import msvcrt
import os
import platform
import re
import shutil
import subprocess
import sys
import time
import zipfile
from pathlib import Path

SOURCE = Path(__file__).resolve().parent
ROOT = Path(sys.argv[2]).resolve() if len(sys.argv)>2 and sys.argv[1]=='bootstrap' else SOURCE
RUNTIME = json.loads((SOURCE/'runtime.json').read_bytes())
FORGE = ROOT / "forge"
CACHE = ROOT / "downloads"
STATE = ROOT / "state"
REPO = "asugonomi/ForgeNEO-Anima-Setup"
MANIFEST = json.loads((SOURCE / "manifest.json").read_text("utf-8-sig"))
HW = json.loads((SOURCE / "hardware.json").read_text("utf-8-sig"))
RELEASE = f"https://github.com/{REPO}/releases/download/{MANIFEST['tag']}/"
BASE = "U-net/anima-base-v1.0.safetensors"
PY = ROOT / "python/python.exe"
LOG = None


def say(message):
    print(message, flush=True)
    if LOG:
        print(message, file=LOG, flush=True)


def read(path):
    return json.loads(path.read_text("utf-8-sig"))


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".new")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), "utf-8")
    tmp.replace(path)


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def run(args, *, cwd=ROOT, capture=False):
    args = list(map(str, args))
    if capture:
        return subprocess.check_output(
            args, cwd=cwd, encoding="utf-8", errors="replace"
        ).strip()
    with subprocess.Popen(
        args,
        cwd=cwd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        encoding="utf-8",
        errors="replace",
        bufsize=1,
    ) as proc:
        try:
            for line in proc.stdout:
                say(line.rstrip("\r\n"))
        except KeyboardInterrupt:
            try:
                proc.wait(timeout=12)
            except subprocess.TimeoutExpired:
                proc.terminate()
            raise
        if proc.wait():
            raise RuntimeError(f"{Path(args[0]).name} の終了コード {proc.returncode}")


def download(item, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    if (
        target.is_file()
        and target.stat().st_size == item.get("size", target.stat().st_size)
        and digest(target) == item["sha"]
    ):
        return
    tmp = target.with_suffix(target.suffix + ".part")
    curl = Path(os.environ["SystemRoot"]) / "System32/curl.exe"
    say(f"取得中  {target.name}")
    for attempt in range(3):
        if tmp.exists() and "size" in item and tmp.stat().st_size >= item["size"]:
            if tmp.stat().st_size == item["size"] and digest(tmp) == item["sha"]:
                break
            tmp.unlink()
        command = [
            str(curl),
            "-fLsS",
            "--retry",
            "3",
            "--connect-timeout",
            "20",
            "--speed-limit",
            "1024",
            "--speed-time",
            "120",
            "--proto",
            "=https",
            "--proto-redir",
            "=https",
            "-C",
            "-",
            "-o",
            str(tmp),
            item["url"],
        ]
        with subprocess.Popen(command) as transfer:
            while True:
                try:
                    status = transfer.wait(timeout=15)
                    break
                except subprocess.TimeoutExpired:
                    if tmp.exists() and item.get("size"):
                        with tmp.open("rb") as partial:
                            received = partial.seek(0, os.SEEK_END)
                        say(
                            f"  {target.name}  {received / item['size']:.0%}  ({received / 2**20:.0f} MiB)"
                        )
                except KeyboardInterrupt:
                    transfer.terminate()
                    raise
        if not status and digest(tmp) == item["sha"]:
            break
        if not status or status in (33, 36):
            tmp.unlink(missing_ok=True)
        if attempt == 2:
            raise RuntimeError(
                f"{target.name} の取得またはSHA-256照合に失敗しました。BATの再実行で再試行できます。"
            )
    tmp.replace(target)


def unpack(archive, dest, *, keep_existing=False):
    with zipfile.ZipFile(archive) as z:
        for entry in z.infolist():
            file = (dest / entry.filename).resolve()
            if (
                not file.is_relative_to(dest.resolve())
                or ":" in entry.filename
                or ".." in Path(entry.filename).parts
            ):
                raise ValueError(entry.filename)
            if entry.is_dir():
                file.mkdir(parents=True, exist_ok=True)
                continue
            if keep_existing and file.exists():
                continue
            file.parent.mkdir(parents=True, exist_ok=True)
            tmp = file.with_name(file.name + ".setup-part")
            with z.open(entry) as src, tmp.open("wb") as out:
                shutil.copyfileobj(src, out, 1 << 20)
            tmp.replace(file)


def asset(item):
    marker = STATE / (item["name"] + ".json")
    if marker.is_file() and read(marker) == item["sha"]:
        return
    cached = resolve(dict(item,url=RELEASE+item["name"]))
    say(f"展開中  {item['name']}")
    unpack(cached, FORGE, keep_existing=True)
    write(marker,item['sha'])
    if cached.parent==CACHE:
        cached.unlink(missing_ok=True)


def git_tool():
    git = shutil.which("git") or str(ROOT / "tools/git/cmd/git.exe")
    if not Path(git).is_file():
        item = HW["git"]
        zip_path = CACHE / "mingit.zip"
        download(dict(url=item["url"], sha=item["sha256"]), zip_path)
        unpack(zip_path, ROOT / "tools/git")
    os.environ["GIT_PYTHON_GIT_EXECUTABLE"] = git
    os.environ["GIT"] = git
    os.environ["PATH"] = str(Path(git).parent) + os.pathsep + os.environ["PATH"]
    return git


def resolve(item):
    """Prefer a hash-verified sibling release file. Never trust paths from a local cache."""
    for folder in (ROOT.parent, ROOT.parent/'offline'):
        p = folder/item['name']
        if p.is_file() and digest(p)==item['sha']:
            return p
    p=CACHE/item['name']
    download(item,p)
    return p


def release_asset(item):
    return resolve(dict(item,url=f"https://github.com/{REPO}/releases/download/{MANIFEST['version']}/{item['name']}"))


def gpu_candidates(cpu=False, saved=None):
    if cpu:
        return [('cpu','CPU')]
    ps=Path(os.environ['SystemRoot'])/'System32/WindowsPowerShell/v1.0/powershell.exe'
    script="$env:PSModulePath=$PSHOME+'\\Modules';[Console]::OutputEncoding=[Text.UTF8Encoding]::new($false);$ErrorActionPreference='Stop';ConvertTo-Json -InputObject @(Get-CimInstance Win32_VideoController|Select-Object Name,DriverVersion,ConfigManagerErrorCode) -Compress"
    devices=json.loads(run([ps,'-NoProfile','-NonInteractive','-Command',script],capture=True))
    build=sys.getwindowsversion().build
    say(f"Windows {build}, GPU: {devices}")
    import gpu
    choices=gpu.candidates(devices,build,HW)
    if not choices:
        raise RuntimeError("対応GPU・ドライバーが見つかりません。AMDはWindows 11 25H2、対応機種とAdrenalin 26.8.1を確認してください。CPUには自動移行しません。")
    if saved:
        choices.sort(key=lambda choice:choice!=saved)
    return choices


def envpython(slot):
    if not re.fullmatch(r'[a-zA-Z0-9_-]+',slot):
        raise ValueError("Invalid runtime slot")
    return ROOT/'runtimes'/slot/'Scripts/python.exe'


def probe(python,backend,name,*,launch=False):
    result=run([python,'-I','-B','-X','utf8', SOURCE/'gpu.py',backend,name,SOURCE/'runtime.json', *(['--launch'] if launch else [])],capture=True)
    device=json.loads(next(x[7:] for x in result.splitlines() if x.startswith('DEVICE=')))
    say(f"GPU / matmul + NMS OK  {device}")
    return device


def runtime_id(backend):
    spec=[RUNTIME['pythonDll'],RUNTIME['common']['sha'],RUNTIME['variants'][backend]]
    return hashlib.sha256(json.dumps(spec,sort_keys=True).encode()).hexdigest()


def build_backend(backend,slot):
    runtime=envpython(slot)
    target=runtime.parents[1]
    if target.exists():
        raise FileExistsError(target)
    if digest(PY.parent/'python313.dll')!=RUNTIME['pythonDll']:
        raise RuntimeError('Python 3.13.15 x64 mismatch. Reinstall using the BAT in an empty directory.')
    common=release_asset(RUNTIME['common'])
    run([PY,'-I','-B','-m','venv','--without-pip',target])
    # Only distribution records, in a new isolated venv. No inherited old site-packages.
    with zipfile.ZipFile(common) as z:
        for n in z.namelist():
            if n.startswith(('/','\\')) or ':' in n or '\\' in n or '..' in n.split('/'):
                raise ValueError(n)
        z.extractall(target/'Lib/site-packages')
    wheels=[resolve(m) for m in RUNTIME['variants'][backend]['files']]
    extra=['--build-constraint',SOURCE/'amd-build.txt'] if backend.startswith('rocm-') else ['--no-index']
    run([runtime,'-I','-B','-m','pip','--isolated','install','--disable-pip-version-check',
         '--no-compile','--no-cache-dir','--no-deps',*extra,*wheels])
    write(target/'distribution.json',runtime_id(backend))


def configure_backend(candidates):
    import uuid
    for backend,name in candidates:
        pointer=STATE/('runtime-'+backend+'.json')
        old=read(pointer) if pointer.exists() else None
        if old and (envpython(old).parents[1]/'distribution.json').exists() and read(envpython(old).parents[1]/'distribution.json')==runtime_id(backend):
            try:
                return backend,old,probe(envpython(old),backend,name)
            except (OSError, subprocess.CalledProcessError,RuntimeError) as exc:
                say(f"既存環境は保持します。演算テスト失敗 / {name}: {exc}")
        slot=backend+'-'+uuid.uuid4().hex[:10]
        try:
            say(f"別の実行環境を準備 / {name} {backend}")
            build_backend(backend,slot)
            return backend,slot,probe(envpython(slot),backend,name)
        except (OSError, subprocess.CalledProcessError,RuntimeError) as exc:
            say(f"{name} {backend} failed. Check driver and logs. {exc}")
            # Only the unique unpublished directory owned by this attempt.
            target=envpython(slot).parents[1]
            if target.exists() and target.resolve().parent==(ROOT/'runtimes').resolve() and target.resolve()==target.absolute():
                try:
                    shutil.rmtree(target)
                except OSError as cleanup:
                    say(str(cleanup))
    raise RuntimeError("演算環境の検証に失敗。GPUの型番・ドライバーとlogsを確認してください。CPUへの自動切替は行いません。")


def saved_backend():
    path=STATE/'device.json'
    if path.is_file():
        d=read(path)
        return d['backend'],d['name']
    if (STATE/'backend.json').is_file() and read(STATE/'backend.json')=='cpu' and (STATE/'cpu-manual.json').exists():
        return 'cpu','CPU'
    return None



def write_ignavia(source, output, metadata):
    # The published source has identical tensor data and predates the ModelSpec fields.
    size = int.from_bytes(source.read(8), "little")
    if not 0 < size <= 1024 * 1024:
        raise ValueError("Ignavia: invalid safetensors header")
    header = json.loads(source.read(size))
    header["__metadata__"].update(metadata)
    raw = json.dumps(header, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    raw += b" " * (-len(raw) % 8)
    output.write(len(raw).to_bytes(8, "little"))
    output.write(raw)
    shutil.copyfileobj(source, output, 4 * 1024 * 1024)


def install_ignavia():
    spec = read(ROOT / "ignavia.json")
    source = spec["source"]
    folder = FORGE / "models/Stable-diffusion/U-net/AnimaTools"
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / spec["name"]
    if target.exists():
        if digest(target) != spec["sha"]:
            raise ValueError(f"同名ファイルが異なります / File conflict: {target}")
        say("Ignavia は導入済みです / Already installed.")
        return
    legacy = folder / source["name"]
    cached = CACHE / "ignavia-source.bin"
    reuse = legacy.is_file() and digest(legacy) == source["sha"]
    temp = target.with_suffix(".safetensors.part")
    temp.unlink(missing_ok=True)
    needed = spec["size"]
    if not reuse and not (cached.is_file() and digest(cached) == source["sha"]):
        needed += source["size"]
    if shutil.disk_usage(folder).free < needed:
        raise OSError(f"空き容量不足 / Free space required: {needed / 2**30:.1f} GiB")
    if not reuse:
        download(source, cached)
    try:
        with (legacy if reuse else cached).open("rb") as src, temp.open("xb") as dst:
            write_ignavia(src, dst, spec["metadata"])
        if temp.stat().st_size != spec["size"] or digest(temp) != spec["sha"]:
            raise ValueError("Ignavia: SHA-256 mismatch")
        temp.rename(target)
    finally:
        temp.unlink(missing_ok=True)
    cached.unlink(missing_ok=True)
    say(f"追加完了。Forgeで選択してください / Select in Forge: {target.name}")


def sync_models():
    model = FORGE / "models/Stable-diffusion"
    for item in MANIFEST["hf"]:
        folder = (
            model / "U-net"
            if item["name"].startswith("anima-base")
            else FORGE
            / "models"
            / ("VAE" if "_vae" in item["name"] else "text_encoder")
        )
        ensure_model(item, folder / item["name"])
    for item in MANIFEST["tipo"]:
        ensure_model(item, FORGE / "extensions/z-tipo-extension/models" / item["name"])


def settings():
    for file in ("config.json", "ui-config.json"):
        target = FORGE / file
        if target.exists():
            continue
        source = SOURCE / "defaults" / file
        cfg = read(source)
        for k, v in list(cfg.items()):
            if isinstance(v, list):
                cfg[k] = [
                    str(FORGE / "models" / x[8:])
                    if isinstance(x, str) and x.startswith("@models/")
                    else x
                    for x in v
                ]
            elif isinstance(v, str) and re.match(r"(?i)^([a-z]:[\\/])", v):
                cfg[k] = (
                    str(FORGE / "outputs" / Path(v).name)
                    if k.startswith("outdir") or k.endswith("output_dir")
                    else ""
                )
        if file == "config.json":
            cfg.pop("sd_checkpoint_hash", None)
            cfg["sd_model_checkpoint"] = cfg["forge_checkpoint_anima"] = str(
                Path(BASE)
            )
        write(target, cfg)


def ensure_model(item,path):
    if path.exists():
        if digest(path)!=item['sha']:
            say('同名の利用者ファイルを保持 / Different local model: '+path.name)
            raise RuntimeError("標準モデルの同名ファイルが異なります。既存データは変更していません。")
        return
    path.parent.mkdir(exist_ok=True,parents=True)
    source=resolve(item)
    tmp=path.with_name('.model-'+os.urandom(8).hex())
    try:
        shutil.copyfile(source,tmp)
        if digest(tmp)!=item['sha']:
            raise ValueError(path.name)
        tmp.rename(path)
    finally:
        tmp.unlink(missing_ok=True)
    if source.parent==CACHE:
        source.unlink(missing_ok=True)


def install(*,cpu_requested=False,redetect=False):
    import updater, tempfile
    saved=saved_backend()
    cpu=cpu_requested or (not redetect and saved==('cpu','CPU'))
    if not (STATE/'installed.json').exists() and not any(STATE.glob('*.zip.json')) and shutil.disk_usage(ROOT).free<24*1024**3:
        raise OSError('24 GiB以上の空き容量が必要です。')
    choices=gpu_candidates(cpu,None if redetect else saved)
    git_tool()
    with tempfile.TemporaryDirectory(dir=ROOT/'temp') as folder:
        stage=Path(folder)
        prepared=updater.plan(stage)  # check conflicts before downloading any models
        selected,slot,device=configure_backend(choices)
        for item in MANIFEST['assets']:
            asset(item)
        sync_models()
        alias=FORGE/'models/Ultralytics'
        for src in (FORGE/'models/adetailer').rglob('*.pt'):
            dst=alias/src.relative_to(FORGE/'models/adetailer')
            if not dst.exists():
                dst.parent.mkdir(parents=True,exist_ok=True)
                try:
                    os.link(src,dst)
                except OSError:
                    shutil.copy2(src,dst)
        settings()
        updater.install(stage,selected,slot,device,prepared)
    say("セットアップ完了。ForgeNEO.exe をダブルクリックしてください。 / Setup complete. Open ForgeNEO.exe.")


def launch():
    git_tool()
    backend,name=saved_backend()
    python=envpython(read(STATE/('runtime-'+backend+'.json')))
    try:
        device=probe(python,backend,name,launch=True)
    except (RuntimeError,OSError,subprocess.CalledProcessError) as err:
        raise RuntimeError("演算テストに失敗しました。更新メニューの4でGPUを再検出できます。") from err
    flags=["--api","--skip-prepare-environment"]
    if backend!='cpu':
        if backend.startswith('rocm-'):
            os.environ['HIP_VISIBLE_DEVICES']=str(device['index'])
        elif backend=='xpu':
            os.environ['ZE_AFFINITY_MASK']=str(device['index'])
        else:
            flags+=['--gpu-device-id',str(device['index'])]


    if os.environ.get("FORGENEO_NO_BROWSER") != "1":
        flags.append("--autolaunch")
    else:
        os.environ["SD_WEBUI_RESTARTING"] = "1"
    if os.environ.get("FORGENEO_PORT"):
        flags.extend(["--port", str(int(os.environ["FORGENEO_PORT"]))])
    if backend == "cpu":
        flags += ["--cpu", "--force-fp32", "--skip-torch-cuda-test"]
    # The venv is selected explicitly for subprocesses spawned by extensions.
    os.environ["VIRTUAL_ENV"] = str(python.parents[1])
    os.environ["PATH"] = str(python.parent) + os.pathsep + os.environ["PATH"]
    run([python, "-u", "launch.py", *flags], cwd=FORGE)


def menu():
    from updater import update, rollback

    while True:
        say(
            "\n1  Forge本体を更新 / Update Forge"
            "\n2  拡張機能を更新 / Update extensions"
            "\n3  標準モデルを同期 / Sync standard models"
            "\n4  GPUを再検出 / Detect GPU"
            "\n5  ソフトウェア更新を1件戻す / Undo last update"
            "\n6  Ignaviaを追加（任意） / Install Ignavia (optional)"
            "\n0  終了 / Exit"
        )
        choice = input("番号を入力 / Choose a number > ").strip()
        if choice == "0":
            return
        if choice == "1":
            update(False)
            return
        if choice == "2":
            update(True)
            return
        if choice == "3":
            sync_models()
            say("モデル同期完了")
        if choice == "4":
            install(redetect=True)
        if choice == "5":
            rollback()
            return
        if choice == "6":
            if input("Ignavia を追加しますか？ / Install Ignavia? [y/N] ").strip().lower() in ("y", "yes"):
                install_ignavia()


def main():
    global LOG
    sys.modules["manager"] = sys.modules[__name__]
    for k in (
        "PYTHONPATH",
        "PYTHONHOME",
        "VIRTUAL_ENV",
        "COMMANDLINE_ARGS",
        "TORCH_COMMAND",
    ):
        os.environ.pop(k, None)
    os.environ.update(
        PYTHONNOUSERSITE="1",
        PYTHONUTF8="1",
        PYTHONIOENCODING="utf-8",
        PIP_CONFIG_FILE=os.devnull,
        GIT_TERMINAL_PROMPT="0",
        GRADIO_ANALYTICS_ENABLED="False",
        NO_COLOR="1",
        TEMP=str(ROOT / "temp"),
        TMP=str(ROOT / "temp"),
        HF_HOME=str(ROOT / "cache/huggingface"),
        TORCH_HOME=str(ROOT / "cache/torch"),
        YOLO_CONFIG_DIR=str(ROOT / "cache/ultralytics"),
        MPLCONFIGDIR=str(ROOT / "cache/matplotlib"),
    )
    for folder in [STATE, CACHE, ROOT / "logs", ROOT / "temp"]:
        folder.mkdir(exist_ok=True)
    action = sys.argv[1] if len(sys.argv) > 1 else "launch"
    with (
        (ROOT / "logs" / (time.strftime("%Y%m%d-%H%M%S") + "-" + action + ".log")).open(
            "a", encoding="utf-8"
        ) as f,
        (STATE / "session.lock").open("a+b") as lock,
    ):
        LOG = f
        lock.seek(0)
        try:
            if not (action=="bootstrap" and "--held" in sys.argv[3:]):
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            say("この環境を使用中です。起動または更新中のウィンドウを閉じてください。")
            return 2
        try:
            from updater import recover

            recover()
            if action in ("install","bootstrap"):
                install(cpu_requested="--cpu" in sys.argv[2:])
            elif not (STATE / "installed.json").exists():
                raise RuntimeError("先にInstall-ForgeNEO.batを実行してください。")
            elif action == "launch":
                launch()
            elif action == "update":
                menu()
            else:
                raise ValueError(action)
        except KeyboardInterrupt:
            say("中断しました。")
            return 130
        except Exception as err:
            import traceback

            traceback.print_exc(file=f)
            say(f"エラー　{err}\nログ　{f.name}")
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())


