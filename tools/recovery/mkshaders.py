# usage: mkshaders.py. One-time step; only touches shaders that still contain "Dummy".
import os; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))
# Rewrites AssetRipper's placeholder shaders as HLSL ports of the original GLSL (reference/shaders/*.txt).
# Light maths: Unity doubles legacy light intensity on import, so the originals' final "* 2" is dropped;
# UNITY_LIGHTMODEL_AMBIENT already contains the ambient "* 2".
import re,os,glob
src={}
for p in glob.glob('port/Assets/**/*.shader',recursive=True):
    s=open(p,errors='replace').read()
    if 'Dummy' in s: src[re.search(r'Shader "([^"]+)"',s)[1]]=p
orig={}
for p in glob.glob('reference/shaders/*.txt'):
    t=open(p).read(); orig[re.search(r'Shader "([^"]+)"',t)[1]]=t
def props(n):
    m=re.search(r'^Properties \{\n.*?^\}\n',orig[n],re.S|re.M); return m[0] if m else ''
def P(name,queue,rtype,state,decl,v2f,vert,frag,light=False,tail='',lod=None,extra=''):
    tags='"Queue"="%s" "RenderType"="%s"%s'%(queue,rtype,extra)
    return 'Shader "%s" {\n%sSubShader {\n\tTags { %s }\n%s\tPass {\n%s%s\t\tCGPROGRAM\n\t\t#pragma vertex vert\n\t\t#pragma fragment frag\n%s\t\t#include "UnityCG.cginc"\n%s\t\tstruct v2f { float4 pos : SV_POSITION; %s };\n\t\tv2f vert (appdata_full v)\n\t\t{\n\t\t\tv2f o; UNITY_INITIALIZE_OUTPUT(v2f, o);\n\t\t\to.pos = UnityObjectToClipPos(v.vertex);\n%s\t\t\treturn o;\n\t\t}\n\t\tfixed4 frag (v2f i) : SV_Target\n\t\t{\n%s\t\t}\n\t\tENDCG\n\t}\n}\n%s}\n'%(
      name,props(name),tags,'\tLOD %d\n'%lod if lod else '','\t\tTags { "LightMode"="ForwardBase" }\n' if light else '',
      ''.join('\t\t%s\n'%x for x in state), '\t\t#pragma multi_compile_fwdbase nolightmap nodirlightmap nodynlightmap noshadow\n\t\t#include "UnityLightingCommon.cginc"\n' if light else '',
      ''.join('\t\t%s\n'%x for x in decl),v2f,''.join('\t\t\t%s\n'%x for x in vert),''.join('\t\t\t%s\n'%x for x in frag),tail)
T=['sampler2D _Texture; float4 _Texture_ST;']; UV='o.uv = TRANSFORM_TEX(v.texcoord, _Texture);'
N='float3 n = normalize(mul((float3x3)unity_ObjectToWorld, normalize(v.normal)));'
LIT='o.col = fixed4(_LightColor0.rgb * saturate(dot(n, _WorldSpaceLightPos0.xyz)) + UNITY_LIGHTMODEL_AMBIENT.rgb, 1);'
W='float3 wp = mul(unity_ObjectToWorld, v.vertex).xyz;'
R='o.refl = reflect(wp - _WorldSpaceCameraPos, n); o.refl.x = -o.refl.x;'
BL=['ZWrite Off','Blend SrcAlpha OneMinusSrcAlpha']
C=T+['samplerCUBE _CubeTex;']; VC='float2 uv : TEXCOORD0; half4 col : TEXCOORD1;'; VR=VC+' float3 refl : TEXCOORD2;'
SP=['half4 c = tex2D(_Texture, i.uv) * i.col;','c.rgb += texCUBE(_CubeTex, i.refl).rgb * c.a;']
O={}
def add(n,*a,**k): O[n]=P(n,*a,**k)
F=dict(light=True,lod=80)
add('RS Mobile/Diffuse/Texture/Opaque','Geometry','Opaque',[],T,VC,[N,LIT,UV],['return fixed4((tex2D(_Texture, i.uv) * i.col).rgb, 0);'],**F)
add('RS Mobile/Diffuse/Texture/Alpha','Transparent','Transparent',BL,T,VC,[N,LIT,UV],['return tex2D(_Texture, i.uv) * i.col;'],**F)
add('RS Mobile/Specular/Texture/Opaque','Geometry','Opaque',[],C,VR,[N,W,LIT,R,UV],SP+['return fixed4(c.rgb, 0);'],**F)
for n,q in(('RS Mobile/Specular/Texture/Alpha','Transparent'),('RS Mobile/Specular/Texture/Alpha Forward 10','Transparent+10')):
    add(n,q,'Transparent',BL,C,VR,[N,W,LIT,R,UV],SP+['return c;'],**F)
