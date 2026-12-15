using System.Security.Cryptography;
using Port.Host;
using Port.Prepare;

internal static class AppleUpgradeChecks
{
    public static async Task RunAsync(string platform, string inputs, string previousAssets, string root)
    {
        if (Path.Exists(root)) throw new IOException("Check output must be new.");
        var assets = Path.Combine(root, "assets");
        var current = Path.Combine(assets, "current");
        var saves = Path.Combine(root, "saves");
        var source = Path.GetFullPath(previousAssets);
        foreach (var file in Directory.EnumerateFiles(source, "*", SearchOption.AllDirectories))
        {
            var target = Path.Combine(current, Path.GetRelativePath(source, file));
            Directory.CreateDirectory(Path.GetDirectoryName(target)!);
            File.Copy(file, target);
        }
        Directory.CreateDirectory(saves);
        var sentinel = Path.Combine(saves, "progress.dat");
        File.WriteAllText(sentinel, "saved-run");
        var patchDll = Path.Combine(current, "game", "ZombiesWP7.dll");
        var oldDllHash = Hash(patchDll);
        var snapshot = Snapshot(current);
        var manifest = Path.Combine(current, "asset-manifest.json");
        var oldManifestHash = Hash(manifest);

        GamePreparationResult UnexpectedImport(string xap, string work, Action<string>? progress, CancellationToken token) =>
            throw new InvalidOperationException("An upgrade requested the original XAP.");
        var failed = new PersistentAssetStore(assets, saves, UnexpectedImport, refreshGame: (_, work, _) =>
        {
            Directory.CreateDirectory(work);
            throw new IOException("Injected refresh failure.");
        });
        try
        {
            failed.OpenForLaunch();
            throw new InvalidOperationException("The legacy game skipped the refresh.");
        }
        catch (IOException error) when (error.Message == "Injected refresh failure.") { }
        if (failed.TryOpen() is null || oldDllHash != Hash(patchDll) || oldManifestHash != Hash(manifest) ||
            Directory.EnumerateDirectories(assets, ".work-*").Any())
            throw new InvalidDataException("An interrupted refresh changed the previous install.");

        var program = Path.GetFullPath(inputs);
        var refreshes = 0;
        var store = new PersistentAssetStore(assets, saves, UnexpectedImport, refreshGame: (original, work, token) =>
        {
            refreshes++;
            return platform switch
            {
                "ios" => IosGamePreparation.RefreshGameAssembly(original, work, program, token),
                "mac" => GamePreparationPipeline.RefreshGameAssembly(original, work,
                    StandaloneImportChecks.GetTools(program), token),
                _ => throw new ArgumentException("Expected mac or ios.", nameof(platform))
            };
        });
        if (platform == "mac")
        {
            var launched = false;
            var picker = new FakePicker();
            var view = new FakeView();
            await AssetSessionCoordinator.RunAsync(store, picker, view, (active, _) =>
            {
                launched = active.DllPath == patchDll && Hash(active.DllPath) != oldDllHash;
                return Task.FromResult(false);
            });
            if (!launched || picker.Calls != 0 || view.Choices != 0)
                throw new InvalidOperationException("macOS launch did not use the updated game directly.");
        }
        else if (store.OpenForLaunch()?.DllPath != patchDll || Hash(patchDll) == oldDllHash)
            throw new InvalidOperationException("iOS launch did not use the updated game directly.");

        if (store.OpenForLaunch()?.DllPath != patchDll || refreshes != 1 ||
            !Snapshot(current).SequenceEqual(snapshot) || File.ReadAllText(sentinel) != "saved-run")
            throw new InvalidOperationException("Refresh was repeated or changed imported assets or saves.");
        Console.WriteLine($"APPLE_UPGRADE_OK {platform} {patchDll}");
    }

    private static string Hash(string path)
    {
        using var file = File.OpenRead(path);
        return Convert.ToHexString(SHA256.HashData(file));
    }

    private static IEnumerable<(string Path, string Hash)> Snapshot(string root) =>
        new[] { "phone-original", "content", "optional-art" }
            .Where(folder => Directory.Exists(Path.Combine(root, folder)))
            .SelectMany(folder => Directory.EnumerateFiles(Path.Combine(root, folder), "*", SearchOption.AllDirectories))
            .Order(StringComparer.Ordinal)
            .Select(file => (Path.GetRelativePath(root, file), Hash(file))).ToArray();
}
