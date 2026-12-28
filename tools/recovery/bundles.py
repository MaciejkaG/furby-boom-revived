# usage: bundles.py. One-time step; needs work/oldbundles and work/ripout.
import os; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../work'))
# Reads each 2014 pack: finds its main asset (class, path id) and any embedded shader source.
import lzma,struct,os,re,json,glob
S='oldbundles/iPhone/'; out={}; sh={}
for p in sorted(glob.glob(S+'**/*.unity3d',recursive=True)):
    b=open(p,'rb').read(); assert b[:8] in(b'UnityWeb',b'UnityRaw')
    e=b.index(b'\0',b.index(b'\0',13)+1)+1; h=struct.unpack('>I',b[e+6-e%1:e+10])[0]
    h=next(struct.unpack('>I',b[x:x+4])[0] for x in range(e,e+12) if 40<=struct.unpack('>I',b[x:x+4])[0]<=128)
    d=b[h:] if b[:8]==b'UnityRaw' else lzma.LZMADecompressor(format=lzma.FORMAT_ALONE).decompress(b[h:])
    n=struct.unpack('>I',d[:4])[0]; o=4; files=[]
    for _ in range(n):
        e=d.index(b'\0',o); nm=d[o:e].decode(); off,sz=struct.unpack('>II',d[e+1:e+9]); files.append((nm,off,sz)); o=e+9
    nm,off,sz=files[0]; f=d[off:off+sz]
    ms,fs,ver,do=struct.unpack('>4I',f[:16]); assert ver==9,ver
    q=20; q=f.index(b'\0',q)+1; plat,cnt=struct.unpack('<iI',f[q:q+8]); q+=8
    def node(q):
        q=f.index(b'\0',q)+1; q=f.index(b'\0',q)+1; q+=20; c=struct.unpack('<I',f[q:q+4])[0]; q+=4
        for _ in range(c): q=node(q)
        return q
    for _ in range(cnt): q=node(q+4)
    q+=4; c=struct.unpack('<I',f[q:q+4])[0]; q+=4; objs={}
    for _ in range(c):
        pid,st,size,ty,cl,de=struct.unpack('<iIIiHH',f[q:q+20]); q+=20; objs[pid]=(do+st,size,cl)
    st,size,_=[v for v in objs.values() if v[2]==142][0]; a=f[st:st+size]
    k=0; L=struct.unpack('<I',a[:4])[0]
    main=struct.unpack('<iiii',a[-0-16:]) ; best=None
    # main asset = last (preloadIndex, preloadSize, fileID=0, pathID) whose pathID is a real object, after the container map
    def s(k):
        l=struct.unpack('<I',a[k:k+4])[0]; return a[k+4:k+4+l].decode(), k+4+(l+3&~3)
    name,k=s(0); np=struct.unpack('<I',a[k:k+4])[0]; k+=4+8*np; nc=struct.unpack('<I',a[k:k+4])[0]; k+=4; cont=[]
    for _ in range(nc): key,k=s(k); cont.append((key,struct.unpack('<iiii',a[k:k+16])[3])); k+=16
    pid=struct.unpack('<iiii',a[k:k+16])[3]
    o0,sz0,cl=objs[pid]
    r=f[o0:o0+sz0]
    if cl==1: nn=struct.unpack('<I',r[:4])[0]; j=4+12*nn+4; 
    else: j=0
    if cl==114: j=8+4+8   # go pptr, enabled, script pptr
    l=struct.unpack('<I',r[j:j+4])[0]; an=r[j+4:j+4+l].decode()
    out[os.path.relpath(p,S)[:-8]]=dict(cls=cl,name=an,pid=pid,container=[c[0] for c in cont][:3])
    for m in re.finditer(rb'Shader "([^"]+)"',f):
        ln=struct.unpack('<I',f[m.start()-4:m.start()])[0]; sh.setdefault(m[1].decode(),f[m.start():m.start()+ln].decode('utf8','replace'))
json.dump(out,open('../reference/bundles.json','w'),indent=0)
for n,t in sh.items():
    q='../reference/shaders/'+re.sub(r'[^\w.-]+','_',n)+'.txt'
    if not os.path.exists(q): open(q,'w').write(t); print('new shader',n,len(t))
import collections; print(len(out),collections.Counter(v['cls'] for v in out.values())); print(list(out.items())[:2], out['Playroom/env_playroom_fishtank'])
A='ripout/ExportedProject/Assets/AssetBundles/'; miss=[]
for k,v in out.items():
    d=A+k.lower().replace('/','__')+'.unity3d/'; w=v['name']+('.prefab' if v['cls']==1 else '.asset')
    if not os.path.exists(d+w): miss.append((k,w,[x for x in os.listdir(d) if x.endswith(('.prefab','.asset'))][:6]))
print('main file missing:',len(miss),miss[:8])
