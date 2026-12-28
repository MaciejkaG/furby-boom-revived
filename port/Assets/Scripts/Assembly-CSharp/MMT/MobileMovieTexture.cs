using UnityEngine;
using UnityEngine.Video;

namespace MMT
{
	// The original drove a 32-bit Theora library. This keeps its interface but plays converted
	// copies of the same videos (Resources/OldVideos) through Unity's own player.
	public class MobileMovieTexture : MonoBehaviour
	{
		public delegate void OnFinished(MobileMovieTexture sender);

		// Some callers start listening for the end 0.25 s after asking for the video.
		private const float MissingVideoSeconds = 0.5f;
		private const float StartTimeoutSeconds = 5f;

		[SerializeField]
		private string m_path;
		[SerializeField]
		private bool m_absolutePath;
		[SerializeField]
		private Material[] m_movieMaterials;
		[SerializeField]
		private bool m_playAutomatically = true;
		[SerializeField]
		private bool m_advance = true;
		[SerializeField]
		private int m_loopCount = -1;
		[SerializeField]
		private float m_playSpeed = 1f;
		[SerializeField]
		private bool m_scanDuration = true;
		[SerializeField]
		private bool m_seekKeyFrame;

		private VideoPlayer m_video;
		private RenderTexture m_target;
		private bool m_open;
		private bool m_finished = true;
		private bool m_started;
		private float m_giveUpAt;

		public string Path { get { return m_path; } set { m_path = value; } }
		public bool AbsolutePath { get { return m_absolutePath; } set { m_absolutePath = value; } }
		public Material[] MovieMaterial { get { return m_movieMaterials; } }
		public bool PlayAutomatically { set { m_playAutomatically = value; } }
		public int LoopCount { get { return m_loopCount; } set { m_loopCount = value; } }
		public float PlaySpeed { get { return m_playSpeed; } set { m_playSpeed = value; } }
		public bool ScanDuration { get { return m_scanDuration; } set { m_scanDuration = value; } }
		public bool SeekKeyFrame { get { return m_seekKeyFrame; } set { m_seekKeyFrame = value; } }
		private VideoClip Clip { get { return m_video != null ? m_video.clip : null; } }
		public int Width { get { return Clip != null ? (int)Clip.width : 0; } }
		public int Height { get { return Clip != null ? (int)Clip.height : 0; } }
		public float AspectRatio { get { return Height > 0 ? (float)Width / Height : 1f; } }
		public double FPS { get { return Clip != null ? Clip.frameRate : 1.0; } }
		public double duration { get { return Clip != null ? Clip.length : 0.0; } }
		public bool isPlaying { get { return m_open && !m_finished && m_advance; } }
		public bool pause { get { return !m_advance; } set { m_advance = !value; } }
		public double playPosition
		{
			get { return m_video != null ? m_video.time : 0.0; }
			set { if (m_video != null) m_video.time = value; }
		}

		public event OnFinished onFinished;

		private void Awake()
		{
			if (m_playAutomatically)
			{
				Play();
			}
		}

		public void Play()
		{
			Close();
			m_open = true;
			m_finished = false;
			m_started = false;
			string name = System.IO.Path.GetFileNameWithoutExtension(m_path ?? string.Empty);
			VideoClip clip = Resources.Load<VideoClip>("OldVideos/" + name);
			if (clip == null)
			{
				Debug.LogWarning("Converted video missing: " + m_path);
				m_giveUpAt = Time.realtimeSinceStartup + MissingVideoSeconds;
				return;
			}
			Debug.Log("Playing video: " + name);
			m_giveUpAt = Time.realtimeSinceStartup + StartTimeoutSeconds;
			m_target = new RenderTexture((int)clip.width, (int)clip.height, 0);
			RenderTexture previous = RenderTexture.active;
			RenderTexture.active = m_target;
			GL.Clear(false, true, Color.black);
			RenderTexture.active = previous;
			m_video = gameObject.AddComponent<VideoPlayer>();
			m_video.playOnAwake = false;
			m_video.audioOutputMode = VideoAudioOutputMode.None; // the game plays the sound separately
			m_video.renderMode = VideoRenderMode.RenderTexture;
			m_video.targetTexture = m_target;
			m_video.isLooping = m_loopCount == -1;
			m_video.playbackSpeed = Mathf.Max(m_playSpeed, 0f);
			m_video.clip = clip;
			m_video.loopPointReached += OnEnd;
			m_video.errorReceived += OnError;
			SetMaterials(m_target);
			m_video.Play();
		}

		public void Stop()
		{
			m_finished = true;
			Close();
		}

		private void Update()
		{
			if (!m_open || m_finished)
			{
				return;
			}
			if (m_video != null)
			{
				if (m_started && m_advance == m_video.isPaused)
				{
					if (m_advance) m_video.Play(); else m_video.Pause();
				}
				m_started |= m_video.frame > 0;
			}
			if (!m_started && Time.realtimeSinceStartup > m_giveUpAt)
			{
				Finish();
			}
		}

		private void OnEnd(VideoPlayer source)
		{
			if (!source.isLooping)
			{
				Finish();
			}
		}

		private void OnError(VideoPlayer source, string message)
		{
			// Update ends playback once the timeout passes, after callers are listening.
			Debug.LogWarning("Video error: " + message);
			m_started = false;
			m_giveUpAt = Time.realtimeSinceStartup + MissingVideoSeconds;
		}

		private void Finish()
		{
			m_finished = true;
			if (onFinished != null)
			{
				onFinished(this);
			}
		}

		private void Close()
		{
			m_open = false;
			if (m_video != null)
			{
				m_video.loopPointReached -= OnEnd;
				m_video.errorReceived -= OnError;
				m_video.Stop();
				Destroy(m_video);
				m_video = null;
			}
			if (m_target != null)
			{
				SetMaterials(null);
				m_target.Release();
				Destroy(m_target);
				m_target = null;
			}
		}

		private void SetMaterials(Texture texture)
		{
			if (m_movieMaterials == null)
			{
				return;
			}
			foreach (Material material in m_movieMaterials)
			{
				if (material != null)
				{
					SetTextures(material, texture);
				}
			}
		}

		private static void SetTextures(Material material, Texture texture)
		{
			material.SetTexture("_YTex", texture);
			material.SetTextureScale("_YTex", Vector2.one);
			material.SetTextureOffset("_YTex", Vector2.zero);
		}

		public void SetTextures(Material material)
		{
			SetTextures(material, m_target);
		}

		public void RemoveTextures(Material material)
		{
			material.SetTexture("_YTex", null);
		}

		private void OnDestroy()
		{
			Close();
		}
	}
}
