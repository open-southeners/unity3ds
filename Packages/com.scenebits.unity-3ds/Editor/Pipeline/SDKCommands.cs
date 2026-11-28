using System;
using UnityEditor;
using Unity.Pipeline.Commands;

namespace Scenebits.Unity3DS
{
    public static class SDKCommands
    {
        static ThreeDSSettings Profile(string path)
        {
            var profile = AssetDatabase.LoadAssetAtPath<ThreeDSSettings>(path);
            return profile ? profile : throw new ArgumentException("Choose a 3DS profile asset: " + path);
        }
        [CliCommand("scenebits_3ds_open", "Open 3DS SDK profiles and local tools.")]
        public static string Open() { SDKWindow.Open(); return "Opened 3DS Build Profiles"; }
        [CliCommand("scenebits_3ds_validate", "Validate a project-owned 3DS profile.")]
        public static string Validate(string profilePath) => SDK.Invoke("validate", Profile(profilePath));
        [CliCommand("scenebits_3ds_build", "Export and build a native 3DS profile; optionally launch Azahar.")]
        public static SDKJob Build(string profilePath, bool run = false) => SDK.Start(Profile(profilePath), run);
        [CliCommand("scenebits_3ds_status", "Read the current project's SDK session status.")]
        public static SDKJob Status() => SDK.Status();
        [CliCommand("scenebits_3ds_stop", "Stop this project's owned emulator session.")]
        public static string Stop() { SDK.Stop(); return "Stop requested"; }
    }
}
