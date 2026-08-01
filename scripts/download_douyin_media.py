#!/usr/bin/env python3
import argparse
import csv
import json
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import requests


UA = "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X)"


def find_aweme(node):
    if isinstance(node, dict):
        video = node.get("video")
        if isinstance(video, dict) and isinstance(video.get("play_addr"), dict):
            urls = video["play_addr"].get("url_list") or []
            if urls:
                return node
        for value in node.values():
            found = find_aweme(value)
            if found:
                return found
    elif isinstance(node, list):
        for value in node:
            found = find_aweme(value)
            if found:
                return found
    return None


def resolve(post_id: str, session: requests.Session):
    page_url = f"https://www.iesdouyin.com/share/video/{post_id}/"
    response = session.get(page_url, timeout=30)
    response.raise_for_status()
    match = re.search(r"window\._ROUTER_DATA\s*=\s*(\{.*?\})\s*</script>", response.text, re.S)
    if not match:
        raise RuntimeError("official share page has no ROUTER_DATA")
    data = json.loads(match.group(1))
    aweme = find_aweme(data)
    if not aweme:
        raise RuntimeError("official share page has no playable video")
    return aweme["video"]["play_addr"]["url_list"][0], aweme


def download_one(post_id: str, output: Path):
    target = output / f"{post_id}.mp4"
    partial = output / f"{post_id}.mp4.part"
    if target.exists() and target.stat().st_size > 0:
        return {"post_id": post_id, "status": "downloaded", "bytes": target.stat().st_size, "duration": "", "error": ""}
    session = requests.Session()
    session.headers.update({"User-Agent": UA, "Referer": "https://www.iesdouyin.com/"})
    try:
        media_url, aweme = resolve(post_id, session)
        command = [
            "curl.exe", "-L", "--fail", "--retry", "2", "--retry-delay", "2",
            "--connect-timeout", "15", "--max-time", "300", "-C", "-",
            "-A", UA, "-e", "https://www.iesdouyin.com/", "-o", str(partial), media_url,
        ]
        completed = subprocess.run(command, capture_output=True, text=True)
        if completed.returncode != 0:
            raise RuntimeError(completed.stderr.strip()[-500:] or f"curl exit {completed.returncode}")
        partial.replace(target)
        duration = aweme.get("video", {}).get("duration") or aweme.get("duration") or ""
        return {"post_id": post_id, "status": "downloaded", "bytes": target.stat().st_size, "duration": duration, "error": ""}
    except Exception as exc:
        return {"post_id": post_id, "status": "failed", "bytes": 0, "duration": "", "error": str(exc)}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest")
    parser.add_argument("output_dir")
    parser.add_argument("--only", nargs="*")
    parser.add_argument("--workers", type=int, default=3)
    args = parser.parse_args()
    output = Path(args.output_dir)
    output.mkdir(parents=True, exist_ok=True)
    with Path(args.manifest).open(encoding="utf-8-sig", newline="") as handle:
        rows = [row for row in csv.DictReader(handle) if row["content_type"] == "video"]
    if args.only:
        wanted = set(args.only)
        rows = [row for row in rows if row["post_id"] in wanted]

    report = []
    with ThreadPoolExecutor(max_workers=max(1, min(args.workers, 4))) as pool:
        futures = {pool.submit(download_one, row["post_id"], output): row["post_id"] for row in rows}
        for index, future in enumerate(as_completed(futures), 1):
            result = future.result()
            report.append(result)
            print(f"[{index}/{len(rows)}] {result['status']} {result['post_id']} bytes={result['bytes']} {result['error']}", flush=True)

    report_path = output / "download_report.csv"
    with report_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["post_id", "status", "bytes", "duration", "error"])
        writer.writeheader()
        writer.writerows(report)
    print(f"report={report_path}", flush=True)


if __name__ == "__main__":
    main()