add('RS Mobile/Specular/Texture/Opaque/Rim','Geometry','Opaque',[],C+['half4 _RimColor; float _RimPower;'],VR+' half3 rim : TEXCOORD3;',
    [N,W,LIT,R,UV,'o.rim = _RimColor.rgb * pow(1 - saturate(dot(normalize(_WorldSpaceCameraPos - wp), n)), _RimPower);'],SP+['return fixed4(c.rgb + i.rim, 0);'],**F)
add('RS Mobile/Metal/Texture/Opaque','Geometry','Opaque',[],C,'float2 uv : TEXCOORD0; float3 refl : TEXCOORD1;',[N,W,R,UV],['half4 t = tex2D(_Texture, i.uv);','return fixed4(texCUBE(_CubeTex, i.refl).rgb * t.a * t.rgb, 0);'],**F)
U='float2 uv : TEXCOORD0;'
add('RS Mobile/Unlit/Texture/Alpha','Transparent','Transparent',BL,T,U,[UV],['return tex2D(_Texture, i.uv);'],**F)
add('RS Mobile/Unlit/VertexColour/Texture/Opaque','Geometry','Opaque',[],T,VC,[UV,'o.col = v.color;'],['return fixed4((tex2D(_Texture, i.uv) * i.col).rgb, 0);'],**F)
add('RS Mobile/Unlit/Texture/Opaque','Geometry','Opaque',[],T,U,[UV],['return fixed4(tex2D(_Texture, i.uv).rgb, 0);'],**F)
add('RS Mobile/Specular/VertexColour/Texture/Opaque','Geometry','Opaque',[],C,VR,[N,W,LIT,'o.col *= v.color;',R,UV],SP+['return fixed4(c.rgb, 0);'],**F)
# Fur: the occluder and the fins write alpha, then the main fur is blended by that alpha.
add('RS Mobile/FurOccluder','Geometry-10','Opaque',[],[],'float dummy : TEXCOORD0;',[],['return 1;'],**F)
add('RS Mobile/FurFins/Texture','Transparent','Opaque',['ZWrite Off','Blend One One'],T,U,[UV],['return fixed4(0, 0, 0, tex2D(_Texture, i.uv).a);'],**F)
add('RS Mobile/FurMain/Texture','Transparent+5','Opaque',['Blend DstAlpha OneMinusDstAlpha'],T,VC,[N,LIT,UV],['return fixed4((tex2D(_Texture, i.uv) * i.col).rgb, 0);'],**F)
add('Furby/Eyes','Geometry','Opaque',[],T+['float _NumLines, _LineWidth; float4 _GridColour;','float gridLine(float x) { return 1 - smoothstep(0, _LineWidth, abs(frac(x * _NumLines) - 0.5)); }'],U,[UV],
    ['return fixed4(tex2D(_Texture, i.uv).rgb + (gridLine(i.uv.x) + gridLine(i.uv.y)) * _GridColour.rgb, 0);'],**F)
add('RS Mobile/BRDF/BRDFAtlas CubeMapSpecular','Geometry','Opaque',[],['sampler2D _MainTex, _Ramp2D; float4 _MainTex_ST; samplerCUBE _CubeTex; float _NumAtlasesX; half4 _SpecularHighlightColor;'],
    'float2 uv : TEXCOORD0; float2 ramp : TEXCOORD1; float3 refl : TEXCOORD2;',[N,W,'float3 e = normalize(_WorldSpaceCameraPos - wp);','float3 ni = mul(normalize(v.normal), (float3x3)unity_WorldToObject);','o.refl = reflect(-e, n); o.refl.x = -o.refl.x;',
    'float2 r = saturate(float2(dot(e, ni) * 0.9, dot(_WorldSpaceLightPos0.xyz, ni) * 0.4 + 0.5));','float a = 1 / _NumAtlasesX;','o.ramp = r * float2(a, 1) + float2(floor(v.texcoord1.x + 0.5) * a, 0);','o.uv = TRANSFORM_TEX(v.texcoord, _MainTex);'],
    ['half4 t = tex2D(_MainTex, i.uv);','half s = texCUBE(_CubeTex, i.refl).r * t.a;','return fixed4(_LightColor0.rgb * (tex2D(_Ramp2D, i.ramp).rgb * t.rgb + s * _SpecularHighlightColor.rgb), 1);'],light=True,lod=200,tail='Fallback "Diffuse"\n')
