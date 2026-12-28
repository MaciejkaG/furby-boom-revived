# usage: missing.py. Lists script references in assets that point at no script.
import os; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../port'))
import os,re,collections
have={}; refs=collections.Counter(); ex={}
for r in ('Assets','Library/PackageCache'):
    for d,_,fs in os.walk(r):
        for x in fs:
            if x.endswith('.meta'):
                m=re.search(r'^guid: (\w+)',open(os.path.join(d,x),errors='replace').read(),re.M)
                if m: have[m[1]]=os.path.join(d,x)
for d,_,fs in os.walk('Assets'):
    for x in fs:
        if x.endswith(('.prefab','.unity','.asset','.mat')):
            p=os.path.join(d,x); s=open(p,errors='replace').read()
            for m in re.finditer(r'm_Script: \{([^}]*)\}',s):
                g=re.search(r'guid: (\w+)',m[1]); k=g[1] if g else 'NONE '+m[1]
                if k not in have: refs[k]+=1; ex.setdefault(k,[]).append(p)
for k,n in refs.most_common(): print(n,k,ex[k][:3])
