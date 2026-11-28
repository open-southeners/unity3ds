using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;

namespace Scenebits.Unity3DS
{
    // Machine-local preferences are separate from versioned project profiles.
    public static class HostSettings
    {
        static string Key(string name) => "Scenebits.Unity3DS." + Application.dataPath + "." + name;
        public static string Project => Path.GetFullPath(Path.Combine(Application.dataPath, ".."));
        public static string PackageRoot => UnityEditor.PackageManager.PackageInfo.FindForAssembly(typeof(HostSettings).Assembly)?.resolvedPath
            ?? throw new InvalidOperationException("Install Scenebits 3DS through Package Manager.");
        public static string SDKScript => Path.Combine(PackageRoot, "Tools~/sdk.py");
        public static string Python
        {
            get => EditorPrefs.GetString(Key("python"), FindPython());
            set => EditorPrefs.SetString(Key("python"), value);
        }
        public static bool CaptureWindow
        {
            get => EditorPrefs.GetBool(Key("captureWindow"), false);
            set => EditorPrefs.SetBool(Key("captureWindow"), value);
        }
        static string FindPython()
        {
            var paths = (Environment.GetEnvironmentVariable("PATH") ?? "").Split(Path.PathSeparator)
                .Concat(new[] { "/opt/homebrew/bin", "/usr/local/bin", "/usr/bin" });
            return paths.Select(p => Path.Combine(p, "python3")).FirstOrDefault(File.Exists) ?? "python3";
        }
        // ProcessStartInfo argument parsing; no shell invocation.
        public static string Quote(string value) => "\"" + value.Replace("\\", "\\\\").Replace("\"", "\\\"") + "\"";
        public static string LogTail(SDKJob job)
        {
            if (job == null || !File.Exists(job.logPath)) return "No job output yet.";
            using (var stream = new FileStream(job.logPath, FileMode.Open, FileAccess.Read, FileShare.ReadWrite))
            {
                if (stream.Length > 16000) stream.Seek(-16000, SeekOrigin.End);
                using (var reader = new StreamReader(stream)) return reader.ReadToEnd();
            }
        }
    }
}
