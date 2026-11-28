using System;
using System.IO;
using UnityEditor;
using UnityEngine;

namespace Scenebits.Unity3DS
{
    public sealed class ThreeDSGameWindow : EditorWindow
    {
        Texture2D frame;
        DateTime modified;
        string error = "";
        [MenuItem("Window/Scenebits/3DS Game")]
        public static void Open() => GetWindow<ThreeDSGameWindow>("3DS Game").Show();
        void OnEnable() => EditorApplication.update += Refresh;
        void OnDisable()
        {
            EditorApplication.update -= Refresh;
            if (frame) DestroyImmediate(frame);
        }
        void Refresh()
        {
            try
            {
                var job = SDK.Status();
                if (!job.captureEnabled || !job.Busy)
                {
                    if (frame) DestroyImmediate(frame);
                    modified = default;
                    Repaint();
                    return;
                }
                if (File.Exists(job.framePath) && File.GetLastWriteTimeUtc(job.framePath) != modified)
                {
                    modified = File.GetLastWriteTimeUtc(job.framePath);
                    if (!frame) frame = new Texture2D(2, 2) { hideFlags = HideFlags.HideAndDontSave };
                    frame.LoadImage(File.ReadAllBytes(job.framePath));
                }
            }
            catch (Exception e) { error = e.Message; }
            Repaint();
        }
        void OnGUI()
        {
            var job = SDK.Status();
            GUILayout.BeginHorizontal(EditorStyles.toolbar);
            GUILayout.Label(job.state ?? "idle", EditorStyles.miniLabel);
            using (new EditorGUI.DisabledScope(!job.Emulating))
            {
                if (GUILayout.Button(job.state == "paused" ? "Resume" : "Pause", EditorStyles.toolbarButton)) SDK.Control(job.state == "paused" ? "resume" : "pause");
                if (GUILayout.Button("Focus emulator for input", EditorStyles.toolbarButton)) SDK.Control("focus");
                if (GUILayout.Button("Stop", EditorStyles.toolbarButton)) SDK.Stop();
            }
            GUILayout.EndHorizontal();
            EditorGUILayout.HelpBox(job.captureEnabled ? "Optional window-capture diagnostic (~2 fps). Play in Azahar's native window. This tab does not enter Unity Play Mode." : "Play in Azahar's native window. Window capture is disabled by default; enable Diagnostic window capture before starting a run if a preview is needed.", MessageType.Info);
            if (!string.IsNullOrEmpty(job.sourceId)) GUILayout.Label("Unity source " + job.sourceId.Substring(0, 12), EditorStyles.miniLabel);
            if (!string.IsNullOrEmpty(job.captureWarning)) EditorGUILayout.HelpBox(job.captureWarning, MessageType.Warning);
            if (!string.IsNullOrEmpty(job.error) || error != "") EditorGUILayout.HelpBox(job.error + error, MessageType.Error);
            var rect = GUILayoutUtility.GetRect(1, 10000, 1, 10000);
            if (frame && job.captureEnabled && job.Busy) GUI.DrawTexture(rect, frame, ScaleMode.ScaleToFit);
            else GUI.Label(rect, "Choose a profile in Tools > Scenebits > 3DS > Build Profiles, then Build And Run.");
        }
    }
}
