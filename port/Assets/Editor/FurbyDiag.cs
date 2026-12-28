using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

// Lists references that are set in the data but resolve to nothing.
public static class FurbyDiag
{
	public static void Run()
	{
		var count = new Dictionary<string, int>();
		var sample = new Dictionary<string, string>();
		foreach (var n in new[] { "FabricAudio", "FabricGET_GlobalUI", "Globals" })
		{
			var p = "Assets/GameObject/" + n + ".prefab";
			var o = AssetDatabase.LoadMainAssetAtPath(p);
			string g; long id = 0;
			if (o) AssetDatabase.TryGetGUIDAndLocalFileIdentifier(o, out g, out id);
			Debug.Log("DIAG main " + n + " obj=" + o + " fileID=" + id + " importer=" + AssetImporter.GetAtPath(p));
		}
		foreach (var p in AssetDatabase.GetAllAssetPaths().Where(p => p.StartsWith("Assets/") && (p.EndsWith(".prefab") || p.EndsWith(".asset") || p.EndsWith(".mat"))))
			foreach (var o in AssetDatabase.LoadAllAssetsAtPath(p)) if (o) Check(o, p, count, sample);
		foreach (var s in EditorBuildSettings.scenes)
		{
			var sc = EditorSceneManager.OpenScene(s.path, OpenSceneMode.Single);
			foreach (var r in sc.GetRootGameObjects())
				foreach (var c in r.GetComponentsInChildren<Component>(true)) if (c) Check(c, s.path, count, sample);
		}
		using (var w = new StreamWriter("../work/logs/diag.txt"))
			foreach (var k in count.OrderByDescending(k => k.Value)) w.WriteLine(k.Value + "\t" + k.Key + "\t" + sample[k.Key]);
		Debug.Log("DIAG done kinds=" + count.Count + " total=" + count.Values.Sum());
	}

	static void Check(Object o, string path, Dictionary<string, int> count, Dictionary<string, string> sample)
	{
		var it = new SerializedObject(o).GetIterator();
		while (it.Next(true))
		{
			if (it.propertyType != SerializedPropertyType.ObjectReference || it.objectReferenceValue != null || it.objectReferenceInstanceIDValue == 0) continue;
			string g; long id;
			AssetDatabase.TryGetGUIDAndLocalFileIdentifier(it.objectReferenceInstanceIDValue, out g, out id);
			var k = o.GetType().Name + "." + System.Text.RegularExpressions.Regex.Replace(it.propertyPath, @"\[\d+\]", "[]") + "\t" + AssetDatabase.GUIDToAssetPath(g) + " " + g + ":" + id;
			int n; count.TryGetValue(k, out n); count[k] = n + 1;
			sample[k] = path + " / " + o.name;
		}
	}
}
