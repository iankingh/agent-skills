"""Persist the full restore map before the first move."""

import json
import os
import shutil


def move_with_manifest(path, records):
    # Exclusive creation protects previous runs, even when this plan is empty.
    # On interruption the restorer skips destinations that never appeared.
    with open(path, "x", encoding="utf-8") as output:
        json.dump(records, output, ensure_ascii=False, indent=2)
        output.flush()
        os.fsync(output.fileno())
    for record in records:
        dst = record["dst"]
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if os.path.lexists(dst):
            raise FileExistsError(dst)
        shutil.move(record["src"], dst)
