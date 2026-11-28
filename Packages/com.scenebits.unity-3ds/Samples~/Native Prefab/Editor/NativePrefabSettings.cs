using UnityEngine;

namespace Scenebits.ThreeDS.Sample
{
    [CreateAssetMenu(menuName = "Scenebits/3DS Sample/Prefab Settings")]
    public sealed class NativePrefabSettings : ScriptableObject
    {
        [Tooltip("Authored prefab containing readable triangle meshes. Basic unlit vertex/material color only.")]
        public GameObject prefab;
        [Range(0, 90)] public float degreesPerSecond = 25;
    }
}
