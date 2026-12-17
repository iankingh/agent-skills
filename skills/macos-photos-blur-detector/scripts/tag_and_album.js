ObjC.import("Foundation");

function readJSON(path) {
    const str = $.NSString.stringWithContentsOfFileEncodingError(path, $.NSUTF8StringEncoding, $());
    return JSON.parse(ObjC.unwrap(str));
}

function run(argv) {
    if (!argv || argv.length < 2) {
        return JSON.stringify({ error: "Usage: osascript -l JavaScript tag_and_album.js <results_json> <keyword> [folder_name]" });
    }
    const resPath = argv[0];
    const keyword = argv[1];
    const folderName = argv.length >= 3 ? argv[2] : "待確認-模糊照片";

    const Photos = Application("Photos");
    const t0 = Date.now();
    const res = readJSON(resPath);
    const targetIds = new Set((res.hits || []).map(h => h.id));

    const items = Photos.mediaItems();
    const ids = Photos.mediaItems.id();
    const kwsList = Photos.mediaItems.keywords();

    const matchedItems = [];
    let tagged = 0;
    let alreadyHad = 0;
    const errors = [];

    for (let i = 0; i < ids.length; i++) {
        if (!targetIds.has(ids[i])) continue;
        matchedItems.push(items[i]);
        const cur = Array.isArray(kwsList[i]) ? kwsList[i].slice() : [];
        if (cur.includes(keyword)) {
            alreadyHad++;
            continue;
        }
        cur.push(keyword);
        try {
            items[i].keywords = cur;
            tagged++;
        } catch (e) {
            errors.push({ id: ids[i], error: String(e) });
        }
    }

    let folder = null;
    for (let f of Photos.folders()) {
        let pId = null;
        try { const p = f.parent(); if (p) pId = p.id(); } catch (e) {}
        if (!pId && f.name() === folderName) { folder = f; break; }
    }
    if (!folder) {
        folder = Photos.make({ new: "folder", named: folderName });
    }

    let album = null;
    try {
        const found = folder.albums.whose({ name: keyword })();
        if (found.length > 0) album = found[0];
    } catch (e) {}
    if (!album) {
        album = Photos.make({ new: "album", named: keyword, at: folder });
    }

    const CHUNK = 50;
    for (let c = 0; c < matchedItems.length; c += CHUNK) {
        try {
            Photos.add(matchedItems.slice(c, c + CHUNK), { to: album });
        } catch (e) {
            errors.push({ addOffset: c, error: String(e) });
        }
    }

    return JSON.stringify({
        requestedIds: targetIds.size,
        matchedItems: matchedItems.length,
        tagged,
        alreadyHad,
        folderName: folder.name(),
        albumName: album.name(),
        albumCount: album.mediaItems.length,
        errors: errors.slice(0, 10),
        elapsedMs: Date.now() - t0
    }, null, 2);
}
