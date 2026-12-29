"""Compare the public Zenodo release to the frozen GWOSC file. Standard library.
Requires network access to the public repository. Does not extract or write files.
"""
if not __debug__:
    raise SystemExit("Run without -O or PYTHONOPTIMIZE")
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.error import HTTPError, URLError
import hashlib,io,json,tarfile
def load(url,limit=1024*1024):
    with urlopen(Request(url,headers={'User-Agent':'D0-Validation/1.0 (research; source metadata)'}),timeout=90) as resp:
        assert resp.status==200
        data=resp.read(limit+1)
        assert len(data)<=limit
        return data
def sha(b):return hashlib.sha256(b).hexdigest()
m=json.loads(Path('05_EXPERIMENTS/GWOSC/gwosc_manifest.json').read_bytes())
doi='10.5281/zenodo.25386521'
z=json.loads(load('https://zenodo.org/api/records/25386521'))
d=json.loads(load('https://api.datacite.org/dois/'+doi))['data']['attributes']
assert z['doi']==d['doi']==doi
assert d['titles'][0]['title']==z['metadata']['title']==m['source_name']
assert z['metadata']['publication_date']=='2026-12-18' and z['metadata']['version']==d['version']==m['version']=='v25'
print(z['metadata']['title'],z['metadata']['publication_date'],m['version'],doi,flush=True)
item,=z['files'];size=item['size']
assert m['archive_bytes']==size==23091200
assert m['download_url']=='https://zenodo.org/records/25386521/files/'+item['key']
assert item['links']['self']=='https://zenodo.org/api/records/25386521/files/'+item['key']+'/content'
for url in [m['download_url'],item['links']['self']]:
    try:archive=load(url,size)
    except (HTTPError,URLError,TimeoutError) as e:print(url,e,flush=True);continue
    print(url,flush=True)
    break
else:raise RuntimeError('Release unavailable')
assert len(archive)==size and sha(archive)==m['archive_sha256']
assert 'md5:'+hashlib.md5(archive,usedforsecurity=False).hexdigest()==item['checksum']
print('Archive',size,'bytes',sha(archive),item['checksum'],flush=True)
with tarfile.open(fileobj=io.BytesIO(archive),mode='r:*') as t:
    member,=[f for f in t.getmembers() if f.name==m['archive_member']]
    assert member.isfile() and member.size<size
    b=t.extractfile(member).read()
    assert sha(b)==m['sha256'] and len(json.loads(b)['events'])==m['event_count']==492
    print(member.name,len(b),'bytes',sha(b))
cache=Path(m['local_path'])
if cache.exists():
    assert cache.read_bytes()==b
    print('Byte-for-byte cache match, 492 events')
else:print('Archive member hash confirmed, no local copy supplied')
