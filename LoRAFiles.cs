using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using System.Text.RegularExpressions;
using System.Threading;

namespace ForgeNeoLora
{
    internal sealed class LoraJob
    {
        internal LoraFile File;
        internal string Target, Legacy;
        internal bool Existing;
    }

    internal static partial class Catalog
    {
        static readonly string[] Pictures = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".avif",
            ".jxl", ".heif", ".mp4", ".webm"};
        static readonly string[] Suffixes = new[] {".civitai.info", ".json", ".txt", ".description.txt",
            ".safetensors.civitai.info", ".safetensors.json", ".civitai.json", ".civitai.meta.json"}
            .Concat(Pictures).Concat(Pictures.Select(x => ".preview" + x)).ToArray();

        static string Stem(string path) { return Path.ChangeExtension(path, null); }

        static void CheckFolder(string root, string path)
        {
            // The chosen root may itself be a mounted model library. Never follow links below it.
            for (var dir = new DirectoryInfo(Path.GetDirectoryName(path));
                 dir != null && !dir.FullName.TrimEnd('\\').Equals(root.TrimEnd('\\'), StringComparison.OrdinalIgnoreCase);
                 dir = dir.Parent)
                if (dir.Exists && (dir.Attributes & FileAttributes.ReparsePoint) != 0)
                    throw new IOException("リンク先への自動整理を保留しました。");
        }

        internal static LoraJob Plan(LoraFile file, string root, HashSet<string> reserved, CancellationToken token)
        {
            string plain = file.Target(root);
            string legacy = file.LegacyTarget(root);
            CheckFolder(root, plain);
            string alternate = Stem(plain) + "_" + file.ModelId + "-" + file.VersionId + ".safetensors";
            string free = null;
            foreach (string path in new[] {plain, alternate})
            {
                if (reserved.Contains(path)) continue;
                if (File.Exists(path))
                {
                    if (!Matches(path, file.Sha, token)) continue;
                    reserved.Add(path);
                    return new LoraJob { File=file, Target=path, Existing=true };
                }
                if (free == null && !Directory.Exists(path) && !Suffixes.Any(s => File.Exists(Stem(path) + s)))
                    free = path;
            }
            if (free == null) throw new IOException("同名の別ファイルがあるため保留しました。");
            if (File.Exists(legacy))
            {
                CheckFolder(root, legacy);
                if ((File.GetAttributes(legacy) & FileAttributes.ReparsePoint) != 0)
                    throw new IOException("旧版のリンクを移動せずに残しました。");
            }
            else legacy = null;
            reserved.Add(free);
            return new LoraJob {File=file, Target=free, Legacy=legacy};
        }

        internal static void MoveLegacy(LoraJob job, CancellationToken token, Action<string> report)
        {
            if (!Matches(job.Legacy, job.File.Sha, token))
                throw new IOException("旧版ファイルはSHA-256が一致しないため移動しません。");
            string from = Stem(job.Legacy), to = Stem(job.Target);
            string oldFolder = Path.GetDirectoryName(job.Legacy);
            var sources = Suffixes.Select(s => from+s).Where(File.Exists).ToList();
            foreach (string path in Directory.EnumerateFiles(oldFolder))
                if (path.StartsWith(from + ".example.", StringComparison.OrdinalIgnoreCase) &&
                    Regex.IsMatch(path.Substring(from.Length), @"^\.example\.\d+\.(png|jpe?g|webp|gif|mp4|webm)$", RegexOptions.IgnoreCase))
                    sources.Add(path);
            sources.Add(job.Legacy);
            var paths = sources.Select(x => new { Old=x, New=to+x.Substring(from.Length) }).ToArray();
            if (paths.Any(x => File.Exists(x.New) || Directory.Exists(x.New) ||
                    (File.GetAttributes(x.Old) & FileAttributes.ReparsePoint) != 0))
                throw new IOException("移動先に同名ファイルがあるか、付属ファイルがリンクのため保留しました。");

            token.ThrowIfCancellationRequested();
            Directory.CreateDirectory(Path.GetDirectoryName(job.Target));
            // Move the model last. Never overwrite another file, including during recovery.
            int moved = 0;
            try
            {
                for (; moved < paths.Length; moved++) File.Move(paths[moved].Old, paths[moved].New);
            }
            catch
            {
                while (moved > 0)
                {
                    var pair = paths[--moved];
                    try { File.Move(pair.New, pair.Old); }
                    catch (Exception e) { report("移動の復元を確認してください　" + pair.New + "　" + e.Message); }
                }
                throw;
            }
            try { if (!Directory.EnumerateFileSystemEntries(oldFolder).Any()) Directory.Delete(oldFolder, false); }
            catch (IOException) { report("旧フォルダを残しました　" + oldFolder); }
            catch (UnauthorizedAccessException) { report("旧フォルダを残しました　" + oldFolder); }
        }