BV=[N,W,'float3 e = normalize(_WorldSpaceCameraPos - wp), l = _WorldSpaceLightPos0.xyz;','float2 r = saturate(float2(dot(e, n) * 0.9, dot(l, n) * 0.4 + 0.5));','float a = 1 / _NumAtlasesX;','o.ramp = r * float2(a, 1) + float2(floor(v.texcoord1.x + 0.5) * a, 0);','o.uv = TRANSFORM_TEX(v.texcoord, _MainTex);']
BD='sampler2D _MainTex, _Ramp2D; float4 _MainTex_ST; float _NumAtlasesX;'
add('RS Mobile/BRDF/BRDFAtlas Specular','Geometry','Opaque',[],[BD],'float2 uv : TEXCOORD0; float2 ramp : TEXCOORD1; float3 h : TEXCOORD2; float3 n : TEXCOORD3;',BV+['o.h = normalize(l + e); o.n = n;'],
    ['half4 t = tex2D(_MainTex, i.uv);','return fixed4(t.rgb * _LightColor0.rgb * (tex2D(_Ramp2D, i.ramp).rgb + pow(saturate(dot(i.n, i.h)), 20) * t.a * 0.5), 1);'],light=True,lod=200,tail='Fallback "Diffuse"\n')
add('RS Mobile/BRDF/BRDFAtlas AnisotropicSpecular','Geometry','Opaque',[],[BD,'float _Specular, _Gloss, _AnisoOffset; half4 _SpecularHighlightColor;'],'float2 uv : TEXCOORD0; float2 ramp : TEXCOORD1; float nh : TEXCOORD2;',BV+['o.nh = dot(normalize(l + e), n);'],
    ['half4 t = tex2D(_MainTex, i.uv);','float s = lerp(i.nh, max(0, sin(3.14159 * (i.nh + _AnisoOffset))), t.a);','s = saturate(pow(max(s, 0), _Gloss * 128) * _Specular);','return fixed4(_LightColor0.rgb * (tex2D(_Ramp2D, i.ramp).rgb * t.rgb + s * _SpecularHighlightColor.rgb), 1);'],light=True,lod=200,tail='Fallback "Diffuse"\n')
add('Furby/Hose Shader (A-B mix)','Transparent','Opaque',BL,['sampler2D _TextureA, _TextureB; float4 _TextureA_ST, _TextureB_ST; float _TextureMix;'],'float4 uv : TEXCOORD0;',['o.uv = float4(TRANSFORM_TEX(v.texcoord, _TextureA), TRANSFORM_TEX(v.texcoord, _TextureB));'],
    ['return lerp(tex2D(_TextureB, i.uv.zw), tex2D(_TextureA, i.uv.xy), _TextureMix);'],light=True,lod=200)
add('Furby/BlenderFillShader','Geometry','Opaque',[],T+['float _Hue, _Sat, _Val, _SatA, _ValA;'],VC,[N,LIT,UV],['float3 c = (tex2D(_Texture, i.uv) * i.col).rgb;','float hi = max(c.r, max(c.g, c.b)), d = hi - min(c.r, min(c.g, c.b));','float s = d != 0 ? d / hi : 0;',
    's = s * (1 - _SatA) * (1 - _SatA) + _Sat * _SatA;','float val = hi * (1 - _ValA) + _Val * _ValA;','float3 h = saturate(float3(abs(_Hue * 6 - 3) - 1, 2 - abs(_Hue * 6 - 2), 2 - abs(_Hue * 6 - 4)));','return fixed4(((h - 1) * s + 1) * val, 0);'],**F)
add('Furby/Incubator-Ice','Transparent','Transparent',['Blend SrcAlpha OneMinusSrcAlpha'],[],'float3 n : TEXCOORD0; float3 view : TEXCOORD1;',[N,W,'o.n = n; o.view = _WorldSpaceCameraPos - wp;'],
    ['float3 e = normalize(i.view);','float s = pow(max(0, dot(i.n, normalize(_WorldSpaceLightPos0.xyz + e))), 128);','return fixed4(_LightColor0.rgb * _SpecColor.rgb * s + 1, 1 - saturate(dot(e, i.n)) + _LightColor0.a * _SpecColor.a * s);'],light=True,lod=300,tail='Fallback "Reflective/VertexLit"\n')
