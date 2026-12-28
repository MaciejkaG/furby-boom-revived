using System.Collections.Generic;
using System.IO;
using System.Linq;
using Relentless;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

// Compile-checks every shader, checks every converted bundle, and renders a contact sheet.
public static class FurbyPreview
{
	public static void Run()
	{
		int bad = 0;
		foreach (var g in AssetDatabase.FindAssets("t:Shader", new[] { "Assets" }))
		{
			var p = AssetDatabase.GUIDToAssetPath(g); var s = AssetDatabase.LoadAssetAtPath<Shader>(p);
			if (s == null) { Debug.Log("PREVIEW shader null " + p); bad++; continue; }
			ShaderUtil.CompilePass(new Material(s), 0, true);
			foreach (var m in ShaderUtil.GetShaderMessages(s).Where(m => m.severity == UnityEditor.Rendering.ShaderCompilerMessageSeverity.Error))
			{ Debug.Log("PREVIEW shader error " + s.name + ": " + m.message + " line " + m.line); bad++; }
			if (!s.isSupported) { Debug.Log("PREVIEW unsupported " + s.name); bad++; }
		}
		var all = Resources.LoadAll<OldBundle>("OldBundles"); int empty = 0;
		foreach (var b in all) if (b.Asset == null) { Debug.Log("PREVIEW empty bundle " + b.name); empty++; }
		Debug.Log("PREVIEW shaders bad=" + bad + " bundles=" + all.Length + " empty=" + empty);
		EditorSceneManager.NewScene(NewSceneSetup.EmptyScene);
		RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat; RenderSettings.ambientLight = new Color(.4f, .4f, .4f);
		var l = new GameObject("l").AddComponent<Light>(); l.type = LightType.Directional; l.intensity = 0.9f; l.transform.rotation = Quaternion.Euler(35, 150, 0);
		var cam = new GameObject("c").AddComponent<Camera>(); cam.clearFlags = CameraClearFlags.Color; cam.backgroundColor = new Color(.35f, .45f, .6f, 0); cam.orthographic = true;
		var pre = all.Select(b => b.Asset).OfType<GameObject>().ToList();
		Sheet(cam, pre.Where((x, i) => i % 6 == 0).Take(35).ToList(), "../work/shots/packs.png");
		var baby = AssetDatabase.FindAssets("t:Prefab", new[] { "Assets/GameObject" }).Select(AssetDatabase.GUIDToAssetPath)
			.Where(p => Path.GetFileName(p).ToLower().Contains("furbybaby") || Path.GetFileName(p).ToLower().Contains("ch_furby") || Path.GetFileName(p).ToLower().Contains("egg")).Take(35).ToList();
		foreach (var p in baby) Debug.Log("PREVIEW model " + p);
		Sheet(cam, baby.Select(p => AssetDatabase.LoadAssetAtPath<GameObject>(p)).ToList(), "../work/shots/models.png");
	}

	static void Sheet(Camera cam, List<GameObject> list, string path)
	{
		const int S = 180, C = 7; int rows = (list.Count + C - 1) / C; if (rows == 0) return;
		var sheet = new Texture2D(S * C, S * rows, TextureFormat.RGB24, false); var rt = new RenderTexture(S, S, 24); cam.targetTexture = rt;
		for (int i = 0; i < list.Count; i++)
		{
			var o = (GameObject)Object.Instantiate(list[i]); o.SetActive(true);
			var rs = o.GetComponentsInChildren<Renderer>().Where(r => !(r is ParticleSystemRenderer)).ToArray();
			if (rs.Length > 0)
			{
				var b = rs[0].bounds; foreach (var r in rs) b.Encapsulate(r.bounds);
				cam.orthographicSize = Mathf.Max(b.extents.magnitude, .001f); cam.nearClipPlane = 0; cam.farClipPlane = b.extents.magnitude * 6 + 1;
				var d = new Vector3(.4f, .3f, 1).normalized; cam.transform.position = b.center + d * b.extents.magnitude * 3; cam.transform.LookAt(b.center);
			}
			cam.Render(); RenderTexture.active = rt;
			sheet.ReadPixels(new Rect(0, 0, S, S), (i % C) * S, (rows - 1 - i / C) * S); Object.DestroyImmediate(o);
		}
		sheet.Apply(); File.WriteAllBytes(path, sheet.EncodeToPNG());
	}
}
