using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using Scenebits.Unity3DS;
using UnityEditor;
using UnityEngine;

namespace Scenebits.ThreeDS.Sample
{
    public sealed class NativePrefabAdapter : IThreeDSGameAdapter
    {
        [Serializable] sealed class Snapshot
        {
            public int schemaVersion = 1;
            public float degreesPerSecond;
            public float[] vertices; // triangle-list XYZRGB, native Z negated
        }
        public Type SettingsType => typeof(NativePrefabSettings);
        public string Id => "com.scenebits.sample.prefab";
        public string Description => "Independent sample: readable prefab MeshFilters, opaque unlit vertex/material colors, at most 256 triangles. Textures, animation and gameplay scripts are unsupported.";
        public GameAdapterRequest CreateRequest(ScriptableObject settings)
        {
            var value = (NativePrefabSettings)settings;
            if (!value.prefab || !PrefabUtility.IsPartOfPrefabAsset(value.prefab))
                throw new InvalidOperationException("Assign a prefab asset to the sample's Prefab property.");
            if (!float.IsFinite(value.degreesPerSecond) || value.degreesPerSecond < 0 || value.degreesPerSecond > 90)
                throw new InvalidOperationException("Degrees Per Second must be between 0 and 90.");
            if (value.prefab.GetComponentsInChildren<SkinnedMeshRenderer>(true).Length != 0 ||
                value.prefab.GetComponentsInChildren<MonoBehaviour>(true).Length != 0)
                throw new InvalidOperationException("The sample supports static MeshFilters only; remove scripts/skinned renderers from its prefab.");
            var data = new List<float>();
            foreach (var filter in value.prefab.GetComponentsInChildren<MeshFilter>(true))
            {
                var mesh = filter.sharedMesh;
                var renderer = filter.GetComponent<MeshRenderer>();
                if (!filter.gameObject.activeSelf || !renderer || !renderer.enabled)
                    throw new InvalidOperationException("The sample requires enabled MeshRenderers on active prefab objects: " + filter.name);
                if (!mesh || !mesh.isReadable || mesh.subMeshCount != 1 || mesh.GetTopology(0) != MeshTopology.Triangles)
                    throw new InvalidOperationException("Assign a readable single-submesh triangle mesh: " + filter.name);
                var material = renderer.sharedMaterial;
                if (!material || material.mainTexture || (material.HasProperty("_Color") && material.color.a < 1))
                    throw new InvalidOperationException("Assign an opaque material without a texture: " + filter.name);
                var tint = material.HasProperty("_Color") ? material.color : Color.white;
                var vertices = mesh.vertices;
                var colors = mesh.colors;
                foreach (var index in mesh.triangles)
                {
                    var point = filter.transform.localToWorldMatrix.MultiplyPoint3x4(vertices[index]);
                    var color = colors.Length == vertices.Length ? colors[index] * tint : tint;
                    if (!float.IsFinite(point.x) || !float.IsFinite(point.y) || !float.IsFinite(point.z) ||
                        Mathf.Max(Mathf.Abs(point.x), Mathf.Abs(point.y), Mathf.Abs(point.z)) > 2)
                        throw new InvalidOperationException("Keep sample prefab vertices within ±2 units: " + filter.name);
                    if (color.a < 1) throw new InvalidOperationException("Transparent vertex colors are unsupported: " + filter.name);
                    data.AddRange(new[] { point.x, point.y, -point.z, color.r, color.g, color.b });
                }
            }
            if (data.Count == 0 || data.Count > 256 * 18)
                throw new InvalidOperationException("Sample prefab must contain between 1 and 256 triangles.");
            var folder = Path.GetDirectoryName(AssetDatabase.GetAssetPath(MonoScript.FromScriptableObject(value))).Replace('\\', '/');
            return new GameAdapterRequest {
                entryPoint = folder + "/adapter.py",
                configurationJson = JsonUtility.ToJson(new Snapshot { degreesPerSecond = value.degreesPerSecond, vertices = data.ToArray() })
            };
        }
    }

    public static class NativePrefabSetup
    {
        const string Folder = "Assets/3DS Sample";
        [MenuItem("Tools/Scenebits/3DS/Sample/Create Prefab and Profile")]
        public static void Create()
        {
            if (!AssetDatabase.IsValidFolder(Folder)) AssetDatabase.CreateFolder("Assets", "3DS Sample");
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(Folder + "/Sample.prefab");
            if (!prefab)
            {
                if (AssetDatabase.LoadMainAssetAtPath(Folder + "/Sample.prefab")) throw new InvalidOperationException("Sample.prefab is occupied.");
                var cube = GameObject.CreatePrimitive(PrimitiveType.Cube);
                cube.hideFlags = HideFlags.DontSave;
                try
                {
                    cube.name = "Native Sample";
                    UnityEngine.Object.DestroyImmediate(cube.GetComponent<Collider>());
                    cube.transform.rotation = Quaternion.Euler(20, 30, 0);
                    var material = AssetDatabase.LoadAssetAtPath<Material>(Folder + "/Sample Color.mat");
                    if (!material)
                    {
                        if (AssetDatabase.LoadMainAssetAtPath(Folder + "/Sample Color.mat")) throw new InvalidOperationException("Sample Color.mat is occupied.");
                        var shader = Shader.Find("Unlit/Color");
                        if (!shader) throw new InvalidOperationException("The sample needs the built-in Unlit/Color shader.");
                        material = new Material(shader) { color = new Color(1, .45f, .12f) };
                        AssetDatabase.CreateAsset(material, Folder + "/Sample Color.mat");
                    }
                    cube.GetComponent<MeshRenderer>().sharedMaterial = material;
                    cube.hideFlags = HideFlags.None; // DontSave objects cannot be serialized as prefabs.
                    prefab = PrefabUtility.SaveAsPrefabAsset(cube, Folder + "/Sample.prefab");
                    if (!prefab) throw new InvalidOperationException("Could not create the sample prefab asset.");
                }
                finally { UnityEngine.Object.DestroyImmediate(cube); }
            }
            var settings = AssetDatabase.LoadAssetAtPath<NativePrefabSettings>(Folder + "/Prefab Settings.asset");
            if (!settings)
            {
                if (AssetDatabase.LoadMainAssetAtPath(Folder + "/Prefab Settings.asset")) throw new InvalidOperationException("Prefab Settings.asset is occupied.");
                settings = ScriptableObject.CreateInstance<NativePrefabSettings>();
                settings.prefab = prefab;
                AssetDatabase.CreateAsset(settings, Folder + "/Prefab Settings.asset");
            }
            var profile = AssetDatabase.LoadAssetAtPath<ThreeDSSettings>(Folder + "/New3DS Debug.asset");
            if (!profile)
            {
                if (AssetDatabase.LoadMainAssetAtPath(Folder + "/New3DS Debug.asset")) throw new InvalidOperationException("New3DS Debug.asset is occupied.");
                profile = ScriptableObject.CreateInstance<ThreeDSSettings>();
                profile.gameSettings = settings;
                AssetDatabase.CreateAsset(profile, Folder + "/New3DS Debug.asset");
            }
            // Existing tuned settings and profile connections are never reset.
            AssetDatabase.SaveAssets();
            Selection.activeObject = profile;
        }
    }
}
