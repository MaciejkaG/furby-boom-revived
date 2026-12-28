# usage: shview.py <name in reference/shaders, without .txt>...
import os; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))
# Condense a recovered shader: render state plus one representative "gles" program per pass.
import re,sys
for f in sys.argv[1:]:
    t=open('reference/shaders/'+f+'.txt').read(); print('\n#### '+f)
    def prog(m):
        subs=re.findall(r'SubProgram "gles " \{\n(?:Keywords \{([^}]*)\}\n)?"(.*?)"\n\}',m[0],re.S)
        k=[s for s in subs if len(s[1])>20]
        if not k: return ''
        pick=[s for s in k if 'LIGHTMAP_OFF' in s[0] and 'SHADOWS_OFF' in s[0] and 'VERTEXLIGHT' not in s[0]] or k
        body=re.sub(r'\n\s*\n+','\n',pick[0][1]); return '<<'+pick[0][0].strip()+'>>\n'+body
    t=re.sub(r'Program "vp" \{.*?\n\}\n(?=Program|\s*\}|\s*Set)',prog,t,flags=re.S); t=re.sub(r'Program "fp" \{.*?\n\}\n','',t,flags=re.S)
    t=re.sub(r'uniform |highp |mediump |lowp |attribute \S+ _gles\w+;\n|#extension.*\n|#ifdef.*\n|#endif.*\n|\n\s*(?=\n)','',t); print(t)
