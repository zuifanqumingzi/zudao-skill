# Vendored: BiliNote 抖音下载器子集

本目录是 BiliNote 项目最小依赖闭包的本地拷贝，用于在本工程独立运行抖音视频下载，不依赖外部 BiliNote 部署。

## 来源

- 原项目：[JefferyHcool/BiliNote](https://github.com/JefferyHcool/BiliNote)
- vendored commit：`8fa3101f0f06ea06e7555ad41bc0da454740053e`
- 拷贝日期：2026-06-16

## 范围

只复制了"抖音视频下载"路径上必需的文件，并把绝对 import (`from app.xxx`) 改为相对 import 以适配新位置。

| 模块 | 用途 |
|---|---|
| `downloaders/douyin_downloader.py` | 抖音下载主入口 `DouyinDownloader.download()` |
| `downloaders/base.py` | 抽象基类（已简化，移除原项目里 TranscriptResult 引用） |
| `enmus/note_enums.py` | DownloadQuality 枚举 |
| `models/audio_model.py` | AudioDownloadResult dataclass |
| `utils/path_helper.py` | 数据目录解析（已简化，移除 PyInstaller frozen 检测和 model dir） |
| `utils/logger.py` | 日志器（已简化，日志目录改为 `vendored/bilinote/logs/`） |

**未复制**：
- `transcriber/`：本工程在 `scripts/transcribe.py` 直接调 `faster_whisper.WhisperModel`，需要传 `initial_prompt` 注入足疗术语表，而原 WhisperTranscriber 类没暴露该参数
- 其他平台下载器（bilibili、youtube、kuaishou 等）

## 许可

遵守原 BiliNote 项目的开源许可。