        static bool IsPreviewUrl(Uri url)
        {
            return url != null && url.IsAbsoluteUri && url.Scheme == "https" && url.IsDefaultPort &&
                url.UserInfo.Length == 0 &&
                (url.Host.Equals("image.civitai.com", StringComparison.OrdinalIgnoreCase) ||
                 url.Host.Equals("blobs-b2.civitai.com", StringComparison.OrdinalIgnoreCase));
        }

        static Dictionary<string,object> VersionInfo(LoraFile file, string key, CancellationToken token,
            Action<string> report)
        {
            var url = new Uri("https://civitai.com/api/v1/model-versions/" + file.VersionId);
            Dictionary<string,object> version = null;
            ReadUrl(url, key, token, report, stream => {
                using (var reader = new StreamReader(stream))
                    version = Json.Deserialize<Dictionary<string,object>>(reader.ReadToEnd());
            });
            if (version == null || Id(version, "id") != file.VersionId || Id(version, "modelId") != file.ModelId ||
                !Items(version, "files").Select(Obj).Any(f => Id(f,"id")==file.FileId &&
                    file.Sha.Equals(Text(Obj(Get(f,"hashes")), "SHA256"),StringComparison.OrdinalIgnoreCase)))
                throw new InvalidDataException("Civitaiのバージョンまたはファイルが一覧と一致しません。");
            version["model"] = file.Parent;
            version["creator"] = file.Creator;
            foreach (var img in Items(version, "images").Select(Obj)) img.Remove("local_file");
            return version;
        }

        static Dictionary<string,object> WebUIInfo(Dictionary<string,object> version)
        {
            var data = new Dictionary<string,object> {
                {"description",Text(Obj(Get(version,"model")),"description")},
                {"notes",Text(version,"description")}, {"preferred weight",0},
                {"sd version", Text(version,"baseModel")=="Illustrious" ? "SDXL" : "Unknown"}
            };
            string[] words = Items(version,"trainedWords").OfType<string>().Where(w=>!string.IsNullOrWhiteSpace(w)).ToArray();
            if (words.Length != 0) data["activation text"] = string.Join(words[0].Contains(",") ? " || " : ", ", words);
            foreach (var f in Items(version,"files").Select(Obj))
                if (Text(f,"type")=="VAE") data["vae"] = Text(f,"name");
            return data;
        }

        static void SaveJson(string target, object data, string key, CancellationToken token)
        {
            // Match Helper's ASCII-escaped JSON even on Windows with a non-UTF-8 code page.
            string json = Json.Serialize(data);
            if (key.Length >= 8 && json.Contains(key))
                throw new InvalidDataException("認証情報を含む応答は保存できません。");
            json = Regex.Replace(json, @"[^\x00-\x7f]", m => "\\u"+((int)m.Value[0]).ToString("x4"));
            string tmp = target+"."+Guid.NewGuid().ToString("N")+".part";
            try
            {
                File.WriteAllText(tmp, json, Encoding.ASCII);
                token.ThrowIfCancellationRequested();
                File.Move(tmp, target);
            }
            finally { if (File.Exists(tmp)) File.Delete(tmp); }
        }

