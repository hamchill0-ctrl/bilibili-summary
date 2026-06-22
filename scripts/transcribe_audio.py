"""
Bilibili 视频音频转写脚本
使用 faster-whisper 将音频转为文字

用法:
    python transcribe_audio.py <音频文件> [输出目录]

模型路径: E:/Faster-Whisper/models
"""

import sys
import os
from tqdm import tqdm


def format_timestamp(seconds: float) -> str:
    """将秒数转换为 SRT 时间戳格式 (HH:MM:SS,mmm)"""
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    ms = int((seconds - int(seconds)) * 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def transcribe_audio(audio_path: str, output_dir: str):
    """使用 faster-whisper 转写音频"""
    MODEL_PATH = "E:/Faster-Whisper/models"

    print(f"正在加载 Whisper 模型 (base)...")
    print(f"模型路径: {MODEL_PATH}")

    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print("错误: 请先安装 faster-whisper: pip install faster-whisper")
        sys.exit(1)

    model = WhisperModel(
        "base",
        download_root=MODEL_PATH,
        device="cpu",
        compute_type="int8",
    )

    print(f"正在转写: {audio_path}")
    print(f"首次运行会下载模型 (~1GB)，请耐心等待...")

    segments, info = model.transcribe(audio_path, beam_size=5, language="zh")

    # 先收集所有 segments（faster-whisper 是惰性迭代）
    segments_list = list(segments)
    total_segments = len(segments_list)

    print(f"\n检测到语言: {info.language} (概率: {info.language_probability:.2%})")
    print(f"转写中: 共约 {total_segments} 段")

    # 写带时间戳的 transcript.txt
    transcript_path = os.path.join(output_dir, "transcript.txt")
    plain_path = os.path.join(output_dir, "transcript_plain.txt")

    full_text = []
    srt_lines = []
    segment_count = 0

    with open(transcript_path, "w", encoding="utf-8") as ft:
        for segment in tqdm(segments_list, desc="转写进度", unit="段", ncols=60):
            segment_count += 1
            start_ts = format_timestamp(segment.start)
            end_ts = format_timestamp(segment.end)
            text = segment.text.strip()

            # SRT 格式
            ft.write(f"{segment_count}\n")
            ft.write(f"{start_ts} --> {end_ts}\n")
            ft.write(f"{text}\n\n")

            srt_lines.append(f"[{start_ts[:-4]}] {text}")
            full_text.append(text)

    print(f"\n转写完成！共 {segment_count} 段")

    # 写纯文本
    with open(plain_path, "w", encoding="utf-8") as fp:
        fp.write("\n".join(full_text))

    # 写带时间戳的简洁版
    summary_path = os.path.join(output_dir, "transcript_summary.txt")
    with open(summary_path, "w", encoding="utf-8") as fs:
        fs.write("\n".join(srt_lines))

    total_chars = sum(len(t) for t in full_text)
    print(f"总字数: {total_chars}")
    print(f"\n输出文件:")
    print(f"  - {transcript_path} (SRT格式)")
    print(f"  - {plain_path} (纯文本)")
    print(f"  - {summary_path} (时间戳简洁版)")

    return transcript_path


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("--help", "-h"):
        print("用法: python transcribe_audio.py <音频文件> [输出目录]")
        print("")
        print("示例:")
        print("  python transcribe_audio.py audio.mp3")
        print("  python transcribe_audio.py audio.mp3 E:/my_output")
        sys.exit(0)

    audio_path = sys.argv[1]
    if not os.path.exists(audio_path):
        print(f"错误: 音频文件不存在: {audio_path}")
        sys.exit(1)

    output_dir = sys.argv[2] if len(sys.argv) > 2 else "."
    os.makedirs(output_dir, exist_ok=True)

    transcript_path = transcribe_audio(audio_path, output_dir)
    print(f"\nTRANSCRIPT_PATH={transcript_path}")


if __name__ == "__main__":
    main()
