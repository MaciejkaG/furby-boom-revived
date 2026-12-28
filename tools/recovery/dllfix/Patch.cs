using System; using System.Linq; using Mono.Cecil; using Mono.Cecil.Cil;
static class Patch {
  // in, shim, out, searchDirs
  public static void Run(string src, string shimPath, string dst, IAssemblyResolver res) {
    using var a = AssemblyDefinition.ReadAssembly(src, new ReaderParameters{AssemblyResolver=res, InMemory=true});
    using var s = AssemblyDefinition.ReadAssembly(shimPath, new ReaderParameters{AssemblyResolver=res, InMemory=true});
    var m = a.MainModule; var shim = s.MainModule.GetType("LegacyUnity.Shim");
    var scope = new AssemblyNameReference(s.Name.Name, s.Name.Version); m.AssemblyReferences.Add(scope);
    int calls=0, types=0;
    foreach (var t in m.GetTypes()) foreach (var me in t.Methods.Where(x=>x.HasBody)) foreach (var i in me.Body.Instructions)
      if (i.Operand is MethodReference r && (r.DeclaringType.FullName is "UnityEngine.Application" or "UnityEngine.GameObject" or "UnityEngine.GUITexture" or "UnityEngine.Screen" or "UnityEngine.Texture2D")) {
        var h = shim.Methods.FirstOrDefault(x=>x.Name==r.Name);
        if (h!=null) { i.OpCode=OpCodes.Call; i.Operand=m.ImportReference(h); calls++; }
      }
    foreach (var t in m.GetTypeReferences().ToList())
      if (t.Namespace=="UnityEngine" && (t.Resolve()==null || t.Name is "GUIText" or "GUITexture") && s.MainModule.GetType("LegacyUnity."+t.Name)!=null) { t.Namespace="LegacyUnity"; t.Scope=scope; types++; }
    a.Write(dst); Console.WriteLine($"patched calls={calls} types={types}");
  }
}
