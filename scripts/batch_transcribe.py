#!/usr/bin/env python3
import argparse
import json
import wave
from pathlib import Path

import av
from pywhispercpp.model import Model


def stamp(units: int) -> str:
    seconds = units / 100.0
    total = int(seconds)
    return f"{total // 60:02d}:{total % 60:02d}"


def extract_audio(source: Path, target: Path) -> None:
    container = av.open(str(source))
    stream = next((s for s in container.streams if s.type == "audio"), None)
    if stream is None:
        raise RuntimeError("video has no audio stream")
    resampler = av.AudioResampler(format="s16", layout="mono", rate=16000)
    with wave.open(str(target), "wb") as output:
        output.setnchannels(1)
        output.setsampwidth(2)
        output.setframerate(16000)
        for frame in container.decode(stream):
            for converted in resampler.resample(frame):
                output.writeframes(converted.to_ndarray().tobytes())
        for converted in resampler.resample(None):
            output.writeframes(converted.to_ndarray().tobytes())


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("media_dir")
    parser.add_argument("output_dir")
    parser.add_argument("--model", default="small")
    parser.add_argument("--only", nargs="*")
    parser.add_argument("--keep-wav", action="store_true")
    parser.add_argument("--shard-index", type=int, default=0)
    parser.add_argument("--shard-count", type=int, default=1)
    parser.add_argument("--threads", type=int, default=4)
    args = parser.parse_args()
    media_dir = Path(args.media_dir)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    files = sorted(media_dir.glob("*.mp4"), key=lambda path: path.stat().st_size)
    if args.only:
        wanted = set(args.only)
        files = [path for path in files if path.stem in wanted]
    files = [path for index, path in enumerate(files) if index % args.shard_count == args.shard_index]

    print(f"loading_model={args.model}", flush=True)
    model = Model(args.model, redirect_whispercpp_logs_to=False, n_threads=args.threads)
    prompt = "房产运营 房产中介 置业顾问 房产自媒体 短视频 直播 流量 获客 成交 房产IP 粉丝 账号 选题"
    for index, source in enumerate(files, 1):
        post_id = source.stem
        target = output_dir / f"{post_id}.md"
        wav = media_dir / f"{post_id}.wav"
        if target.exists():
            print(f"[{index}/{len(files)}] skipped {post_id}", flush=True)
            continue
        try:
            if not wav.exists():
                extract_audio(source, wav)
            print(f"[{index}/{len(files)}] transcribing {post_id}", flush=True)
            segments = model.transcribe(str(wav), language="zh", initial_prompt=prompt, print_progress=True)
            raw = "\n".join(f"[{stamp(seg.t0)}–{stamp(seg.t1)}] {seg.text.strip()}" for seg in segments if seg.text.strip())
            continuous = "".join(seg.text.strip() for seg in segments if seg.text.strip())
            markdown = (
                f"# 视频逐字转写：{post_id}\n\n"
                f"- 来源：https://www.douyin.com/video/{post_id}\n"
                f"- 原始媒体：抖音官方分享页原视频音轨\n"
                f"- 识别模型：whisper.cpp/{args.model}\n"
                f"- 说明：机器逐字转写，内容来自原视频音频，不使用平台摘要；可能存在同音字和专有名词误识别。\n\n"
                f"## 原始时间轴转写\n\n{raw}\n\n"
                f"## 连续文本\n\n{continuous}\n\n"
                f"## 校订文本\n\n待校订。\n\n"
                f"## OCR 文字\n\n未提取。\n"
            )
            target.write_text(markdown, encoding="utf-8")
            target.with_suffix(".json").write_text(
                json.dumps([{"start": seg.t0, "end": seg.t1, "text": seg.text.strip()} for seg in segments], ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            if not args.keep_wav:
                wav.unlink(missing_ok=True)
            print(f"[{index}/{len(files)}] completed {post_id} segments={len(segments)}", flush=True)
        except Exception as exc:
            print(f"[{index}/{len(files)}] failed {post_id}: {exc}", flush=True)


if __name__ == "__main__":
    main()
