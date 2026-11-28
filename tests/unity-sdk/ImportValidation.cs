using System;
using System.IO;
using System.Linq;
using System.Reflection;
using UnityEditor;
using UnityEngine;

public static class ImportValidation
{
    public static void Run()
    {
        try
        {
            var package = UnityEditor.PackageManager.PackageInfo.FindForAssembly(typeof(Scenebits.Unity3DS.SDK).Assembly);
            if (package.version != "0.6.0" || package.source != UnityEditor.PackageManager.PackageSource.LocalTarball)
                throw new Exception("Expected installed 0.6.0 local tarball: " + package.source);
            var sampleType = AppDomain.CurrentDomain.GetAssemblies().Select(a => a.GetType("UnityEditor.PackageManager.UI.Sample")).FirstOrDefault(t => t != null);
            if (sampleType == null) throw new Exception("No Package Manager Sample API loaded");
            var find = sampleType.GetMethod("FindByPackage", BindingFlags.Static | BindingFlags.Public);
            var samples = (System.Collections.IEnumerable)find.Invoke(null, new object[] { package.name, package.version });
            object sample = samples.Cast<object>().Single();
            var import = sampleType.GetMethods().Single(m => m.Name == "Import");
            var parameters = import.GetParameters();
            var arguments = parameters.Select(p => p.HasDefaultValue ? p.DefaultValue : Activator.CreateInstance(p.ParameterType)).ToArray();
            var result = import.Invoke(sample, arguments);
            File.WriteAllText("sample-import.json", JsonUtility.ToJson(new Report { source = package.source.ToString(), version = package.version, installedPath = package.resolvedPath, importResult = result.ToString() }, true));
            EditorApplication.Exit(0);
        }
        catch (Exception error) { Debug.LogException(error); EditorApplication.Exit(1); }
    }
    [Serializable] sealed class Report { public string source, version, installedPath, importResult; }
}
