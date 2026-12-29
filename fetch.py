"""Download only the named post archive. Reject changes to the study snapshot."""
import hashlib, json, urllib.request
from pathlib import Path
from urllib.parse import quote
def fetch():
    path=Path('data/posts.zip')
    expected='9cd52f1a9a1d8a680417ce41a0800d89fe0a0c405bc23146188c3c3cbd44fcc4'
    if path.exists():
        data=path.read_bytes()
    else:
        with urllib.request.urlopen('https://api.github.com/repos/jschler/ILElectionData/git/trees/main?recursive=1',timeout=30) as r:
            tree=json.load(r)
        files=[i['path'] for i in tree['tree'] if i['path'].lower().endswith('allposts201811_202003.zip')]
        if len(files)!=1: raise SystemExit('Use the original course archive in data/posts.zip')
        with urllib.request.urlopen('https://raw.githubusercontent.com/jschler/ILElectionData/main/'+quote(files[0]),timeout=60) as r:
            data=r.read()
    if hashlib.sha256(data).hexdigest()!=expected: raise SystemExit('Archive differs from the frozen source')
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(data)
    return path
if __name__=='__main__':print(fetch())
