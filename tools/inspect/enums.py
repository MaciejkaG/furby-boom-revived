# usage: enums.py. Finds enum type names in assets that no script defines.
import os; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../port/Assets'))
import re,glob,collections
types=set()
for f in glob.glob('Scripts/**/*.cs',recursive=True)+glob.glob('Plugins/**/*.cs',recursive=True):
    t=open(f,errors='replace').read(); ns=re.search(r'^namespace ([\w.]+)',t,re.M)
    stack=[]
    for m in re.finditer(r'^(\t*)(?:\[.*\]\s*)?(?:(?:public|internal|private|protected|sealed|abstract|static|partial)\s+)*(class|struct|enum)\s+(\w+)',t,re.M):
        d=len(m[1]); stack=[s for s in stack if s[0]<d]
        full='+'.join([s[1] for s in stack]+[m[3]])
        if m[2]=='enum': types.add((ns[1]+'.' if ns else '')+full)
        stack.append((d,m[3]))
c=collections.defaultdict(set)
for ext in('prefab','unity','asset'):
    for f in glob.glob('**/*.'+ext,recursive=True):
        if 'OldBundles' in f or 'Mesh/' in f: continue
        for m in re.finditer(r'm_?\w*[tT]ype\w*: (["\']?[\w.+`]+(?:, ?[\w.\- ]+)?[^\n]*)',open(f,errors='replace').read()):
            v=m[1].strip('"\''); n=v.split(',')[0]
            if re.match(r'[A-Za-z_]',n) and n not in types: c[v[:110]].add(f)
for k,v in sorted(c.items(),key=lambda x:-len(x[1])): print(len(v),k,list(v)[:2])
