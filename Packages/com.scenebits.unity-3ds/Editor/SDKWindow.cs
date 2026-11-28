using System;
using UnityEditor;
using UnityEngine;

namespace Scenebits.Unity3DS
{
    public sealed class SDKWindow : EditorWindow
    {
        [SerializeField] ThreeDSSettings settings;
        Editor settingsEditor;
        Vector2 scroll;
        [MenuItem("Tools/Scenebits/3DS/Build Profiles")]
        public static void Open() => GetWindow<SDKWindow>("3DS Build Profiles").Show();
        void OnEnable()
        {
            if (!settings) { settings = CreateInstance<ThreeDSSettings>(); settings.hideFlags = HideFlags.HideAndDontSave; }
        }
        void OnDisable() { if (settingsEditor) DestroyImmediate(settingsEditor); }
        void OnInspectorUpdate() => Repaint();
        public static void DrawActions(ThreeDSSettings profile)
        {
            using (new EditorGUI.DisabledScope(SDK.Status().Busy || EditorApplication.isPlayingOrWillChangePlaymode))
            {
                GUILayout.BeginHorizontal();
                if (GUILayout.Button("Validate")) Attempt(() => Debug.Log(SDK.Invoke("validate", profile)));
                if (GUILayout.Button("Build .3dsx")) Attempt(() => SDK.Start(profile, false));
                if (GUILayout.Button("Build And Run / 3DS Play")) Attempt(() => { SDK.Start(profile, true); if (HostSettings.CaptureWindow) ThreeDSGameWindow.Open(); });
                GUILayout.EndHorizontal();
            }
        }
        static void Attempt(Action action) { try { action(); } catch (Exception e) { Debug.LogError(e.Message); } }
        void OnGUI()
        {
            scroll = EditorGUILayout.BeginScrollView(scroll);
            EditorGUILayout.LabelField("3DS SDK build profiles", EditorStyles.boldLabel);
            EditorGUILayout.HelpBox("Build through the project's game adapter, then run the native binary in Azahar with separate test data. Unity's active platform and scenes stay unchanged.", MessageType.Info);
            HostSettings.Python = EditorGUILayout.TextField("Python executable", HostSettings.Python);
            using (new EditorGUI.DisabledScope(SDK.Status().Busy))
                HostSettings.CaptureWindow = EditorGUILayout.Toggle(new GUIContent("Diagnostic window capture", "Optional slow preview in the 3DS Game tab. Default testing uses Azahar's native window and needs no Screen Recording permission."), HostSettings.CaptureWindow);
            var selected = (ThreeDSSettings)EditorGUILayout.ObjectField("Profile asset (optional)", settings, typeof(ThreeDSSettings), false);
            if (selected) settings = selected;
            if (settings)
            {
                Editor.CreateCachedEditor(settings, null, ref settingsEditor);
                settingsEditor.OnInspectorGUI();
            }
            if (GUILayout.Button("Create Debug and Release assets")) ThreeDSSettings.CreateProfiles();
            if (GUILayout.Button("Open 3DS Game")) ThreeDSGameWindow.Open();
            var job = SDK.Status();
            EditorGUILayout.LabelField("Job", job.state ?? "idle");
            if (!string.IsNullOrEmpty(job.adapterId)) EditorGUILayout.LabelField("Adapter", job.adapterId);
            EditorGUILayout.HelpBox("Play in Azahar's native window: it handles both screens, controls, touch and audio. Supported content and behavior are defined by the project's adapter.", MessageType.Info);
            using (new EditorGUI.DisabledScope(!job.Emulating))
            {
                GUILayout.BeginHorizontal();
                if (GUILayout.Button("Focus Azahar")) Attempt(() => SDK.Control("focus"));
                if (GUILayout.Button(job.state == "paused" ? "Resume" : "Pause")) Attempt(() => SDK.Control(job.state == "paused" ? "resume" : "pause"));
                GUILayout.EndHorizontal();
            }
            using (new EditorGUI.DisabledScope(!job.Busy))
                if (GUILayout.Button(job.Emulating ? "Stop emulator" : "Cancel run after build")) Attempt(SDK.Stop);
            if (!string.IsNullOrEmpty(job.sourceId)) EditorGUILayout.SelectableLabel("Unity source: " + job.sourceId, GUILayout.Height(20));
            if (!string.IsNullOrEmpty(job.rom)) EditorGUILayout.SelectableLabel(job.rom, GUILayout.Height(35));
            if (!string.IsNullOrEmpty(job.error)) EditorGUILayout.HelpBox(job.error, MessageType.Error);
            var tail = HostSettings.LogTail(job);
            EditorGUILayout.SelectableLabel(tail, EditorStyles.textArea, GUILayout.MinHeight(180));
            EditorGUILayout.EndScrollView();
        }
    }
}
