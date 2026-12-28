using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
public static class FurbyProbe
{
	public static void Run()
	{
		foreach (var s in EditorBuildSettings.scenes)
		{
			EditorSceneManager.OpenScene(s.path);
			var l = Object.FindObjectsOfType<Light>().FirstOrDefault(x => x.type == LightType.Directional);
			if (!l) continue;
			Debug.Log("PROBE " + s.path + " light=" + l.color + " intensity=" + l.intensity + " ambient=" + RenderSettings.ambientLight + " mode=" + RenderSettings.ambientMode + " ambI=" + RenderSettings.ambientIntensity);
			foreach (var o in Object.FindObjectsOfType<Light>()) if (o != l) o.enabled = false;
			l.cullingMask = -1;
			var c = new GameObject("c").AddComponent<Camera>(); c.transform.position = new Vector3(5000, 5000, 5000); c.farClipPlane = 10;
			var q = GameObject.CreatePrimitive(PrimitiveType.Quad); q.transform.position = c.transform.position + Vector3.forward * 2; q.transform.localScale = Vector3.one * 20;
			var m = new Material(Shader.Find("Hidden/FurbyProbe")); q.GetComponent<Renderer>().sharedMaterial = m;
			var rt = new RenderTexture(8, 8, 24, RenderTextureFormat.ARGBFloat); c.targetTexture = rt;
			for (int i = 0; i < 2; i++)
			{
				m.SetFloat("_Which", i); c.Render(); RenderTexture.active = rt;
				var t = new Texture2D(8, 8, TextureFormat.RGBAFloat, false); t.ReadPixels(new Rect(0, 0, 8, 8), 0, 0);
				Debug.Log("PROBE   " + (i == 0 ? "_LightColor0 " : "glstate_ambient ") + t.GetPixel(4, 4));
			}
			if (++n == 3) return;
		}
	}
	static int n;
}
