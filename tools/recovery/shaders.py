# usage: shaders.py. One-time step; needs the IPA data unpacked in work/ipa.
import os; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))
# Pull original ShaderLab text (with GLSL programs) out of Unity 4 asset files.
import os,re,struct
out={}
for r,_,fs in os.walk('work/ipa'):
  for f in fs:
    b=open(os.path.join(r,f),'rb').read()
    for m in re.finditer(rb'(?:\A|[^\x20-\x7e\n\t\r])(Shader ")',b):
      a=m.start(1); n=struct.unpack('<I',b[a-4:a])[0]
      if not 20<n<5_000_000: 
          print('odd len',f,a,n); continue
      t=b[a:a+n].decode('utf8','replace'); name=re.match(r'Shader "([^"]+)"',t)[1]
      out.setdefault(name,set()).add(t)
for n,ts in sorted(out.items()):
    t=max(ts,key=len); open('reference/shaders/'+re.sub(r'[^\w.-]+','_',n)+'.txt','w').write(t)
    print(len(ts),len(t),n,sorted(set(re.findall(r'SubProgram "(\S+)',t))),'passes',len(re.findall(r'^\s*Pass\b',t,re.M)))
