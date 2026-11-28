using UnityEditor;
using UnityEditor.Build.Profile;
using UnityEngine;

namespace Scenebits.Unity3DS
{
    [CreateAssetMenu(menuName = "Scenebits/3DS Build Profile", fileName = "New3DS Debug")]
    public sealed class ThreeDSSettings : ScriptableObject
    {
        [HideInInspector] public int schemaVersion = 2;
        public ScriptableObject gameSettings;
        public string hardware = "New3DS";
        public string format = "3dsx";
        public string configuration = "Debug";
        [BuildProfileSettingsProvider(typeof(ThreeDSSettings))]
        static BuildProfileSettingsProvider Provider() => new BuildProfileSettingsProvider("Scenebits 3DS SDK")
        {
            tooltip = "Build a native homebrew slice with the SDK controls. The Unity profile's host platform is separate.",
            canAddSetting = profile => true,
            hasCustomEditor = true
        };

        [MenuItem("Tools/Scenebits/3DS/Create Debug and Release Profiles")]
        public static void CreateProfiles()
        {
            if (!AssetDatabase.IsValidFolder("Assets/3DS")) AssetDatabase.CreateFolder("Assets", "3DS");
            foreach (var config in new[] { "Debug", "Release" })
            {
                var path = "Assets/3DS/New3DS " + config + ".asset";
                if (AssetDatabase.LoadAssetAtPath<ThreeDSSettings>(path)) continue;
                if (AssetDatabase.LoadMainAssetAtPath(path))
                    throw new System.InvalidOperationException("An unrelated asset already exists at " + path);
                var settings = CreateInstance<ThreeDSSettings>();
                settings.configuration = config;
                AssetDatabase.CreateAsset(settings, path);
            }
            AssetDatabase.SaveAssets();
            Selection.activeObject = AssetDatabase.LoadAssetAtPath<ThreeDSSettings>("Assets/3DS/New3DS Debug.asset");
        }
    }

    [CustomEditor(typeof(ThreeDSSettings))]
    public sealed class ThreeDSSettingsEditor : Editor
    {
        Editor gameEditor;
        void OnDisable() { if (gameEditor) DestroyImmediate(gameEditor); }
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            var settings = (ThreeDSSettings)target;
            try
            {
                var adapter = GameAdapters.Resolve(settings.gameSettings);
                EditorGUILayout.HelpBox(adapter.Description, MessageType.Info);
                Editor.CreateCachedEditor(settings.gameSettings, null, ref gameEditor);
                gameEditor.OnInspectorGUI();
            }
            catch (System.InvalidOperationException e) { EditorGUILayout.HelpBox(e.Message, MessageType.Warning); }
            SDKWindow.DrawActions((ThreeDSSettings)target);
        }
    }
}
