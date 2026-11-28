using System;
using System.Diagnostics;
using System.IO;
using UnityEditor;
using UnityEngine;

namespace Scenebits.Unity3DS
{
    [Serializable] sealed class SDKRequest
    {
        public int schemaVersion;
        public bool captureWindow;
        public string adapterId, adapterEntryPoint, adapterConfiguration, hardware, format, configuration;
        public SDKRequest(ThreeDSSettings settings)
        {
            var adapter = GameAdapters.Resolve(settings.gameSettings);
            var request = adapter.CreateRequest(settings.gameSettings);
            schemaVersion = 2; adapterId = adapter.Id; adapterEntryPoint = request.entryPoint; adapterConfiguration = request.configurationJson;
            hardware = settings.hardware; format = settings.format; configuration = settings.configuration;
            captureWindow = HostSettings.CaptureWindow;
        }
    }
    [Serializable] public sealed class SDKJob
    {
        public string operation, state, logPath, statusPath, error, rom, sourceId, adapterId, sessionPath, framePath, captureWarning, emulatorData;
        public int exitCode, emulatorPid;
        public bool captureEnabled;
        public bool Busy => state == "queued" || state == "building" || state == "starting-emulator" || state == "emulating" || state == "paused";
        public bool Emulating => state == "emulating" || state == "paused" || state == "starting-emulator";
    }

    [InitializeOnLoad]
    public static class SDK
    {
        static string Key => "Scenebits.Unity3DS.Session." + Application.dataPath;
        static SDK()
        {
            AssemblyReloadEvents.beforeAssemblyReload += Stop;
            EditorApplication.quitting += Stop;
        }
        public static SDKJob Status()
        {
            var path = SessionState.GetString(Key, "");
            return File.Exists(path) ? JsonUtility.FromJson<SDKJob>(File.ReadAllText(path)) : new SDKJob { state = "idle" };
        }
        public static string Invoke(string action, ThreeDSSettings settings, string operation = "build")
        {
            if (Application.platform != RuntimePlatform.OSXEditor) throw new NotSupportedException("The initial SDK host is macOS.");
            var root = HostSettings.PackageRoot;
            var directory = Path.Combine(HostSettings.Project, "Library/Scenebits3DS");
            Directory.CreateDirectory(directory);
            var path = Path.Combine(directory, "request-" + Guid.NewGuid().ToString("N") + ".json");
            File.WriteAllText(path, JsonUtility.ToJson(new SDKRequest(settings), true));
            try
            {
                var args = HostSettings.Quote(HostSettings.SDKScript) + " " + action +
                    " --project " + HostSettings.Quote(HostSettings.Project) + " --profile " + HostSettings.Quote(path) + " --operation " + operation;
                var info = new ProcessStartInfo(HostSettings.Python, args) { UseShellExecute = false, CreateNoWindow = true,
                    RedirectStandardOutput = true, RedirectStandardError = true, WorkingDirectory = root };
                using (var process = Process.Start(info))
                {
                    var output = process.StandardOutput.ReadToEndAsync();
                    var errors = process.StandardError.ReadToEndAsync();
                    if (!process.WaitForExit(10000)) { process.Kill(); throw new TimeoutException("SDK startup timed out."); }
                    var result = output.GetAwaiter().GetResult();
                    var stderr = errors.GetAwaiter().GetResult();
                    if (process.ExitCode != 0) throw new InvalidOperationException(result + stderr);
                    return result;
                }
            }
            finally { File.Delete(path); }
        }
        public static SDKJob Start(ThreeDSSettings settings, bool run)
        {
            if (EditorApplication.isPlayingOrWillChangePlaymode) throw new InvalidOperationException("Stop Unity Play Mode before SDK Build or 3DS Play.");
            var job = JsonUtility.FromJson<SDKJob>(Invoke("start", settings, run ? "build-run" : "build"));
            SessionState.SetString(Key, job.statusPath);
            return job;
        }
        public static void Control(string action)
        {
            var job = Status();
            if (!job.Busy || string.IsNullOrEmpty(job.sessionPath)) return;
            // The worker consumes an atomic request. No process lookup or global kill from Unity.
            var path = Path.Combine(job.sessionPath, "control.json");
            var pending = path + ".pending";
            File.WriteAllText(pending, "{\"action\":\"" + action + "\",\"nonce\":\"" + Guid.NewGuid().ToString("N") + "\"}");
            if (File.Exists(path)) File.Replace(pending, path, null);
            else File.Move(pending, path);
        }
        public static void Stop() => Control("stop");
    }
}
