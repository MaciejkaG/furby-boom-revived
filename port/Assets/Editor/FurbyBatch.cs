using System.Reflection;
using UnityEditor;
using UnityEngine;
// The game's 2014 shaders do maths in object space, so merging objects changes their shading from frame to frame.
public static class FurbyBatch
{
	public static void Off(BuildTarget t)
	{
		const BindingFlags F = BindingFlags.Static | BindingFlags.NonPublic;
		var a = new object[] { t, 0, 0 };
		typeof(PlayerSettings).GetMethod("GetBatchingForPlatform", F).Invoke(null, a);
		Debug.Log("FURBYBATCH was static=" + a[1] + " dynamic=" + a[2]);
		typeof(PlayerSettings).GetMethod("SetBatchingForPlatform", F).Invoke(null, new object[] { t, 0, 0 });
		typeof(PlayerSettings).GetMethod("GetBatchingForPlatform", F).Invoke(null, a);
		Debug.Log("FURBYBATCH now static=" + a[1] + " dynamic=" + a[2]);
	}
}
