# usage: scene.py <scene path inside port/Assets>. Lists renderers: active+enabled, path, materials<shaders>, position, scale.
import os; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../port/Assets'))
import re,sys,os,subprocess,glob
sc=sys.argv[1]; t=open(sc,errors='replace').read()
g={}
for r in subprocess.run(['grep','-rH','^guid:','--include=*.meta','.'],capture_output=True,text=True).stdout.split('\n'):
    if ':guid: ' in r: a,b=r.split(':guid: '); g[b.strip()]=a[2:-5]
docs={}
for m in re.finditer(r'--- !u!(\d+) &(-?\d+)[^\n]*\n(.*?)(?=\n--- |\Z)',t,re.S): docs[m[2]]=(m[1],m[3])
go={k:v[1] for k,v in docs.items() if v[0]=='1'}
name=lambda k:(re.search(r'm_Name: (.*)',go.get(k,''))or[0,'?'])[1]
tr={}
for k,(c,b) in docs.items():
    if c in('4','224'): tr[re.search(r'm_GameObject: \{fileID: (-?\d+)',b)[1]]=(k,re.search(r'm_Father: \{fileID: (-?\d+)',b)[1],b)
bytr={v[0]:k for k,v in tr.items()}
def path(o):
    p=[]
    while o and o in tr and len(p)<8: p.append(name(o)); o=bytr.get(tr[o][1])
    return '/'.join(p[::-1])
for k,(c,b) in docs.items():
    if c not in('23','137'): continue
    o=re.search(r'm_GameObject: \{fileID: (-?\d+)',b)[1]
    ms=re.findall(r'guid: (\w{32})',b.split('m_Materials:')[1].split('m_S')[0]) if 'm_Materials:' in b else []
    out=[]
    for x in ms:
        f=g.get(x,'?'+x); s=''
        if os.path.exists(f):
            q=re.search(r'm_Shader: \{fileID: (-?\d+)(?:, guid: (\w+))?',open(f).read()); s=os.path.basename(g.get(q[2],q[1]+':'+str(q[2])))
        out.append(os.path.basename(f)+'<'+s+'>')
    act=re.search(r'm_IsActive: (\d)',go[o])[1]; en=re.search(r'm_Enabled: (\d)',b)[1]
    pos=re.search(r'm_LocalPosition: (.*)',tr[o][2])[1]; sca=re.search(r'm_LocalScale: (.*)',tr[o][2])[1]
    print(act+en,path(o),out,pos,sca)
