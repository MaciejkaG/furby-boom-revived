# usage: yields.py. Finds "yield return <IEnumerator>", which Unity 4 ignored and Unity 2022 runs. ENUM lines matter.
import os; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../port/Assets'))
import re,glob
fs=glob.glob('Scripts/**/*.cs',recursive=True)+glob.glob('Plugins/**/*.cs',recursive=True)
src={f:open(f,errors='replace').read() for f in fs}
enum=set(); other=set()
for t in src.values():
    for m in re.finditer(r'\b([\w.<>\[\]?]+)\s+(\w+)\s*(?:<\w+>)?\([^;{}]*\)\s*(?:where[^{]*)?\{',t):
        (enum if m[1].split('.')[-1] in('IEnumerator','IEnumerable') or m[1].startswith('IEnumerator<') else other).add(m[2])
for f,t in sorted(src.items()):
    if 'JsonFx' in f: continue
    ev=set(re.findall(r'\bIEnumerator\s+(\w+)\s*[=;,)]',t))
    for m in re.finditer(r'yield return ([^;]+);',t):
        e=m[1].strip()
        if re.match(r'(null|new WaitFor|StartCoroutine|\w+\.StartCoroutine|this\.StartCoroutine|\d|true|false|base\.StartCoroutine)',e): continue
        n=re.match(r'(?:[\w.\[\]<>]+\.)?(\w+)(?:<\w+>)?\(',e)
        tag='ENUM' if (n and n[1] in enum) or e in ev else 'cur' if e.endswith('.Current') else 'new' if e.startswith('new') else ''
        if tag or not n: print(tag or '?', f.split('Assembly-CSharp/')[-1]+':'+str(t[:m.start()].count('\n')+1), e[:110])
