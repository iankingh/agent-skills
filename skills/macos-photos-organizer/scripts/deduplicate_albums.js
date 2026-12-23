function run(argv) {
    const apply = argv && argv.includes("--apply");
    const Photos = Application("Photos");
    const byDate = {};

    for (let a of Photos.albums()) {
        let pId = null;
        try { const p = a.parent(); if (p) pId = p.id(); } catch (e) {}
        if (pId) continue; // Only top-level albums!

        const name = a.name();
        const m = name.match(/^(\d{8})/);
        if (!m) continue;
        const ymd = m[1];
        if (!byDate[ymd]) byDate[ymd] = [];
        byDate[ymd].push({ ref: a, name, count: a.mediaItems.length });
    }

    const actions = [];
    const errors = [];

    for (let ymd of Object.keys(byDate).sort()) {
        const list = byDate[ymd];
        if (list.length > 1) {
            list.sort((a, b) => {
                const aNamed = a.name.includes("-") ? 1 : 0;
                const bNamed = b.name.includes("-") ? 1 : 0;
                if (aNamed !== bNamed) return bNamed - aNamed;
                if (a.count !== b.count) return b.count - a.count;
                return b.name.length - a.name.length;
            });
            const keep = list[0];
            for (let j = 1; j < list.length; j++) {
                const dup = list[j];
                if (apply) {
                    try {
                        if (dup.count > 0) {
                            const items = dup.ref.mediaItems();
                            const CHUNK = 100;
                            for (let c = 0; c < items.length; c += CHUNK) {
                                Photos.add(items.slice(c, c + CHUNK), { to: keep.ref });
                            }
                        }
                        Photos.delete(dup.ref);
                        actions.push({ type: "merged_and_deleted", ymd, removed: dup.name, kept: keep.name });
                    } catch (e) {
                        errors.push({ ymd, name: dup.name, error: String(e) });
                    }
                } else {
                    actions.push({ type: "would_delete_dup", ymd, remove: dup.name, removeCount: dup.count, keep: keep.name, keepCount: keep.count });
                }
            }
        } else if (list.length === 1 && list[0].count === 0) {
            if (apply) {
                try {
                    Photos.delete(list[0].ref);
                    actions.push({ type: "deleted_empty", ymd, removed: list[0].name });
                } catch (e) {
                    errors.push({ ymd, name: list[0].name, error: String(e) });
                }
            } else {
                actions.push({ type: "would_delete_empty", ymd, remove: list[0].name });
            }
        }
    }

    return JSON.stringify({ mode: apply ? "apply" : "dry-run", actionCount: actions.length, actions, errors }, null, 2);
}
