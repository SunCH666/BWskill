#!/usr/bin/env python3
import csv
import sys
from pathlib import Path

FIELDS = [
    "post_id", "canonical_url", "published_at", "title", "caption_raw",
    "content_type", "duration_seconds", "hashtags", "mentions", "likes",
    "comments", "shares", "favorites", "collected_at", "source_method",
    "local_media_path", "transcript_path", "status", "notes",
]

def clean(value):
    return " ".join((value or "").replace("\ufeff", "").split())

def main(src, dst):
    with Path(src).open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    seen, normalized = set(), []
    extra = [key for row in rows for key in row if key and key not in FIELDS]
    columns = FIELDS + list(dict.fromkeys(extra))
    for row in rows:
        item = {key: clean(row.get(key, "")) for key in columns}
        key = item["post_id"] or item["canonical_url"]
        if key and key in seen:
            continue
        if key:
            seen.add(key)
        normalized.append(item)
    with Path(dst).open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(normalized)
    print(f"normalized={len(normalized)} duplicates_removed={len(rows)-len(normalized)}")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: normalize_manifest.py INPUT.csv OUTPUT.csv")
    main(sys.argv[1], sys.argv[2])

