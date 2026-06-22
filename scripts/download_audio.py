"""
Bilibili 视频音频下载脚本
使用 yt-dlp 从 Bilibili 下载音频流并转换为 MP3

用法:
    python download_audio.py <视频URL> [输出目录]

示例:
    python download_audio.py https://www.bilibili.com/video/BV1xx4y1D7xX
    python download_audio.py https://www.bilibili.com/video/BV1xx4y1D7xX ./my_cache
"""

import sys
import os
import subprocess
import json
import re

# 临时目录改到 E 盘（避免 C 盘空间不足）
os.environ.setdefault("TMPDIR", "/e/tmp")
os.environ.setdefault("TEMP", "/e/tmp")
os.environ.setdefault("TMP", "/e/tmp")

# ffmpeg 路径（winget 安装位置）
FFMPEG_DIR = "C:/Users/86184/AppData/Local/Microsoft/WinGet/Links"
os.environ.setdefault("PATH", f"{FFMPEG_DIR};{os.environ.get('PATH', '')}")


def sanitize_filename(title: str) -> str:
    """清理文件名中的非法字符"""
    return re.sub(r'[<>:"/\\|?*]', '_', title)


def get_video_info(url: str) -> dict:
    """获取视频信息（标题、时长等）"""
    try:
        result = subprocess.run(
            ["yt-dlp", "--cookies-from-browser", "edge",
             "--dump-json", "--no-download", url],
            capture_output=True,
            text=True,
            check=True,
        )
        info = json.loads(result.stdout)
        return {
            "title": info.get("title", "未知标题"),
            "duration": info.get("duration", 0),
            "uploader": info.get("uploader", "未知作者"),
        }
    except subprocess.CalledProcessError as e:
        print(f"错误: 获取视频信息失败: {e.stderr}")
        sys.exit(1)
    except FileNotFoundError:
        print("错误: 未找到 yt-dlp，请先安装：pip install yt-dlp")
        sys.exit(1)


def download_audio(url: str, output_dir: str) -> str:
    """下载视频的音频流，返回音频文件路径"""
    os.makedirs(output_dir, exist_ok=True)
    info = get_video_info(url)
    title = sanitize_filename(info["title"])
    output_template = os.path.join(output_dir, f"{title}.%(ext)s")

    print(f"正在下载: {info['title']}")
    print(f"时长: {info['duration'] // 60}分{info['duration'] % 60}秒")
    print(f"作者: {info['uploader']}")

    try:
        subprocess.run(
            [
                "yt-dlp",
                "--cookies-from-browser", "edge",
                "--ffmpeg-location", FFMPEG_DIR,
                "--user-agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Edge/125.0.0.0 Safari/537.36",
                "-x", "--audio-format", "mp3",
                "--audio-quality", "0", "-o", output_template,
                "--no-playlist", "--embed-metadata", url,
            ],
            check=True,
        )
    except subprocess.CalledProcessError as e:
        print(f"错误: 下载失败: {e}")
        sys.exit(1)

    for f in os.listdir(output_dir):
        if f.endswith(".mp3") and title in f:
            audio_path = os.path.join(output_dir, f)
            print(f"下载完成: {audio_path}")
            return audio_path

    mp3_files = [f for f in os.listdir(output_dir) if f.endswith(".mp3")]
    if mp3_files:
        latest = max([os.path.join(output_dir, f) for f in mp3_files], key=os.path.getmtime)
        print(f"下载完成: {latest}")
        return latest

    print("错误: 未找到下载的音频文件")
    sys.exit(1)


def main():
    if len(sys.argv) < 2:
        print("用法: python download_audio.py <视频URL> [输出目录]")
        sys.exit(1)
    url = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else "."
    audio_path = download_audio(url, output_dir)
    print(f"\nAUDIO_PATH={audio_path}")


if __name__ == "__main__":
    main()
