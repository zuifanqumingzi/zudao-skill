from abc import ABC, abstractmethod
from os import getenv
from typing import Optional, Union

from ..enmus.note_enums import DownloadQuality
from ..models.audio_model import AudioDownloadResult

QUALITY_MAP = {
    "fast": "32",
    "medium": "64",
    "slow": "128",
}


class Downloader(ABC):
    def __init__(self):
        self.quality = QUALITY_MAP.get("fast")
        self.cache_data = getenv("DATA_DIR")

    @abstractmethod
    def download(
        self,
        video_url: str,
        output_dir: str = None,
        quality: DownloadQuality = "fast",
        need_video: Optional[bool] = False,
        skip_download: bool = False,
    ) -> AudioDownloadResult:
        pass

    @staticmethod
    def download_video(self, video_url: str, output_dir: Union[str, None] = None) -> str:
        pass
