using System;
using System.IO;
using System.Linq;
using System.Text.RegularExpressions;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

// Unity 4 baked some static objects into shared world-space meshes. Newer versions drop the old
// per-object subset list, so give each such object its own mesh in local space.
public static class FurbyUnbatch
{
	static readonly string[] Scenes = {
		"Assets/Furby/Scenes/Utilities/Firehose_original.unity",
		"Assets/Furby/Scenes/Screens/Neighbourhood/NeighbourhoodScene_Promo.unity" };

	public static void Run()
	{
		foreach (var path in Scenes)
		{
			var text = File.ReadAllText(path);
			EditorSceneManager.OpenScene(path);
			foreach (var r in UnityEngine.Object.FindObjectsOfType<MeshRenderer>(true))
			{
				var mf = r.GetComponent<MeshFilter>();
				if (!mf || !mf.sharedMesh || !mf.sharedMesh.name.StartsWith("Combined Mesh")) continue;
				ulong rid = GlobalObjectId.GetGlobalObjectIdSlow(r).targetObjectId, fid = GlobalObjectId.GetGlobalObjectIdSlow(mf).targetObjectId;
				var m = Regex.Match(text, @"--- !u!23 &" + rid + @"\r?\n(?:(?!--- ).*\n)*?  m_SubsetIndices: ([0-9a-f]+)");
				if (!m.Success) { Debug.Log("UNBATCH no subset for " + r.name); continue; }
				var hex = m.Groups[1].Value;
				var subs = Enumerable.Range(0, hex.Length / 8).Select(i => BitConverter.ToInt32(Enumerable.Range(0, 4).Select(b => Convert.ToByte(hex.Substring(i * 8 + b * 2, 2), 16)).ToArray(), 0)).ToArray();
				var src = mf.sharedMesh; var parts = subs.Select(s => new CombineInstance { mesh = src, subMeshIndex = s, transform = r.transform.worldToLocalMatrix }).ToArray();
				var mesh = new Mesh { name = r.name + "_" + rid };
				mesh.CombineMeshes(parts, false, true);
				mesh.RecalculateBounds();
				var asset = "Assets/Mesh/Unbatched/" + mesh.name + ".asset";
				AssetDatabase.CreateAsset(mesh, asset);
				Debug.Log("UNBATCH|" + path + "|" + fid + "|" + AssetDatabase.AssetPathToGUID(asset) + "|" + r.name + " subs=" + string.Join(",", subs) + " v=" + mesh.vertexCount + " b=" + mesh.bounds);
			}
		}
		AssetDatabase.SaveAssets();
	}
}
