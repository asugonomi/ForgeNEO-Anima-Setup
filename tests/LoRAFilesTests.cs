using System;
using System.Collections.Generic;
using System.IO;
using System.Threading;
using ForgeNeoLora;

// Compile with LoRACatalog.cs and LoRAFiles.cs. No network or existing library needed.
class LoRAFilesTests
{
    static void Require(bool ok) { if (!ok) throw new Exception("LoRA storage test failed"); }

    static void Main()
    {
        string root = Path.Combine(Path.GetTempPath(), "forge-lora-" + Guid.NewGuid().ToString("N"));
        var token = CancellationToken.None;
        var file = new LoraFile { Family="Anima", Category="キャラクター", FileName="sample.v1.safetensors",
            ModelId=123, VersionId=456, Sha="ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad" };
        string old = file.LegacyTarget(root);
        string path = file.Target(root);
        Directory.CreateDirectory(Path.GetDirectoryName(old));
        try
        {
            Require(old == Path.Combine(root, @"Anima\その他キャラ\123-456\sample.v1.safetensors"));
            Require(path == Path.Combine(root, @"Anima\キャラクター\sample.v1.safetensors"));
            File.WriteAllText(old, "abc");
            string note = Path.ChangeExtension(old, ".json");
            File.WriteAllText(note, "custom");
            var plan = Catalog.Plan(file, root, new HashSet<string>(), token);
            // A file in use must not leave the metadata separated from the original.
            using (File.Open(old, FileMode.Open, FileAccess.Read, FileShare.Read))
            {
                try { Catalog.MoveLegacy(plan, token, Console.WriteLine); Require(false); }
                catch (IOException) { Require(File.Exists(old) && File.Exists(note) && !File.Exists(path)); }
            }
            Catalog.MoveLegacy(plan, token, Console.WriteLine);
            Require(!Directory.Exists(Path.GetDirectoryName(old)));
            Require(File.ReadAllText(Path.ChangeExtension(path, ".json"))=="custom");
            Require(Catalog.Plan(file, root, new HashSet<string>(), token).Existing);
            File.WriteAllText(path, "different");
            Require(Catalog.Plan(file, root, new HashSet<string>(), token).Target.EndsWith("sample.v1_123-456.safetensors"));
            Require(File.ReadAllText(path)=="different");
            Console.WriteLine("PASS layout, interrupted move, cleanup, notes, reuse and collision");
        }
        finally { Directory.Delete(root,true); }
    }
}