        static Uri PreviewUrl(Dictionary<string,object> version)
        {
            foreach (var image in Items(version,"images").Select(Obj))
            {
                Uri url;
                string rating = Text(image,"nsfwLevel");
                if (Text(image,"type")!="image" || (rating!="1" && rating!="0") ||
                    !Uri.TryCreate(Text(image,"url"), UriKind.Absolute, out url) || !IsPreviewUrl(url)) continue;
                long width = Id(image, "width");
                if (width > 0 && width <= 16384)
                    url = new Uri(Regex.Replace(url.AbsoluteUri, @"/width=\d+/", "/width="+width+"/"));
                return url;
            }
            return null;
        }

        // data holds the first 16 bytes followed by the last 8, not the full image.
        static string ImageSuffix(byte[] data, long size)
        {
            if (data[0]==255 && data[1]==216 && data[2]==255 && data[22]==255 && data[23]==217) return ".jpg";
            if (data[0]==137 && Encoding.ASCII.GetString(data,1,7)=="PNG\r\n\x1a\n" &&
                Encoding.ASCII.GetString(data,16,4)=="IEND") return ".png";
            if (Encoding.ASCII.GetString(data,0,4)=="RIFF" && Encoding.ASCII.GetString(data,8,4)=="WEBP" &&
                BitConverter.ToUInt32(data,4)==size-8) return ".webp";
            if (Encoding.ASCII.GetString(data,0,4)=="GIF8" && data[23]==59) return ".gif";
            throw new InvalidDataException("プレビューの画像形式またはファイルの終端が不正です。");
        }

        static void SavePreview(Stream input, string stem, CancellationToken token)
        {
            string temp = stem + "." + Guid.NewGuid().ToString("N") + ".part";
            try
            {
                byte[] signature = new byte[24];
                long total;
                using (var file = new FileStream(temp,FileMode.CreateNew,FileAccess.ReadWrite,FileShare.None))
                {
                    byte[] buf = new byte[65536];
                    int n;
                    while ((n=input.Read(buf,0,buf.Length))>0)
                    {
                        token.ThrowIfCancellationRequested();
                        if (file.Length+n > 64L*1024*1024) throw new InvalidDataException("プレビューが64 MiBを超えています。");
                        file.Write(buf,0,n);
                    }
                    total=file.Length;
                    if (total < 24) throw new InvalidDataException("画像データが不完全です。");
                    file.Position=0;
                    file.Read(signature,0,16);
                    file.Position=total-8;
                    file.Read(signature,16,8);
                }
                token.ThrowIfCancellationRequested();
                File.Move(temp,stem+".preview"+ImageSuffix(signature,total));
            }
            finally { if (File.Exists(temp)) File.Delete(temp); }
        }

        internal static void AddInfo(LoraJob job, string key, CancellationToken token, Action<string> report)
        {
            string stem=Stem(job.Target), info=stem+".civitai.info", web=stem+".json";
            if (!File.Exists(info) && File.Exists(job.Target+".civitai.info")) info=job.Target+".civitai.info";
            bool preview = !Pictures.Any(ext=>File.Exists(stem+ext) || File.Exists(stem+".preview"+ext));
            if (!preview && File.Exists(info) && File.Exists(web)) return;
            report("付属情報を確認中　"+Path.GetFileName(job.Target));
            Dictionary<string,object> version;
            if (File.Exists(info))
            {
                version = Json.Deserialize<Dictionary<string,object>>(File.ReadAllText(info));
                if (version==null || Id(version,"id")!=job.File.VersionId || Id(version,"modelId")!=job.File.ModelId)
                    throw new InvalidDataException("既存の情報とバージョンが異なるため、上書きしません。");
            }
            else
            {
                version = VersionInfo(job.File,key,token,report);
                SaveJson(info,version,key,token);
            }
            if (!File.Exists(web)) SaveJson(web,WebUIInfo(version),key,token);
            if (preview)
            {
                Uri url = PreviewUrl(version);
                if (url == null) report("対象のPGプレビューなし　"+job.File.FileName);
                else ReadUrl(url,"",token,report,stream=>SavePreview(stream,stem,token));
            }
        }
    }
}
