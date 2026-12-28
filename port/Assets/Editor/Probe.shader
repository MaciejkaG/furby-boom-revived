Shader "Hidden/FurbyProbe" { SubShader { Pass { Tags {"LightMode"="ForwardBase"} Cull Off CGPROGRAM
#pragma vertex v
#pragma fragment f
#pragma multi_compile_fwdbase
#include "UnityCG.cginc"
float4 _LightColor0; float _Which;
float4 v(float4 p:POSITION):SV_Position { return UnityObjectToClipPos(p); }
float4 f():SV_Target { return _Which<0.5 ? float4(_LightColor0.rgb,1) : float4(glstate_lightmodel_ambient.rgb,1); }
ENDCG } } }
