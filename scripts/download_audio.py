"""
Bilibili 视频音频下载脚本
使用 yt-dlp 从 Bilibili 下载音频流并转换为 MP3

支持：
- 单个视频
- 多个视频
- B站合集(collection) / 收藏夹(list) / 系列(medialist)

用法:
    python download_audio.py <视频URL> [输出目录]
    python download_audio.py --extract-list <合集URL>

示例:
    python download_audio.py https://www.bilibili.com/video/BV1xx4y1D7xX
    python download_audio.py --extract-list https://www.bilibili.com/collection/xxxxx
"""

import sys
import os
import subprocess
import json
import re
from urllib.parse import urlparse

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


def get_video_info(url: str) -> dict | None:
    """获取单个视频信息（标题、时长等）"""
    try:
        result = subprocess.run(
            ["yt-dlp", "--cookies-from-browser", "edge",
             "--dump-json", "--no-download", url],
            capture_output=True,
            text=True,
            check=True,
        )
        if not result.stdout.strip():
            print(f"错误: 获取视频信息返回空")
            return None
        info = json.loads(result.stdout)
        return {
            "title": info.get("title", "未知标题"),
            "duration": info.get("duration", 0),
            "uploader": info.get("uploader", "未知作者"),
        }
    except json.JSONDecodeError:
        print(f"错误: 解析视频信息失败，URL可能无效: {url}")
        return None
    except subprocess.CalledProcessError as e:
        print(f"错误: 获取视频信息失败: {e.stderr}")
        return None
    except FileNotFoundError:
        print("错误: 未找到 yt-dlp，请先安装：pip install yt-dlp")
        return None


def extract_video_list(url: str) -> list[dict]:
    """
    解析 URL，返回视频列表。
    支持：单个视频、B站合集(collection)、收藏夹(list)、系列(medialist)

    返回: [{"title": "xxx", "url": "xxx", "duration": 123}, ...]
    """
    # 判断是否为合集/收藏夹链接
    parsed = urlparse(url)
    is_collection = any(k in url for k in [
        "/collection/", "/list/", "/medialist/",
        "collection", "series", "space.bilibili.com"
    ])

    if is_collection:
        print(f"检测到合集链接，正在解析视频列表...")
        try:
            result = subprocess.run(
                ["yt-dlp", "--cookies-from-browser", "edge",
                 "--flat-playlist", "--dump-json", url],
                capture_output=True, text=True, check=True,
            )
            videos = []
            for line in result.stdout.strip().split('\n'):
                if line.strip():
                    info = json.loads(line)
                    video_url = info.get("url") or ""
                    # 如果是相对路径，补全为完整URL
                    if video_url.startswith("//"):
                        video_url = "https:" + video_url
                    elif not video_url.startswith("http"):
                        # 尝试从其他字段获取完整URL
                        video_url = info.get("webpage_url", "") or url

                    videos.append({
                        "title": info.get("title", "未知标题"),
                        "url": video_url,
                        "duration": info.get("duration", 0),
                        "uploader": info.get("uploader", "未知作者"),
                    })

            if videos:
                print(f"  找到 {len(videos)} 个视频:")
                for i, v in enumerate(videos, 1):
                    dur = v['duration']
                    print(f"  [{i}] {v['title']} ({dur//60}分{dur%60}秒)")
                return videos
        except Exception as e:
            print(f"合集解析失败: {e}，尝试作为单个视频处理...")

    # 单个视频
    info = get_video_info(url)
    if info:
        return [{**info, "url": url}]
    return []


def download_audio(url: str, output_dir: str) -> str | None:
    """下载视频的音频流，返回音频文件路径。失败返回 None。"""
    os.makedirs(output_dir, exist_ok=True)
    info = get_video_info(url)
    if not info:
        return None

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
        return None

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
    return None


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("--help", "-h"):
        print("用法:")
        print("  python download_audio.py <视频URL> [输出目录]         下载单个视频")
        print("  python download_audio.py --extract-list <合集URL>     解析合集视频列表")
        print("")
        print("示例:")
        print("  python download_audio.py https://www.bilibili.com/video/BVxxx")
        print("  python download_audio.py https://www.bilibili.com/video/BVxxx E:/my_cache")
        print("  python download_audio.py --extract-list https://www.bilibili.com/collection/xxxxx")
        sys.exit(0)

    # 模式1: --extract-list 只解析视频列表
    if sys.argv[1] == "--extract-list":
        if len(sys.argv) < 3:
            print("请提供合集URL")
            sys.exit(1)
        videos = extract_video_list(sys.argv[2])
        print(f"\n共找到 {len(videos)} 个视频:")
        print(json.dumps(videos, ensure_ascii=False, indent=2))
        sys.exit(0)

    # 模式2: 下载单个视频
    url = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else "."
    audio_path = download_audio(url, output_dir)
    if audio_path:
        print(f"\nAUDIO_PATH={audio_path}")
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()
