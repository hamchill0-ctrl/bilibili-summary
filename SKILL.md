---
name: bilibili-summary
description: 哔哩哔哩视频自动下载、转写与总结 - 输入B站链接，自动提取音频、语音转文字、AI总结
---

# Bilibili 视频总结 Skill

## 依赖检查
在执行前，先检查以下工具是否可用：
- `yt-dlp --version` — 用于下载B站视频音频
- `ffmpeg -version` — 用于音频处理
- `python -c "from faster_whisper import WhisperModel"` — 用于语音转文字

如果缺少依赖，提示用户安装。

## Slash Commands

### `/bilibili <URL> [提示词]`

下载B站视频 → 转写 → 总结的一站式命令。

**执行流程：**

1. 检查依赖是否安装（ffmpeg、yt-dlp、faster-whisper）
2. 创建缓存目录 `E:/Faster-Whisper/bili_cache/`（如果不存在）
3. 下载音频（使用 Edge 浏览器 cookies 绕过B站风控）：`python <skill_dir>/scripts/download_audio.py <URL> E:/Faster-Whisper/bili_cache/`
4. 从输出中提取 `AUDIO_PATH=xxx` 获取音频文件路径
5. 转写音频：`python <skill_dir>/scripts/transcribe_audio.py <音频路径> E:/Faster-Whisper/bili_cache/`
6. 读取 `E:/Faster-Whisper/bili_cache/transcript.txt` 获取带时间戳的全文
7. 读取 `E:/Faster-Whisper/bili_cache/transcript_plain.txt` 获取纯文本
8. 如果用户提供了提示词，按照提示词总结
9. 如果没有提供提示词，使用默认总结格式输出
10. **总结输出后，删除 `E:/Faster-Whisper/bili_cache/` 目录下的所有音频文件，释放空间**

**默认总结规则：**

首先，如果视频语言不是中文，你用中文输出总结内容，但不要翻译原文转录文本。

然后，请严格按照以下三个步骤对转录内容进行整理、重构、要点提炼以及反共识观点提取：

---

### 第一步：整理与重构

1. **阅读与理解**：仔细阅读全文，全面理解视频的主旨、脉络及议题。
2. **主题归类**：将内容按主题进行归类，形成层次分明、逻辑清晰的结构。
3. **润色与优化**：对归类后的各部分内容进行语言优化，使表述更加通顺、简洁。
4. **信息完整性**：尽量保留原文的所有关键信息、数据和细节，确保信息零损失。
5. **添加标题**：在每部分内容前添加合适的标题，以便读者快速定位。

### 第二步：要点提炼

1. **提炼核心要点**：基于整理和重构的内容，提炼 3-5 个核心要点。
2. **结构化表达**：每个要点包含一个主要论点和 2-3 个原文中的支撑论据。
3. **论据选择**：确保论据能有力佐证论点，并对关键内容进行补充说明。
4. **简明扼要**：要点的表述应言简意赅，避免冗长，突出核心信息。

### 第三步：提取反共识观点

1. **识别反共识观点**：找出视频中与主流认知不符但具洞见的观点。
2. **观点选择**：提取 1-2 个具代表性的反共识观点，激发读者思考。
3. **简要阐释**：每个观点用 200 字内进行简要阐述，点明其独到之处。
4. **联系实际**：在阐释中联系实际案例，以增强观点的说服力。
5. **客观表达**：观点的提取和阐释应保持客观中立，不夹带个人偏见。

---

**提示词自定义：**
用户可以在URL后面添加自定义提示词，覆盖默认总结规则，例如：
- `/bilibili <URL> 帮我提取所有技术要点`
- `/bilibili <URL> 用表格列出 pros and cons`
- `/bilibili <URL> 用思维导图格式总结`

## 常见问题

**Q: 下载失败怎么办？**
A: 确保 yt-dlp 是最新版本：`pip install -U yt-dlp`

**Q: 转写速度太慢？**
A: 首次运行需要下载模型。如果电脑有 NVIDIA 显卡，可以改用 CUDA 加速。

**Q: 没有 ffmpeg？**
A: 在 Windows 上用 `winget install ffmpeg` 安装，或从 ffmpeg.org 下载。
