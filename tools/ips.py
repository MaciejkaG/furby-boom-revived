# usage: ips.py <file.ips>. Prints the exception and crashed thread of an iOS crash report.
import json,sys
s=open(sys.argv[1]).read().split('\n',1); h=json.loads(s[0]); b=json.loads(s[1])
print(h.get('timestamp'),h.get('os_version')); print(b.get('exception')); print(b.get('termination')); print(b.get('asi'))
im=b['usedImages']
for t in b['threads']:
    if t.get('triggered'):
        print('thread',t.get('name') or t.get('queue'))
        for f in t['frames'][:32]: print('  ',im[f['imageIndex']].get('name'),hex(f['imageOffset']),f.get('symbol',''),f.get('sourceFile',''),f.get('sourceLine',''))
