"""Read-only local lookup. No network, no execution of discovered files."""
from pathlib import Path
from zipfile import ZipFile, BadZipFile
import os, sys
import audit

def find(folder):
    names={'eligible_ids_min50.csv','text_cleaning_v2.py','validation_lock.json','refit_v3.py','audit.py'}
    for root,dirs,files in os.walk(folder):
        dirs[:]=[x for x in dirs if not x.startswith('.') and x not in ('node_modules','venv','__pycache__')]
        if Path(root).resolve()==Path(__file__).resolve().parent:
            dirs.clear()
            continue
        for f in files:
            p=Path(root)/f
            if p.is_symlink(): continue
            if f in names or ('hit' in f.lower() and f.lower().endswith(('.py','.ipynb'))):
                print('Local candidate:',p)
            if f.lower().endswith('.zip') and any(x in f.lower() for x in ('hit','seminar','alephbert')):
                try:
                    with ZipFile(p) as archive:
                        hits=[n for n in archive.namelist() if Path(n).name in names]
                    print('Archive:',p, 'matches:',hits[:8])
                except (OSError,BadZipFile): print('Unreadable:',p)

if __name__=='__main__':
    print('Archived AP and CI. Other metrics computed from counts.')
    audit.run()
    print('Looking for historical project files locally. Nothing is uploaded.')
    for folder in sys.argv[1:] or ['~/Downloads','~/Desktop','~/PycharmProjects']:
        find(Path(folder).expanduser())
    print('Done. Candidate names do not establish identity or correctness.')
