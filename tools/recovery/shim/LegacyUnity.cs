using System;
using UnityEngine;

// Inert stand-ins for APIs Unity removed, used only by the patched PlayMaker.dll.
namespace LegacyUnity
{
	public class RPC : Attribute { }
	public class GUIText : Behaviour { }
	public class GUITexture : Behaviour { }
	public struct NetworkPlayer { }
	public struct NetworkMessageInfo { }
	public enum NetworkConnectionError { NoError = 0 }
	public enum NetworkDisconnection { LostConnection = 20, Disconnected = 19 }
	public enum MasterServerEvent { RegistrationFailedGameName = 0 }
	public class BitStream
	{
		public bool isWriting { get { return false; } }
		public void Serialize(ref bool v) { }
		public void Serialize(ref char v) { }
		public void Serialize(ref int v) { }
		public void Serialize(ref float v) { }
		public void Serialize(ref Quaternion v) { }
		public void Serialize(ref Vector3 v) { }
	}
	[Obsolete]
	public static class Shim
	{
		public static bool get_isWebPlayer() { return false; }
		public static GUIText get_guiText(GameObject g) { return null; }
		public static GUITexture get_guiTexture(GameObject g) { return null; }
		public static Rect get_pixelInset(GUITexture t) { return default(Rect); }
		public static bool get_showCursor() { return Cursor.visible; }
		public static void set_showCursor(bool v) { Cursor.visible = v; }
		public static bool LoadImage(Texture2D t, byte[] d) { return ImageConversion.LoadImage(t, d); }
		public static Collider get_collider(GameObject g) { return g.GetComponent<Collider>(); }
		public static Renderer get_renderer(GameObject g) { return g.GetComponent<Renderer>(); }
		public static Rigidbody get_rigidbody(GameObject g) { return g.GetComponent<Rigidbody>(); }
	}
}
