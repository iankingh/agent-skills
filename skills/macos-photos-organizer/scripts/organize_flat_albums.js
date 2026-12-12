ObjC.import("Foundation");

function readJSON(path) {
    const str = $.NSString.stringWithContentsOfFileEncodingError(path, $.NSUTF8StringEncoding, $());
    return JSON.parse(ObjC.unwrap(str));
}

function run(argv) {
    if (!argv || argv.length === 0) {
        return JSON.stringify({ error: "Usage: osascript -l JavaScript organize_flat_albums.js <album_plan.json>" });
    }
    const plan = readJSON(argv[0]);
    const Photos = Application("Photos");
    const t0 = Date.now();

    // Map existing top-level albums by name
    const topAlbumMap = {};
    for (let a of Photos.albums()) {
        let pId = null;
        try { const p = a.parent(); if (p) pId = p.id(); } catch (e) {}
        if (!pId && !topAlbumMap[a.name()]) {
            topAlbumMap[a.name()] = a;
        }
    }

    // Bulk fetch items and dates
    const items = Photos.mediaItems();
    const dates = Photos.mediaItems.date();
    const byDate = {};
    for (let i = 0; i < dates.length; i++) {
        const d = dates[i];
        if (!d) continue;
        const ymd = `${d.getFullYear()}${String(d.getMonth() + 1).padStart(2, "0")}${String(d.getDate()).padStart(2, "0")}`;
        if (!byDate[ymd]) byDate[ymd] = [];
        byDate[ymd].push(items[i]);
    }

    const sortedDates = Object.keys(byDate).sort();
    let albumsProcessed = 0;
    let itemsVerified = 0;
    const repaired = [];
    const errors = [];

    for (let ymd of sortedDates) {
        const albumName = plan[ymd] || ymd;
        const dayItems = byDate[ymd];
        try {
            let album = topAlbumMap[albumName];
            if (!album) {
                album = Photos.make({ new: "album", named: albumName });
                topAlbumMap[albumName] = album;
            }
            const CHUNK = 100;
            for (let c = 0; c < dayItems.length; c += CHUNK) {
                Photos.add(dayItems.slice(c, c + CHUNK), { to: album });
            }
            if (album.mediaItems.length < dayItems.length) {
                const before = album.mediaItems.length;
                for (let c = 0; c < dayItems.length; c += CHUNK) {
                    Photos.add(dayItems.slice(c, c + CHUNK), { to: album });
                }
                repaired.push({ albumName, before, after: album.mediaItems.length, expected: dayItems.length });
            }
            albumsProcessed++;
            itemsVerified += album.mediaItems.length;
        } catch (e) {
            errors.push({ ymd, albumName, count: dayItems.length, error: String(e) });
        }
    }

    return JSON.stringify({
        datesMatched: sortedDates.length,
        albumsProcessed,
        itemsVerified,
        repaired,
        errors,
        elapsedMs: Date.now() - t0
    }, null, 2);
}
