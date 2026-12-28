# usage: seal.py <App.app/Contents>. Checks every file of an app against its signature (used on a half-installed Unity).
import plistlib,sys,os,hashlib
from concurrent.futures import ThreadPoolExecutor
c=sys.argv[1]; f=plistlib.load(open(c+'/_CodeSignature/CodeResources','rb'))['files2']
def chk(kv):
    k,v=kv; p=os.path.join(c,k)
    if isinstance(v,dict) and 'symlink' in v: return None if os.path.islink(p) and os.readlink(p)==v['symlink'] else k
    if isinstance(v,dict) and 'hash2' in v:
        h=hashlib.sha256()
        with open(p,'rb') as fh:
            for b in iter(lambda: fh.read(1<<20), b''): h.update(b)
        return None if h.digest()==v['hash2'] else k
    return ('nested',k)
with ThreadPoolExecutor(8) as x: r=[i for i in x.map(chk,f.items()) if i]
n=[i[1] for i in r if isinstance(i,tuple)]; b=[i for i in r if isinstance(i,str)]
print(len(f),'sealed; bad',len(b),b[:10],'; nested code',n[:20]); sys.exit(bool(b))
