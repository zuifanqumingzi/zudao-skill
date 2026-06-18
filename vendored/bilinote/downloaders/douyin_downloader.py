import json
import os
import re
from typing import Optional, Union

import requests

from ..enmus.note_enums import DownloadQuality
from ..models.audio_model import AudioDownloadResult
from ..utils.logger import get_logger
from ..utils.path_helper import get_data_dir
from .base import Downloader

logger = get_logger(__name__)

_MOBILE_UA = (
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) "
    "AppleWebKit/605.1.15 (KHTML, like Gecko) "
    "Version/17.0 Mobile/15E148 Safari/604.1"
)


def _extract_video_id(url: str) -> str:
    if "v.douyin.com" in url or (
        len(url.split("/")[-1].split("?")[0]) < 15 and "douyin" in url
    ):
        try:
            resp = requests.head(
                url, allow_redirects=True, timeout=10, headers={"User-Agent": _MOBILE_UA}
            )
            url = resp.url
        except Exception:
            pass
    m = re.search(r"/video/(\d+)", url)
    if m:
        return m.group(1)
    m = re.search(r"/share/video/(\d+)", url)
    if m:
        return m.group(1)
    raise ValueError(f"无法从 URL 提取视频 ID：{url}")


def _fetch_video_info(video_id: str) -> Optional[dict]:
    share_url = f"https://www.iesdouyin.com/share/video/{video_id}/"
    headers = {
        "User-Agent": _MOBILE_UA,
        "Referer": "https://www.iesdouyin.com/",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "zh-CN,zh;q=0.9",
    }
    try:
        resp = requests.get(share_url, headers=headers, timeout=20)
        logger.info(
            f"iesdouyin 分享页状态码: {resp.status_code}, 内容长度: {len(resp.content)}"
        )
        if resp.status_code != 200:
            return None

        m = re.search(
            r"window\._ROUTER_DATA\s*=\s*(\{.*?\})\s*</script>", resp.text, re.DOTALL
        )
        if not m:
            start = resp.text.find("window._ROUTER_DATA = ")
            if start == -1:
                logger.warning("未找到 _ROUTER_DATA")
                return None
            js_start = start + len("window._ROUTER_DATA = ")
            end = resp.text.find("</script>", js_start)
            js_content = resp.text[js_start:end].strip()
        else:
            js_content = m.group(1)

        data = json.loads(js_content)
        loader = data.get("loaderData", {})
        page_data = loader.get("video_(id)/page", {})
        video_info_res = page_data.get("videoInfoRes", {})
        items = video_info_res.get("item_list", [])
        if not items:
            logger.warning("item_list 为空")
            return None
        return items[0]
    except Exception as e:
        logger.warning(f"iesdouyin 分享页提取失败: {e}")
    return None


def _get_play_url(item: dict) -> Optional[str]:
    video = item.get("video", {})

    for br in video.get("bit_rate") or []:
        pa = br.get("play_addr", {})
        urls = pa.get("url_list", [])
        if urls and isinstance(urls[0], str) and urls[0].startswith("http"):
            return urls[0]

    pa = video.get("play_addr", {})
    urls = pa.get("url_list", [])
    if urls and isinstance(urls[0], str) and urls[0].startswith("http"):
        return urls[0]

    return None


def _download_file(url: str, output_path: str) -> None:
    headers = {"User-Agent": _MOBILE_UA, "Referer": "https://www.iesdouyin.com/"}
    with requests.get(
        url, headers=headers, stream=True, timeout=60, allow_redirects=True
    ) as r:
        r.raise_for_status()
        with open(output_path, "wb") as f:
            for chunk in r.iter_content(chunk_size=65536):
                f.write(chunk)


class DouyinDownloader(Downloader):
    def __init__(self, cookie=None):
        super().__init__()

    def download(
        self,
        video_url: str,
        output_dir: Union[str, None] = None,
        quality: DownloadQuality = "fast",
        need_video: Optional[bool] = False,
        skip_download: bool = False,
    ) -> AudioDownloadResult:
        if output_dir is None:
            output_dir = get_data_dir()
        os.makedirs(output_dir, exist_ok=True)

        video_id = _extract_video_id(video_url)
        logger.info(f"抖音视频 ID: {video_id}")

        item = _fetch_video_info(video_id)
        if not item:
            raise RuntimeError(
                "无法获取抖音视频信息。可能原因：\n"
                "1. 视频已删除或需要登录才能查看\n"
                "2. 抖音服务临时不可用，稍后再试\n"
                "3. 视频链接格式不正确"
            )

        play_url = _get_play_url(item)
        if not play_url:
            raise RuntimeError("获取到视频信息但无法提取播放地址，视频可能受版权保护")

        title = item.get("desc") or video_id

        cover_url = None
        try:
            video = item.get("video", {})
            cover = video.get("cover", {})
            cover_urls = cover.get("url_list", [])
            cover_url = cover_urls[0] if cover_urls else None
        except Exception:
            pass

        duration = 0
        try:
            duration = item.get("video", {}).get("duration", 0) // 1000
        except Exception:
            pass

        ext = "mp4"
        audio_path = os.path.join(output_dir, f"{video_id}.{ext}")
        if not skip_download:
            logger.info(f"开始下载抖音视频: {play_url[:80]}…")
            _download_file(play_url, audio_path)
            logger.info(f"下载完成: {audio_path}")

        return AudioDownloadResult(
            file_path=audio_path,
            title=title,
            duration=duration,
            cover_url=cover_url,
            platform="douyin",
            video_id=video_id,
            raw_info=item,
            video_path=None,
        )

    def download_video(
        self, video_url: str, output_dir: Union[str, None] = None
    ) -> str:
        result = self.download(video_url, output_dir=output_dir, need_video=True)
        return result.file_path
