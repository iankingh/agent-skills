ObjC.import("Foundation");

function run(argv) {
    if (!argv || argv.length < 2) {
        return JSON.stringify({ error: "Usage: osascript -l JavaScript export_samples.js <out_dir> <albumName1> [albumName2 ...]" });
    }
    const baseDir = argv[0];
    const targets = argv.slice(1);
    const Photos = Application("Photos");
    const fm = $.NSFileManager.defaultManager;
    fm.createDirectoryAtPathWithIntermediateDirectoriesAttributesError(baseDir, true, $(), $());

    const topAlbums = {};
    for (let a of Photos.albums()) {
        let pId = null;
        try { const p = a.parent(); if (p) pId = p.id(); } catch (e) {}
        if (!pId && !topAlbums[a.name()]) topAlbums[a.name()] = a;
    }

    const exported = [];
    const errors = [];
    for (let name of targets) {
        const a = topAlbums[name];
        if (!a) { errors.push({ name, error: "album not found" }); continue; }
        const items = a.mediaItems();
        if (items.length === 0) continue;

        const fnames = a.mediaItems.filename();
        const photoIdx = [];
        for (let i = 0; i < fnames.length; i++) {
            const fn = (fnames[i] || "").toLowerCase();
            if (fn.endsWith(".jpg") || fn.endsWith(".jpeg") || fn.endsWith(".heic") || fn.endsWith(".png")) {
                photoIdx.push(i);
            }
        }
        const pool = photoIdx.length > 0 ? photoIdx : [0, Math.floor(items.length / 2)];
        const picks = [];
        const seen = new Set();
        for (let frac of [0.04, 0.50, 0.92]) {
            const idx = pool[Math.min(pool.length - 1, Math.floor(pool.length * frac))];
            if (!seen.has(idx)) { seen.add(idx); picks.push(items[idx]); }
        }

        const subDir = `${baseDir}/${name.slice(0, 8)}`;
        fm.createDirectoryAtPathWithIntermediateDirectoriesAttributesError(subDir, true, $(), $());
        try {
            Photos.export(picks, { to: Path(subDir), usingOriginals: true });
            exported.push({ name, count: picks.length });
        } catch (e) {
            errors.push({ name, error: String(e) });
        }
    }
    return JSON.stringify({ exportedCount: exported.length, errors }, null, 2);
}
