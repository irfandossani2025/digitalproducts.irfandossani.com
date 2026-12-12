import json,subprocess,tempfile,urllib.request, re, os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlsplit
data=json.load(open('catalogue.json'))
def raw(url):
    u=url[url.rindex('https://'):]
    parts=urlsplit(u)
    assert parts.scheme=='https' and re.fullmatch(r'[a-z0-9-]+\.s3\.amazonaws\.com',parts.netloc),parts.netloc
    assert re.fullmatch(r'/[a-zA-Z0-9_./-]+\.(?:png|jpg|jpeg|webp)',parts.path,re.I),parts.path
    return u
def assets(p):
    key=p['url'].rsplit('/',1)[-1]
    allimg=list(dict.fromkeys(raw(u) for u in [p['cover'],*[m['url'] for m in p.get('media',[]) if m['kind']=='image']]))
    files=[]
    for i,u in enumerate(allimg):
        n=f'assets/products/{key}-{i+1}.webp'; path=Path('site')/n
        thumb=Path('site')/f'assets/products/{key}-{i+1}-sm.webp'
        if not path.exists() or not thumb.exists():
            try:
                with urllib.request.urlopen(u,timeout=15) as r:
                    cap=r.read(18_000_001)
                assert 1000<len(cap)<=18_000_000
                with tempfile.NamedTemporaryFile(suffix=Path(urlsplit(u).path).suffix) as f:
                    f.write(cap);f.flush()
                    for dest,dim in [(path,'1360x1360>'),(thumb,'540x540>')]:
                        subprocess.run(['magick',f.name+'[0]','-auto-orient','-strip','-resize',dim,'-quality','86',str(dest)],capture_output=True,check=True)
                print(key,i+1,path.stat().st_size,flush=True)
            except Exception as e:
                print('MEDIA ERROR',key,i+1,str(e),flush=True); continue
        files.append({'path':'/'+n,'small':'/'+str(thumb.relative_to('site')),'source':u})
    return key,files
with ThreadPoolExecutor(max_workers=8) as pool:
    results=dict(pool.map(assets,data))
Path('images.json').write_text(json.dumps(results,indent=2)+'\n')
print('Products',sum(bool(v) for v in results.values()),'Images',sum(map(len,results.values())))