IP=' "IgnoreProjector"="True"'; M=['sampler2D _MainTex; float4 _MainTex_ST;']; UM='o.uv = TRANSFORM_TEX(v.texcoord, _MainTex);'; CO='o.col = v.color;'
TI=M+['half4 _TintColor;']; TF=['fixed4 c = 2 * i.col * _TintColor * tex2D(_MainTex, i.uv);','clip(c.a - 0.01);','return c;']; PS=['ZWrite Off','Cull Off','ColorMask RGB']
add('Particles/Alpha Blended','Transparent','Transparent',PS+['Blend SrcAlpha OneMinusSrcAlpha'],TI,VC,[UM,CO],TF,extra=IP)
add('Particles/Additive','Transparent','Transparent',PS+['Blend SrcAlpha One'],TI,VC,[UM,CO],TF,extra=IP)
add('Kaijudo/Particles/Additive Always In Front','Transparent+500','Transparent',PS+['ZTest Always','Blend SrcAlpha One'],TI,VC,[UM,CO],TF,extra=IP)
add('Particles/Additive (Soft)','Transparent','Transparent',PS+['Blend One OneMinusSrcColor'],M,VC,[UM,CO],['fixed4 c = i.col * tex2D(_MainTex, i.uv);','c.rgb *= c.a;','return c;'],extra=IP)
add('Particles/Alpha Blended Premultiply','Transparent','Transparent',PS+['Blend One OneMinusSrcAlpha'],M,VC,[UM,CO],['return i.col * tex2D(_MainTex, i.uv) * i.col.a;'],extra=IP)
add('Unlit/Transparent','Transparent','Transparent',BL,M,U,[UM],['return tex2D(_MainTex, i.uv);'],lod=100,extra=IP)
add('Unlit/Texture','Geometry','Opaque',[],M,U,[UM],['return tex2D(_MainTex, i.uv);'],lod=100)
add('tk2d/AdditiveVertexColor','Transparent','Transparent',['ZWrite Off','Cull Off','Blend SrcAlpha One'],M,VC,['o.uv = v.texcoord.xy;',CO],['return tex2D(_MainTex, i.uv) * i.col;'],lod=110,extra=IP)
# NGUI: _MainTex_ST carries the clip rectangle, so it must not be applied to the UVs here.
G=BL+['Cull Off','ColorMask RGB','Offset -1, -1']; CL=VC+' float2 clipPos : TEXCOORD2;'; CV=['o.uv = v.texcoord.xy;',CO,'o.clipPos = v.vertex.xy * _MainTex_ST.xy + _MainTex_ST.zw;']
SO=['float2 f = (1 - abs(i.clipPos)) * _ClipSharpness;','c.a *= saturate(min(f.x, f.y));']; MC='1 - max(abs(i.clipPos.x), abs(i.clipPos.y))'
TX=['fixed4 c = tex2D(_MainTex, i.uv) * i.col;']; PK=['half4 k = saturate(ceil(i.col - 0.5));','half4 c = saturate((k * 0.51 - i.col) / -0.49);','c.a *= dot(tex2D(_MainTex, i.uv) * k, half4(1, 1, 1, 1));']
S=M+['float2 _ClipSharpness;']; D=dict(lod=200,extra=IP); u='Unlit/Transparent Colored'
add(u+' (SoftClip)','Transparent','Transparent',G,S,CL,CV,TX+SO+['return c;'],**D)
add(u+' FONT (SoftClip)','Transparent+10','Transparent',G,S,CL,CV,['fixed4 c = fixed4(1, 1, 1, tex2D(_MainTex, i.uv).a) * i.col;']+SO+['return c;'],**D)
add(u+' (HardClip)','Transparent','Transparent',G,M,CL,CV,['clip(%s);'%MC]+TX+['return c;'],**D)
add(u+' (AlphaClip)','Transparent','Transparent',G,M,CL,CV,TX+['if (%s < 0) c.a = 0;'%MC,'return c;'],**D)
add(u+' (Packed)','Transparent','Transparent',G,M,VC,CV[:2],PK+['return c;'],**D)
add(u+' (Packed) (SoftClip)','Transparent','Transparent',G,S,CL,CV,PK+SO+['return c;'],**D)
add(u+' (Packed) (HardClip)','Transparent','Transparent',G,M,CL,CV,['clip(%s);'%MC]+PK+['return c;'],**D)
add(u+' (Packed) (AlphaClip)','Transparent','Transparent',G,M,CL,CV,PK+['if (%s < 0) c.a = 0;'%MC,'return c;'],**D)
add('Unlit/Masked Colored','Transparent','Transparent',['ZWrite Off','Cull Off','ColorMask RGB'],M+['half4 _Color;'],VC,[UM,CO],['fixed4 c = tex2D(_MainTex, i.uv) * i.col;','c.rgb = lerp(c.rgb, c.rgb * _Color.rgb, c.a);','return c;'],**D)
add('Color Space/YCbCrtoRGB','Geometry','Opaque',['ColorMask RGB'],['sampler2D _YTex, _CrTex, _CbTex; float4 _YTex_ST, _CbTex_ST;'],'float2 uv : TEXCOORD0; float2 uv2 : TEXCOORD1;',['o.uv = TRANSFORM_TEX(v.texcoord, _YTex); o.uv2 = TRANSFORM_TEX(v.texcoord, _CbTex);'],
    ['float4 y = float4(tex2D(_YTex, i.uv).r, tex2D(_CrTex, i.uv2).g, tex2D(_CbTex, i.uv2).b, 1);','return fixed4(dot(float4(1.16438, 1.59603, 0, -0.870785), y), dot(float4(1.16438, -0.812969, -0.391762, 0.529594), y), dot(float4(1.16438, 0, 2.01723, -1.08139), y), 1);'])
