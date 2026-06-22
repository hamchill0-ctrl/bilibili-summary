# 🎬 Bilibili 视频总结 Skill(更适合中国宝宝的ai视频总结)

一键下载B站视频 → 语音转文字 → AI 总结（全程无需梯子）

## ✨ 功能

- 📥 输入 Bilibili 视频链接，自动下载音频
- 🎙️ 使用 faster-whisper 本地语音转文字（无需API密钥）
- 🤖 Claude AI 根据您的要求智能总结
- 🏠 纯本地运行，保护隐私

## 📥 安装

### 1. 安装 Python 依赖
```bash
pip install faster-whisper yt-dlp
```

### 2. 安装 ffmpeg
```bash
# Windows (winget)
winget install ffmpeg

# 或从 https://ffmpeg.org/download.html 下载
```

### 3. 下载 Whisper 模型
```bash
python -c "
from faster_whisper import WhisperModel
model = WhisperModel('base', download_root='E:/Faster-Whisper/models', device='cpu', compute_type='int8')
print('模型下载完成！')
"
```

### 4. 验证安装
```bash
yt-dlp --version
ffmpeg -version
python -c "from faster_whisper import WhisperModel; print('OK')"
```

## 🚀 使用

在 Claude Code 中输入：

```
/bilibili https://www.bilibili.com/video/BV1xx4y1D7xX
```

带自定义提示词：

```
/bilibili https://www.bilibili.com/video/BV1xx4y1D7xX 用表格总结所有技术要点
```

## ⚙️ 配置

- **模型路径**: `E:/Faster-Whisper/models`
- **模型大小**: base（~1GB，可在 transcribe_audio.py 中改为 small/medium/large-v3）
- **缓存目录**: 运行目录下的 `bili_cache/`

## ⚠️ 注意事项

1. 首次运行 faster-whisper 会自动下载模型文件到 E:/Faster-Whisper/models
2. 模型文件较大（base约1GB），请确保有足够磁盘空间
3. CPU 转写速度约为视频时长的1-3倍（1小时视频需要1-3小时）
4. 如遇 B站下载限制，可尝试更新 yt-dlp

## 🔮 未来计划

- [ ] GPU (CUDA) 加速支持
- [ ] 多视频批量处理
- [ ] 自定义输出模板
- [ ] 更多视频平台支持
