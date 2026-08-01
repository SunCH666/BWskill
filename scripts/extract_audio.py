#!/usr/bin/env python3
import argparse
import wave

import av


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("input")
    parser.add_argument("output")
    args = parser.parse_args()

    container = av.open(args.input)
    stream = next((s for s in container.streams if s.type == "audio"), None)
    if stream is None:
        raise SystemExit("input has no audio stream")
    resampler = av.AudioResampler(format="s16", layout="mono", rate=16000)
    with wave.open(args.output, "wb") as output:
        output.setnchannels(1)
        output.setsampwidth(2)
        output.setframerate(16000)
        for frame in container.decode(stream):
            for converted in resampler.resample(frame):
                output.writeframes(converted.to_ndarray().tobytes())
        for converted in resampler.resample(None):
            output.writeframes(converted.to_ndarray().tobytes())
    print(args.output)


if __name__ == "__main__":
    main()
