using System;
using System.Linq;
using UnityEditor;
using UnityEngine;

namespace Scenebits.Unity3DS
{
    // Implement in the game's optional SDK integration assembly. Settings may live
    // in an independent Editor assembly so they remain editable without the SDK.
    public interface IThreeDSGameAdapter
    {
        Type SettingsType { get; }
        string Id { get; }
        string Description { get; }
        GameAdapterRequest CreateRequest(ScriptableObject settings);
    }

    public sealed class GameAdapterRequest
    {
        // Project-relative authored Python adapter, plus an immutable JSON snapshot.
        public string entryPoint;
        public string configurationJson;
    }

    public static class GameAdapters
    {
        public static IThreeDSGameAdapter Resolve(ScriptableObject settings)
        {
            if (!settings) throw new InvalidOperationException("Assign a project-owned game settings asset to this 3DS profile.");
            var adapters = TypeCache.GetTypesDerivedFrom<IThreeDSGameAdapter>()
                .Where(t => !t.IsAbstract && !t.IsInterface && !t.ContainsGenericParameters && t.GetConstructor(Type.EmptyTypes) != null)
                .Select(t => (IThreeDSGameAdapter)Activator.CreateInstance(t))
                .Where(a => a.SettingsType == settings.GetType()).ToArray();
            if (adapters.Length != 1)
                throw new InvalidOperationException("Expected one 3DS adapter for " + settings.GetType().FullName + "; found " + adapters.Length + ". Install the game's SDK integration assembly.");
            return adapters[0];
        }
    }
}
