using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
using Scenebits.Unity3DS;
using Scenebits.ThreeDS.Sample;

public static class PortableValidation
{
    // Optional visible handoff; no build or Play Mode starts automatically.
    public static void Show()
    {
        Selection.activeObject = AssetDatabase.LoadAssetAtPath<ThreeDSSettings>("Assets/3DS Sample/New3DS Debug.asset");
        EditorApplication.ExecuteMenuItem("Window/General/Inspector");
    }
    [Serializable] sealed class Report
    {
        public bool passed, sampleAdapterResolved, setupPreservedAssets, undoRedoPersisted, prefabEditChangedSnapshot, scenePreserved;
        public string unityVersion, installedPackage, originalTarget, finalTarget, baselineRom, baselineStatus, editedRom, editedStatus, error;
        public string beforeSnapshot, afterSnapshot;
    }
    static Report report;
    static ThreeDSSettings profile;
    static NativePrefabSettings settings;
    static int phase;
    static double deadline, emulatingAt;
    static void Save() => File.WriteAllText("portable-validation.json", JsonUtility.ToJson(report, true));
    public static void Run()
    {
        report = new Report { unityVersion = Application.unityVersion, originalTarget = EditorUserBuildSettings.activeBuildTarget.ToString() };
        try
        {
            report.installedPackage = HostSettings.PackageRoot;
            var scene = UnityEngine.SceneManagement.SceneManager.GetActiveScene();
            var scenePath = scene.path; var sceneDirty = scene.isDirty; var roots = scene.GetRootGameObjects();
            NativePrefabSetup.Create();
            report.scenePreserved = scene.path == scenePath && scene.isDirty == sceneDirty && roots.SequenceEqual(scene.GetRootGameObjects());
            if (!report.scenePreserved) throw new Exception("Sample setup changed the active scene");
            profile = AssetDatabase.LoadAssetAtPath<ThreeDSSettings>("Assets/3DS Sample/New3DS Debug.asset");
            settings = (NativePrefabSettings)profile.gameSettings;
            report.sampleAdapterResolved = GameAdapters.Resolve(settings).Id == "com.scenebits.sample.prefab";
            if (!report.sampleAdapterResolved) throw new Exception("Sample adapter was not discovered");
            var paths = new[] { "Assets/3DS Sample/Sample.prefab", "Assets/3DS Sample/Sample Color.mat", "Assets/3DS Sample/Prefab Settings.asset", "Assets/3DS Sample/New3DS Debug.asset" };
            var before = paths.Select(File.ReadAllText).ToArray();
            NativePrefabSetup.Create();
            report.setupPreservedAssets = before.SequenceEqual(paths.Select(File.ReadAllText));
            if (!report.setupPreservedAssets) throw new Exception("Setup reset existing assets");
            report.beforeSnapshot = GameAdapters.Resolve(settings).CreateRequest(settings).configurationJson;
            Debug.Log(SDK.Invoke("validate", profile));
            HostSettings.CaptureWindow = false;
            SDK.Start(profile, false);
            phase = 0; deadline = EditorApplication.timeSinceStartup + 180;
            EditorApplication.update += Tick;
            Save();
        }
        catch(Exception error) { Fail(error); }
    }
    static void Tick()
    {
        try
        {
            var job = SDK.Status();
            if (EditorApplication.timeSinceStartup > deadline) throw new Exception("SDK job timeout: " + job.state);
            if (job.state == "failed" || job.state == "cancelled") throw new Exception(job.state + ": " + job.error);
            if (phase == 0 && !job.Busy)
            {
                if (job.state != "succeeded") throw new Exception("Unexpected baseline state " + job.state);
                report.baselineRom = job.rom; report.baselineStatus = job.statusPath;
                Undo.IncrementCurrentGroup(); Undo.RecordObject(settings, "Edit sample rotation");
                settings.degreesPerSecond = 40; EditorUtility.SetDirty(settings); Undo.FlushUndoRecordObjects();
                Undo.PerformUndo(); if (settings.degreesPerSecond != 25) throw new Exception("Undo failed");
                Undo.PerformRedo(); if (settings.degreesPerSecond != 40) throw new Exception("Redo failed");
                EditorUtility.SetDirty(settings); AssetDatabase.SaveAssetIfDirty(settings);
                AssetDatabase.ImportAsset(AssetDatabase.GetAssetPath(settings), ImportAssetOptions.ForceUpdate);
                report.undoRedoPersisted = settings.degreesPerSecond == 40;
                var contents = PrefabUtility.LoadPrefabContents("Assets/3DS Sample/Sample.prefab");
                try { contents.transform.localScale = new Vector3(1.4f, .8f, 1); PrefabUtility.SaveAsPrefabAsset(contents, "Assets/3DS Sample/Sample.prefab"); }
                finally { PrefabUtility.UnloadPrefabContents(contents); }
                var material = AssetDatabase.LoadAssetAtPath<Material>("Assets/3DS Sample/Sample Color.mat");
                material.color = new Color(.15f, .85f, .4f); EditorUtility.SetDirty(material); AssetDatabase.SaveAssetIfDirty(material);
                report.afterSnapshot = GameAdapters.Resolve(settings).CreateRequest(settings).configurationJson;
                report.prefabEditChangedSnapshot = report.afterSnapshot != report.beforeSnapshot;
                if (!report.undoRedoPersisted || !report.prefabEditChangedSnapshot) throw new Exception("Edited data did not persist");
                profile.configuration = "Release"; EditorUtility.SetDirty(profile); AssetDatabase.SaveAssetIfDirty(profile);
                SDK.Start(profile, true);
                phase = 1; deadline = EditorApplication.timeSinceStartup + 180; Save();
            }
            else if (phase == 1 && job.state == "emulating")
            {
                report.editedRom = job.rom; report.editedStatus = job.statusPath;
                emulatingAt = EditorApplication.timeSinceStartup; SDK.Control("pause"); phase = 2;
            }
            else if (phase == 2 && job.state == "paused") { SDK.Control("resume"); phase = 3; }
            else if (phase == 3 && job.state == "emulating" && EditorApplication.timeSinceStartup - emulatingAt > 8) { SDK.Stop(); phase = 4; }
            else if (phase == 4 && !job.Busy)
            {
                if (job.state != "succeeded") throw new Exception("Session did not succeed");
                report.finalTarget = EditorUserBuildSettings.activeBuildTarget.ToString();
                if (report.finalTarget != report.originalTarget) throw new Exception("Host target changed");
                report.passed = true; Save(); EditorApplication.update -= Tick; EditorApplication.Exit(0);
            }
        }
        catch(Exception error) { Fail(error); }
    }
    static void Fail(Exception error)
    {
        Debug.LogException(error); report.error = error.ToString(); Save();
        EditorApplication.update -= Tick; SDK.Stop(); EditorApplication.Exit(1);
    }
}
