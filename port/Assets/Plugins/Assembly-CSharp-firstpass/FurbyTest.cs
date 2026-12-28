using System;
using System.Collections.Generic;
using System.IO;
using System.Globalization;
using UnityEngine;

// Test aid. Does nothing unless the app is launched with FURBY_TEST=1, so a normal launch from the icon is unaffected.
// FURBY_VOLUME (0..1) caps the sound. Documents/cmd.txt holds lines of "<id> x1 y1 x2 y2 seconds",
// in pixels from the top left; each new id is played once as a one-finger touch.
[DefaultExecutionOrder(-32000)]
public class FurbyTest : MonoBehaviour
{
	// FURBY_SERVER (host:port): a local copy of the server to use instead of the real one, over plain http.
	// Null in normal play. Needs a build made with FURBY_SIMULATOR=1, because others refuse http.
	public static string Server
	{
		get
		{
			if (Environment.GetEnvironmentVariable("FURBY_TEST") != "1") return null;
			var s = Environment.GetEnvironmentVariable("FURBY_SERVER");
			return string.IsNullOrEmpty(s) ? null : s;
		}
	}

	private static readonly List<Touch> s_touches = new List<Touch>();
	private readonly Queue<float[]> m_queue = new Queue<float[]>();
	private float m_cap = 1f, m_nextPoll, m_start;
	private int m_lastId;
	private float[] m_current;
	private Vector2 m_pos;
	private string m_file;

	// Same names as UnityEngine.Input, which these fall back to. Game scripts call these instead.
	public static int touchCount { get { return Input.touchCount + s_touches.Count; } }

	public static Touch GetTouch(int i)
	{
		return i < Input.touchCount ? Input.GetTouch(i) : s_touches[i - Input.touchCount];
	}

	public static Touch[] touches
	{
		get
		{
			if (s_touches.Count == 0) return Input.touches;
			var all = new List<Touch>(Input.touches);
			all.AddRange(s_touches);
			return all.ToArray();
		}
	}

	public static Vector3 mousePosition { get { return s_touches.Count > 0 ? (Vector3)s_touches[0].position : Input.mousePosition; } }

	public static bool GetMouseButton(int b)
	{
		return Input.GetMouseButton(b) || (b == 0 && s_touches.Count > 0 && s_touches[0].phase != TouchPhase.Ended);
	}

	public static bool GetMouseButtonDown(int b)
	{
		return Input.GetMouseButtonDown(b) || (b == 0 && s_touches.Count > 0 && s_touches[0].phase == TouchPhase.Began);
	}

	public static bool GetMouseButtonUp(int b)
	{
		return Input.GetMouseButtonUp(b) || (b == 0 && s_touches.Count > 0 && s_touches[0].phase == TouchPhase.Ended);
	}

	[RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
	private static void Boot()
	{
		if (Environment.GetEnvironmentVariable("FURBY_TEST") != "1") return;
		var t = new GameObject("FurbyTest").AddComponent<FurbyTest>();
		DontDestroyOnLoad(t.gameObject);
		float v;
		if (float.TryParse(Environment.GetEnvironmentVariable("FURBY_VOLUME"), NumberStyles.Float, CultureInfo.InvariantCulture, out v)) t.m_cap = Mathf.Clamp01(v);
		AudioListener.volume = Mathf.Min(AudioListener.volume, t.m_cap);
		t.m_file = Path.Combine(Application.persistentDataPath, "cmd.txt");
		if (File.Exists(t.m_file)) File.Delete(t.m_file);
		Debug.Log("FURBYTEST on, volume cap " + t.m_cap);
	}

	private void LateUpdate()
	{
		if (AudioListener.volume > m_cap) AudioListener.volume = m_cap;
	}

	private void Update()
	{
		s_touches.Clear();
		if (Time.realtimeSinceStartup > m_nextPoll)
		{
			m_nextPoll = Time.realtimeSinceStartup + 0.25f;
			try { Poll(); } catch (Exception e) { Debug.Log("FURBYTEST poll: " + e.Message); }
		}
		var t = new Touch { fingerId = 0, tapCount = 1 };
		if (m_current == null)
		{
			if (m_queue.Count == 0) return;
			m_current = m_queue.Dequeue();
			m_start = Time.realtimeSinceStartup;
			m_pos = Point(0f);
			t.phase = TouchPhase.Began;
			t.position = m_pos;
			Debug.Log("FURBYTEST touch " + m_current[0] + " at " + m_pos);
		}
		else
		{
			float k = Mathf.Clamp01((Time.realtimeSinceStartup - m_start) / Mathf.Max(0.05f, m_current[5]));
			Vector2 p = Point(k);
			t.deltaPosition = p - m_pos;
			t.phase = k >= 1f ? TouchPhase.Ended : (p == m_pos ? TouchPhase.Stationary : TouchPhase.Moved);
			t.position = m_pos = p;
			if (k >= 1f) m_current = null;
		}
		s_touches.Add(t);
	}

	private Vector2 Point(float k)
	{
		return new Vector2(Mathf.Lerp(m_current[1], m_current[3], k), Screen.height - Mathf.Lerp(m_current[2], m_current[4], k));
	}

	private void Poll()
	{
		if (!File.Exists(m_file)) return;
		foreach (var line in File.ReadAllLines(m_file))
		{
			var f = line.Split(new[] { ' ' }, StringSplitOptions.RemoveEmptyEntries);
			if (f.Length != 6) continue;
			var c = Array.ConvertAll(f, x => float.Parse(x, CultureInfo.InvariantCulture));
			if ((int)c[0] <= m_lastId) continue;
			m_lastId = (int)c[0];
			m_queue.Enqueue(c);
		}
	}
}
