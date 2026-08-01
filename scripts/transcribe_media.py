#!/usr/bin/env python3
import argparse
import json
from pathlib import Path

from faster_whisper import WhisperModel


def stamp(seconds: float) -> str:
    total = int(round(seconds))
    return f"{total // 60:02d}:{total % 60:02d}"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("input")
    parser.add_argument("output")
    parser.add_argument("--model", default="small")
    parser.add_argument("--language", default="zh")
    parser.add_argument("--post-id", default="")
    args = parser.parse_args()

    print(f"loading_model={args.model}", flush=True)
    model = WhisperModel(args.model, device="cpu", compute_type="int8")
    segments, info = model.transcribe(
        args.input,
        language=args.language,
        beam_size=5,
        vad_filter=True,
        condition_on_previous_text=True,
        initial_prompt="房产运营、房产中介、置业顾问、短视频、直播、流量、获客、成交、房产IP。",
    )
    materialized = []
    for segment in segments:
        text = segment.text.strip()
        if text:
            materialized.append({"start": segment.start, "end": segment.end, "text": text})
            print(f"[{stamp(segment.start)}] {text}", flush=True)

    raw = "\n".join(f"[{stamp(s['start'])}] {s['text']}" for s in materialized)
    cleaned = "".join(s["text"] for s in materialized)
    post_id = args.post_id or Path(args.input).stem
    source = f"https://www.douyin.com/video/{post_id}" if post_id else ""
    markdown = (
        f"# 视频逐字转写：{post_id}\n\n"
        f"- 来源：{source}\n"
        f"- 识别模型：faster-whisper/{args.model}\n"
        f"- 识别语言：{info.language}\n"
        f"- 音频时长：{info.duration:.2f} 秒\n"
        f"- 说明：机器逐字转写，保留时间戳；可能存在同音字和专有名词误识别。\n\n"
        f"## 原始时间轴转写\n\n{raw}\n\n"
        f"## 连续文本\n\n{cleaned}\n\n"
        f"## OCR 文字\n\n未提取。\n"
    )
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(markdown, encoding="utf-8")
    output.with_suffix(".json").write_text(
        json.dumps({"post_id": post_id, "source": source, "segments": materialized}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"segments={len(materialized)} output={output}", flush=True)


if __name__ == "__main__":
    main()
