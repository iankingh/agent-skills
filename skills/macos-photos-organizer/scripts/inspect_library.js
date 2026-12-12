ObjC.import("Foundation");

function run(argv) {
    const outPath = (argv && argv.length > 0) ? argv[0] : "/tmp/photos_report.json";
    const Photos = Application("Photos");
    const report = {};

    // 1. Folders and their albums
    const folderMap = {};
    const folders = Photos.folders();
    report.folders = folders.map(f => {
        const fid = f.id();
        const fname = f.name();
        let albums = [];
        try {
            albums = f.albums().map(a => {
                const aid = a.id();
                folderMap[aid] = fname;
                return { id: aid, name: a.name(), count: a.mediaItems.length };
            });
        } catch (e) {}
        return { id: fid, name: fname, albums };
    });

    // 2. Top-level albums
    report.topLevelAlbums = [];
    for (let a of Photos.albums()) {
        let pId = null;
        try { const p = a.parent(); if (p) pId = p.id(); } catch (e) {}
        if (!pId) {
            report.topLevelAlbums.push({ id: a.id(), name: a.name(), count: a.mediaItems.length });
        }
    }

    // 3. Moments (locations + date distribution)
    report.moments = [];
    for (let m of Photos.moments()) {
        const mName = m.name();
        const mDates = m.mediaItems.date();
        let minD = null, maxD = null;
        const days = {};
        for (let d of mDates) {
            if (!d) continue;
            const ymd = `${d.getFullYear()}${String(d.getMonth() + 1).padStart(2, "0")}${String(d.getDate()).padStart(2, "0")}`;
            days[ymd] = (days[ymd] || 0) + 1;
            if (!minD || ymd < minD) minD = ymd;
            if (!maxD || ymd > maxD) maxD = ymd;
        }
        report.moments.push({ id: m.id(), name: mName, count: mDates.length, minDate: minD, maxDate: maxD, days });
    }

    const str = $.NSString.alloc.initWithUTF8String(JSON.stringify(report, null, 2));
    str.writeToFileAtomicallyEncodingError(outPath, true, $.NSUTF8StringEncoding, $());

    return JSON.stringify({
        outPath,
        folderCount: report.folders.length,
        topLevelAlbumCount: report.topLevelAlbums.length,
        momentCount: report.moments.length
    }, null, 2);
}
