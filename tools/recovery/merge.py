# usage: merge.py. One-time step. DELETES and recreates OldBundles in the project.
import os; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../work'))
import os,re,json,hashlib,shutil,collections,uuid
R='ripout/ExportedProject/Assets/AssetBundles'; P='../port/Assets'; O=P+'/OldBundles'; REF=P+'/Resources/OldBundles'
rd=lambda p:open(p,encoding='utf8',errors='surrogateescape',newline='').read()
guid=lambda m:re.search(r'guid: (\w+)',m)[1]; shn=lambda p:re.search(r'Shader "([^"]+)"',rd(p))[1]
def key(p):
    m=re.sub(r'^(guid|timeCreated|  assetBundleName|  userData).*$','',rd(p+'.meta'),flags=re.M)
    return os.path.splitext(p)[1],hashlib.sha1(open(p,'rb').read()+m.encode('utf8','surrogateescape')).hexdigest()
portsh={}; seen={}
for r,_,f in os.walk(P):
    if r.startswith((O,REF)): continue
    for x in f:
        p=os.path.join(r,x)
        if x.endswith('.shader'): portsh[shn(p)]=guid(rd(p+'.meta'))
        elif x.endswith('.png'): seen.setdefault(key(p),guid(rd(p+'.meta')))
for d in(O,REF): shutil.rmtree(d,ignore_errors=True); os.makedirs(d)
remap={}; keep=[]; st=collections.Counter()
for r,_,f in os.walk(R):
    for x in sorted(f):
        if x.endswith('.meta'): continue
        p=os.path.join(r,x); g=guid(rd(p+'.meta'))
        if x.endswith('.shader'):
            n=shn(p)
            if n in portsh: remap[g]=portsh[n]; st['shader reused']+=1; continue
            portsh[n]=g; shutil.copy(p,P+'/Shader/'+x); shutil.copy(p+'.meta',P+'/Shader/'+x+'.meta'); st['shader new']+=1; continue
        if x.endswith('.png'):
            k=key(p)
            if k in seen: remap[g]=seen[k]; st['texture duplicate']+=1; continue
            seen[k]=g
        keep.append(p)
pat=re.compile(r'guid: (\w{32})')
for p in keep:
    q=O+'/'+os.path.relpath(p,R).replace('.unity3d/','/'); os.makedirs(os.path.dirname(q),exist_ok=True); shutil.copy(p+'.meta',q+'.meta')
    if p.endswith('.png'): shutil.copy(p,q)
    else: open(q,'w',encoding='utf8',errors='surrogateescape',newline='').write(pat.sub(lambda m:'guid: '+remap.get(m[1],m[1]),rd(p)))
    st[os.path.splitext(p)[1]]+=1
SG='b1d1e0f5a7c94e2b8f3d6a5c4b3e2f10'
open(P+'/Scripts/Assembly-CSharp/Relentless/OldBundle.cs','w').write('''using UnityEngine;

namespace Relentless
{
	// Stands in for one 2014 asset bundle, which current Unity cannot open. Asset is that bundle's main asset.
	public class OldBundle : ScriptableObject
	{
		public Object Asset;
	}
}
''')
open(P+'/Scripts/Assembly-CSharp/Relentless/OldBundle.cs.meta','w').write('fileFormatVersion: 2\nguid: %s\n'%SG)
for k,v in json.load(open('../reference/bundles.json')).items():
    d=O+'/'+k.lower().replace('/','__')+'/'; f=d+v['name']+('.prefab' if v['cls']==1 else '.asset'); s=rd(f)
    fid=re.search(r'm_RootGameObject: \{fileID: (-?\d+)',s)[1] if v['cls']==1 else re.search(r'^--- !u!114 &(-?\d+)',s,re.M)[1]
    q=REF+'/'+k.lower()+'.asset'; os.makedirs(os.path.dirname(q),exist_ok=True)
    open(q,'w').write('%%YAML 1.1\n%%TAG !u! tag:unity3d.com,2011:\n--- !u!114 &11400000\nMonoBehaviour:\n  m_ObjectHideFlags: 0\n  m_GameObject: {fileID: 0}\n  m_Enabled: 1\n  m_EditorHideFlags: 0\n  m_Script: {fileID: 11500000, guid: %s, type: 3}\n  m_Name: %s\n  m_EditorClassIdentifier: \n  Asset: {fileID: %s, guid: %s, type: %d}\n'%(SG,os.path.basename(k).lower(),fid,guid(rd(f+'.meta')),3 if v['cls']==1 else 2))
    st['index']+=1
print(dict(st))
