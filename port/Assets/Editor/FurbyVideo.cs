using System.Linq;
using UnityEditor;
using UnityEngine;
using UnityEngine.Video;

// Converts the game's Theora videos to H.264, which iPhones can play.
public class FurbyVideo : AssetPostprocessor
{
	void OnPreprocessAsset()
	{
		var v = assetImporter as VideoClipImporter;
		if (v == null || !assetPath.StartsWith("Assets/Resources/OldVideos/")) return;
		v.importAudio = false;
		v.defaultTargetSettings = new VideoImporterTargetSettings
		{
			enableTranscoding = true, codec = VideoCodec.H264, resizeMode = VideoResizeMode.OriginalSize,
			aspectRatio = VideoEncodeAspectRatio.NoScaling, customWidth = 0, customHeight = 0,
			bitrateMode = VideoBitrateMode.High, spatialQuality = VideoSpatialQuality.HighSpatialQuality
		};
	}

	public static void Check()
	{
		AssetDatabase.Refresh();
		foreach (var c in Resources.LoadAll<VideoClip>("OldVideos").OrderBy(c => c.name))
			Debug.Log("FURBYVIDEO " + c.name + " " + c.width + "x" + c.height + " " + c.length.ToString("0.0") + "s frames=" + c.frameCount);
	}
}
