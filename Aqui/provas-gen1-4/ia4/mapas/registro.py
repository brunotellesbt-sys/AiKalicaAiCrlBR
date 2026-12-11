"""Write one observation per line so map and route changes are easy to review."""

import json


def write_records(path, edition, rom_sha256, key, records):
    header = json.dumps({"edition": edition, "rom_sha256": rom_sha256})[:-1]
    entries = ",\n".join("  " + json.dumps(row, ensure_ascii=False) for row in records)
    path.write_text(header + ",\n " + json.dumps(key) + ": [\n" + entries + "\n ]\n}\n")
