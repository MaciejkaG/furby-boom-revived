# usage: dupids.py [--apply]. Finds duplicate object IDs inside asset files, which make Unity drop the asset.
import os; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))
import re,collections,os,sys
apply='--apply' in sys.argv
for r,_,fs in os.walk('port/Assets'):
  for x in fs:
    if not x.endswith(('.prefab','.unity','.asset','.controller')): continue
    p=os.path.join(r,x); s=open(p,encoding='utf8',errors='surrogateescape',newline='').read()
    if not s.startswith('%YAML'): continue
    parts=re.split(r'^(?=--- !u!)',s,flags=re.M); head,D=parts[0],parts[1:]
    H=[re.match(r'--- !u!(\d+) &(-?\d+)',d) for d in D]; ids=[h[2] for h in H]; used=set(ids)
    dup=[i for i,n in collections.Counter(ids).items() if n>1]
    if not dup: continue
    print(p,'dups',dup)
    guid=re.search(r'guid: (\w+)',open(p+'.meta').read())[1]
    idx=collections.defaultdict(list)
    for k,i in enumerate(ids): idx[i].append(k)
    ref=lambda i:re.compile(r'\{fileID: '+re.escape(i)+r'\}')
    for i in dup:
        own=[re.search(r'm_GameObject: \{fileID: (-?\d+)',D[k]) for k in idx[i]]
        print('  ',i,'types',[H[k][1] for k in idx[i]],'owners',[o and o[1] for o in own])
        users=[k for k in range(len(D)) if k not in idx[i] and ref(i).search(D[k])]
        done=set(); 
        for k in idx[i][1:]:
            t=H[k][1]; new=int(i)
            while str(new) in used: new+=1
            new=str(new); used.add(new)
            o=re.search(r'm_GameObject: \{fileID: (-?\d+)',D[k]); touch=[]
            if o and o[1] not in dup: touch+=idx[o[1]]
            if t in('4','224'):
                f=re.search(r'm_Father: \{fileID: (-?\d+)',D[k])[1]
                if f!='0' and f not in dup: touch+=idx[f]
                kids=re.findall(r'- \{fileID: (-?\d+)\}',D[k].split('m_Children:')[1].split('m_Father')[0])
                for c in kids: touch+=idx[c]
            for u in touch:
                n=len(ref(i).findall(D[u]))
                if n!=1: print('     WARN refs in',H[u][0],n)
                D[u]=ref(i).sub('{fileID: '+new+'}',D[u],count=1); done.add(u)
            D[k]=D[k].replace('&'+i,'&'+new,1); print('     second copy ->',new,'rewired in',len(set(touch)),'objects')
        first=idx[i][0]; fo=re.search(r'm_GameObject: \{fileID: (-?\d+)',D[first]); expect=set(idx[fo[1]]) if fo else set()
        if H[first][1] in('4','224'):
            expect|=set(idx[re.search(r'm_Father: \{fileID: (-?\d+)',D[first])[1]])
            for c in re.findall(r'- \{fileID: (-?\d+)\}',D[first].split('m_Children:')[1].split('m_Father')[0]): expect|=set(idx[c])
        amb=[H[u][0] for u in users if u not in done and u not in expect]
        if amb: print('     AMBIGUOUS users kept on first copy:',amb[:8])
    if apply: open(p,'w',encoding='utf8',errors='surrogateescape',newline='').write(head+''.join(D))
