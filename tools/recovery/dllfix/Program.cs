using System; using System.IO; using System.Linq; using System.Collections.Generic; using Mono.Cecil;
// args: scan <searchDir;searchDir> <dll>...
var res = new DefaultAssemblyResolver(); foreach (var d in args[1].Split(';')) res.AddSearchDirectory(d);
if (args[0]=="patch") { Patch.Run(args[2],args[3],args[4],res); return; }
foreach (var p in args.Skip(2)) {
  using var a = AssemblyDefinition.ReadAssembly(p, new ReaderParameters{AssemblyResolver=res, InMemory=true});
  var bad = new SortedSet<string>();
  foreach (var t in a.MainModule.GetTypeReferences()) { try { if (t.Resolve()==null) bad.Add("T "+t.FullName); } catch (Exception e) { bad.Add("T "+t.FullName+" !"+e.GetType().Name); } }
  foreach (var m in a.MainModule.GetMemberReferences()) { if (m.DeclaringType is ArrayType) continue; try { if (m.Resolve()==null) bad.Add("M "+m.FullName); } catch (Exception e) { bad.Add("M "+m.FullName+" !"+e.GetType().Name); } }
  Console.WriteLine("== "+Path.GetFileName(p)+" unresolved="+bad.Count); foreach (var b in bad.Take(60)) Console.WriteLine("  "+b);
}
