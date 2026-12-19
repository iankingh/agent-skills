ObjC.import("Foundation");

function run(argv) {
    if (!argv || argv.length < 4) {
        return JSON.stringify({ error: "Usage: osascript -l JavaScript export_month_unreviewed.js <year> <month(1-12)> <out_dir> <meta_json>" });
    }
    const yr = parseInt(argv[0], 10);
    const mo = parseInt(argv[1], 10);
    const outDir = argv[2];
    const metaPath = argv[3];

    const Photos = Application("Photos");
    const fm = $.NSFileManager.defaultManager;
    fm.createDirectoryAtPathWithIntermediateDirectoriesAttributesError(outDir, true, $(), $());

    const startTs = new Date(yr, mo - 1, 1, 0, 0, 0).getTime();
    const endTs = new Date(yr, mo, 1, 0, 0, 0).getTime();

    const items = Photos.mediaItems();
    const ids = Photos.mediaItems.id();
    const dates = Photos.mediaItems.date();
    const fnames = Photos.mediaItems.filename();
    const kwsList = Photos.mediaItems.keywords();

    // Tier 1-4 tags plus the V2 tag; photos already tagged were reviewed and kept by the user.
    const reviewedTags = new Set(["疑似模糊", "微糊", "輕微失焦", "輕微偏軟", "進階模糊"]);
    const picks = [];
    const meta = [];

    for (let i = 0; i < dates.length; i++) {
        const d = dates[i];
        if (!d) continue;
        const t = d.getTime();
        if (t < startTs || t >= endTs) continue;
        const fn = fnames[i] || "";
        const low = fn.toLowerCase();
        if (!(low.endsWith(".jpg") || low.endsWith(".jpeg") || low.endsWith(".heic"))) continue;

        const kws = kwsList[i];
        if (Array.isArray(kws) && kws.some(k => reviewedTags.has(k))) continue;

        picks.push(items[i]);
        meta.push({ id: ids[i], filename: fn, ts: Math.floor(t / 1000) });
    }

    const CHUNK = 100;
    let exported = 0;
    for (let c = 0; c < picks.length; c += CHUNK) {
        try {
            Photos.export(picks.slice(c, c + CHUNK), { to: Path(outDir), usingOriginals: true });
            exported += Math.min(CHUNK, picks.length - c);
        } catch (e) {}
    }

    const str = $.NSString.alloc.initWithUTF8String(JSON.stringify(meta));
    str.writeToFileAtomicallyEncodingError(metaPath, true, $.NSUTF8StringEncoding, $());

    return JSON.stringify({ year: yr, month: mo, matched: picks.length, exported });
}
