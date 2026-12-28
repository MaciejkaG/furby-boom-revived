using System.Linq;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEditor.iOS.Xcode;
using UnityEditor.Callbacks;
using UnityEngine;

public static class FurbyBuild
{
	// FURBY_SIMULATOR=1 builds for the iOS Simulator and allows http, to test against a local server.
	static readonly bool Simulator = System.Environment.GetEnvironmentVariable("FURBY_SIMULATOR") == "1";
	static readonly string Out = Simulator ? "../work/xcode-sim" : "../work/xcode";

	// Personal settings come from local.env through tools/config.sh, so they never end up in the project files.
	static string Env(string name)
	{
		var v = System.Environment.GetEnvironmentVariable(name);
		if (string.IsNullOrEmpty(v)) throw new BuildFailedException(name + " is not set. Build with tools/build.sh, which reads local.env.");
		return v;
	}

	static void SetIdentity(string bundleId, string team)
	{
		PlayerSettings.SetApplicationIdentifier(NamedBuildTarget.iOS, bundleId);
		PlayerSettings.iOS.appleDeveloperTeamID = team;
	}

	public static void ExportIOS()
	{
		var t = NamedBuildTarget.iOS;
		SetIdentity(Env("FURBY_BUNDLE_ID"), Env("FURBY_TEAM"));
		PlayerSettings.SetScriptingBackend(t, ScriptingImplementation.IL2CPP);
		PlayerSettings.SetArchitecture(t, 1); // ARM64
		// PlayMaker and the JSON code find types by name, so strip as little as possible.
		PlayerSettings.SetManagedStrippingLevel(t, ManagedStrippingLevel.Minimal);
		PlayerSettings.SetIl2CppCodeGeneration(t, Il2CppCodeGeneration.OptimizeSize);
		FurbyBatch.Off(BuildTarget.iOS);
		PlayerSettings.bundleVersion = "1.9.0";
		PlayerSettings.iOS.targetOSVersionString = "15.0";
		PlayerSettings.iOS.sdkVersion = Simulator ? iOSSdkVersion.SimulatorSDK : iOSSdkVersion.DeviceSDK;
		PlayerSettings.iOS.simulatorSdkArchitecture = AppleMobileArchitectureSimulator.ARM64;
		PlayerSettings.insecureHttpOption = Simulator ? InsecureHttpOption.AlwaysAllowed : InsecureHttpOption.NotAllowed;
		PlayerSettings.iOS.appleEnableAutomaticSigning = true;
		PlayerSettings.iOS.microphoneUsageDescription = "Listens for your Furby toy.";
		PlayerSettings.iOS.cameraUsageDescription = "Scans Furby QR codes.";
		PlayerSettings.defaultInterfaceOrientation = UIOrientation.Portrait;
		var r = BuildPipeline.BuildPlayer(new BuildPlayerOptions
		{
			scenes = EditorBuildSettings.scenes.Where(s => s.enabled).Select(s => s.path).ToArray(),
			target = BuildTarget.iOS,
			locationPathName = Out,
			options = BuildOptions.None
		});
		Debug.Log("FURBYBUILD " + r.summary.result + " errors=" + r.summary.totalErrors + " size=" + r.summary.totalSize);
		SetIdentity("com.example.furbyboom", "");
		PlayerSettings.iOS.sdkVersion = iOSSdkVersion.DeviceSDK;
		PlayerSettings.insecureHttpOption = InsecureHttpOption.NotAllowed;
		AssetDatabase.SaveAssets();
		if (r.summary.result != BuildResult.Succeeded) EditorApplication.Exit(2);
	}

	[PostProcessBuild]
	public static void AddSceneManifest(BuildTarget target, string path)
	{
		if (target != BuildTarget.iOS) return;
		var file = System.IO.Path.Combine(path, "Info.plist");
		var plist = new PlistDocument();
		plist.ReadFromFile(file);
		var manifest = plist.root.CreateDict("UIApplicationSceneManifest");
		manifest.SetBoolean("UIApplicationSupportsMultipleScenes", false);
		var scene = manifest.CreateDict("UISceneConfigurations").CreateArray("UIWindowSceneSessionRoleApplication").AddDict();
		scene.SetString("UISceneConfigurationName", "Default");
		scene.SetString("UISceneDelegateClassName", "FurbySceneDelegate");
		plist.WriteToFile(file);
	}
}
