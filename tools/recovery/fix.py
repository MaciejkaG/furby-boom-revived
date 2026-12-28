# usage, from port/: fix.py <Unity log>.err. Applies the replacements Unity suggests for obsolete APIs.
import re,sys,collections
errs=collections.defaultdict(set); skip=collections.Counter()
for l in open(sys.argv[1],encoding='utf8'):
    if l.startswith('[Script Updater]'): continue
    m=re.match(r"(.+?)\((\d+),(\d+)\): error CS0619: '([^']+)' is obsolete: '(.*)'",l)
    if not m: continue
    f,ln,c,sym,msg=m.groups(); name=re.sub(r'[\(<].*','',sym).split('.')[-1]
    g=re.search(r'Use GetComponent<(\w+)>\(\) instead',msg); r=re.search(r'\(UnityUpgradable\) -> ([\w.]+)\s*$',msg)
    if g: new='GetComponent<%s>()'%g.group(1)
    elif r: new=r.group(1).split('.')[-1] if '.' in sym else r.group(1)
    else: skip[sym+' :: '+msg[:110]]+=1; continue
    errs[f].add((int(ln),int(c),name,new))
n=0
for f,es in errs.items():
    raw=open(f,encoding='utf-8-sig',newline='').read(); L=raw.split('\n')
    for ln,c,name,new in sorted(es,reverse=True):
        s=L[ln-1]; m=re.compile(r'(?<!\w)'+re.escape(name)+r'(?!\w)(?!\s*<)').search(s,c-1)
        if not m: skip['nomatch %s:%d %s'%(f,ln,name)]+=1; continue
        L[ln-1]=s[:m.start()]+new+s[m.end():]; n+=1
    open(f,'w',encoding='utf8',newline='').write('\n'.join(L))
print('fixed',n,'in',len(errs),'files')
for k,v in skip.most_common(40): print(v,k)
