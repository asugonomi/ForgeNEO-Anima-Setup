"""Run the staged manager, keeping the active installation unchanged until commit."""
from pathlib import Path
import os
import shutil
import sys

def upgrade(root):
    source=Path(__file__).resolve().parent
    if root.exists():
        if not (root/'.setup-v1').is_file():
            raise ValueError("Not a managed ForgeNEO-Anima installation.")
    else:
        # An empty installation is restartable even if package retrieval is interrupted.
        root.mkdir()
        (root/'.setup-v1').write_text('1',encoding='ascii')
    if not (root/'python').exists():
        from tempfile import TemporaryDirectory
        with TemporaryDirectory(dir=root) as stage:
            p=Path(stage)/'python'
            shutil.copytree(source/'python',p)
            p.rename(root/'python')
    sys.argv[1:]=['bootstrap',str(root),*sys.argv[2:]]
    import manager
    return manager.main()

if __name__=='__main__':
    sys.exit(upgrade(Path(sys.argv[1]).resolve()))