# Stock Unity shaders: same surface code as Unity ships.
def surf(n,tags,lod,model,decl,inp,body,fb): O[n]='Shader "%s" {\n%sSubShader {\n\tTags { %s }\n\tLOD %d\n\tCGPROGRAM\n\t#pragma surface surf %s\n\t%s\n\tstruct Input { float2 uv_MainTex; %s };\n\tvoid surf (Input IN, inout SurfaceOutput o)\n\t{\n\t\tfixed4 tex = tex2D(_MainTex, IN.uv_MainTex);\n\t\tfixed4 c = tex * _Color;\n\t\to.Albedo = c.rgb;\n%s\t}\n\tENDCG\n}\nFallback "%s"\n}\n'%(n,props(n),tags,lod,model,decl,inp,''.join('\t\t%s\n'%x for x in body),fb)
RF=['fixed4 r = texCUBE(_Cube, IN.worldRefl) * tex.a;','o.Emission = r.rgb * _ReflectColor.rgb;','o.Alpha = r.a * _ReflectColor.a;']; GL=['o.Gloss = tex.a;','o.Specular = _Shininess;']
B='sampler2D _MainTex; fixed4 _Color;'; CB=' samplerCUBE _Cube; fixed4 _ReflectColor;'; OP='"RenderType"="Opaque"'
surf('Reflective/Specular',OP,300,'BlinnPhong',B+CB+' half _Shininess;','float3 worldRefl;',GL+RF,'Legacy Shaders/Reflective/VertexLit')
surf('Reflective/Diffuse',OP,200,'Lambert',B+CB,'float3 worldRefl;',RF,'Legacy Shaders/Reflective/VertexLit')
surf('Specular',OP,300,'BlinnPhong',B+' half _Shininess;','',GL+['o.Alpha = c.a;'],'Legacy Shaders/VertexLit')
surf('Transparent/Diffuse','"Queue"="Transparent" "IgnoreProjector"="True" "RenderType"="Transparent"',200,'Lambert alpha:fade',B,'',['o.Alpha = c.a;'],'Legacy Shaders/Transparent/VertexLit')
TG='"Queue"="Transparent" "IgnoreProjector"="True" "RenderType"="Transparent"'
surf('Transparent/Specular',TG,300,'BlinnPhong alpha:fade',B+' half _Shininess;','',GL+['o.Alpha = c.a;'],'Legacy Shaders/Transparent/VertexLit')
surf('Transparent/Bumped Specular',TG,400,'BlinnPhong alpha:fade',B+' half _Shininess; sampler2D _BumpMap;','float2 uv_BumpMap;',GL+['o.Alpha = c.a;','o.Normal = UnpackNormal(tex2D(_BumpMap, IN.uv_BumpMap));'],'Legacy Shaders/Transparent/VertexLit')
for n,p in src.items():
    if n in O: open(p,'w').write(O[n])
    else: print('LEFT AS PLACEHOLDER:',n)
print('written',len([n for n in O if n in src]),'| no file:',[n for n in O if n not in src])
