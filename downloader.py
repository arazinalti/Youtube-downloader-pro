import yt_dlp
import threading
import os
from datetime import datetime
import re
from queue import Queue
import time


class YouTubeDownloader:
    def __init__(self, download_path=None, proxy=None):
        self.download_path = download_path or os.path.join(
            os.path.expanduser("~"), "Downloads"
        )
        self.progress_callback = None
        self.finished_callback = None
        self.error_callback = None
        self.queue_callback = None
        self.proxy = proxy
        self.current_downloads = []
        self.download_queue = Queue()
        self.is_processing = False
        self.total_items = 0
        self.completed_items = 0

    def set_callbacks(self, progress, finished, error, queue_update=None):
        self.progress_callback = progress
        self.finished_callback = finished
        self.error_callback = error
        self.queue_callback = queue_update

    def get_video_info(self, url):
        try:
            ydl_opts = {
                "quiet": True,
                "no_warnings": True,
                "extract_flat": False,
                "ignoreerrors": True,
            }

            if self.proxy:
                ydl_opts["proxy"] = self.proxy
                ydl_opts["source_address"] = "0.0.0.0"

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)

                # تشخیص پلی‌لیست
                is_playlist = "entries" in info
                formats = []

                if is_playlist:
                    entries = info.get("entries", [])
                    first_entry = entries[0] if entries else info
                    for f in first_entry.get("formats", []):
                        if f.get("vcodec") != "none" and f.get("acodec") != "none":
                            height = f.get("height", 0)
                            if height:
                                formats.append(
                                    {
                                        "format_id": f["format_id"],
                                        "quality": f"{height}p",
                                        "ext": f["ext"],
                                        "filesize": f.get("filesize", 0),
                                    }
                                )
                        elif f.get("vcodec") != "none":
                            height = f.get("height", 0)
                            if height:
                                formats.append(
                                    {
                                        "format_id": f["format_id"],
                                        "quality": f"{height}p (video only)",
                                        "ext": f["ext"],
                                        "filesize": f.get("filesize", 0),
                                    }
                                )
                else:
                    for f in info.get("formats", []):
                        if f.get("vcodec") != "none" and f.get("acodec") != "none":
                            height = f.get("height", 0)
                            if height:
                                formats.append(
                                    {
                                        "format_id": f["format_id"],
                                        "quality": f"{height}p",
                                        "ext": f["ext"],
                                        "filesize": f.get("filesize", 0),
                                    }
                                )
                        elif f.get("vcodec") != "none":
                            height = f.get("height", 0)
                            if height:
                                formats.append(
                                    {
                                        "format_id": f["format_id"],
                                        "quality": f"{height}p (video only)",
                                        "ext": f["ext"],
                                        "filesize": f.get("filesize", 0),
                                    }
                                )

                seen = set()
                unique_formats = []
                for f in formats:
                    key = f["quality"]
                    if key not in seen:
                        seen.add(key)
                        unique_formats.append(f)

                unique_formats.sort(
                    key=lambda x: (
                        int(x["quality"].split("p")[0]) if "p" in x["quality"] else 0
                    ),
                    reverse=True,
                )

                return {
                    "title": info.get("title", "Unknown"),
                    "duration": info.get("duration", 0),
                    "thumbnail": info.get("thumbnail", ""),
                    "formats": unique_formats[:20],
                    "uploader": info.get("uploader", "Unknown"),
                    "is_playlist": is_playlist,
                    "playlist_count": (
                        len(info.get("entries", [])) if is_playlist else 0
                    ),
                    "entries": info.get("entries", []) if is_playlist else [],
                }
        except Exception as e:
            if self.error_callback:
                self.error_callback(str(e))
            return None

    def download_video(
        self, url, format_id, quality_name, is_audio=False, download_subs=False
    ):
        def download_thread():
            try:
                date_str = datetime.now().strftime("%Y-%m-%d")
                download_dir = os.path.join(self.download_path, f"YouTube_{date_str}")
                os.makedirs(download_dir, exist_ok=True)

                ydl_opts = {
                    "format": format_id if not is_audio else "bestaudio/best",
                    "outtmpl": os.path.join(download_dir, "%(title)s.%(ext)s"),
                    "progress_hooks": [self.progress_hook],
                    "quiet": True,
                    "no_warnings": True,
                    "ignoreerrors": True,
                    "nocheckcertificate": True,
                    "retries": 10,
                    "fragment_retries": 10,
                    "http_chunk_size": 10485760,
                    "concurrent_fragment_downloads": 5,
                    "extractor_args": {
                        "youtube": {
                            "skip": ["hls", "dash"] if not is_audio else [],
                        }
                    },
                }

                # دانلود زیرنویس
                if download_subs:
                    ydl_opts["writesubtitles"] = True
                    ydl_opts["writeautomaticsub"] = True
                    ydl_opts["subtitleslangs"] = ["en", "fa"]
                    ydl_opts["subtitlesformat"] = "srt"

                # تبدیل به MP3
                if is_audio:
                    ydl_opts["postprocessors"] = [
                        {
                            "key": "FFmpegExtractAudio",
                            "preferredcodec": "mp3",
                            "preferredquality": "192",
                        }
                    ]
                    ydl_opts["outtmpl"] = os.path.join(
                        download_dir, "%(title)s.%(ext)s"
                    )

                if self.proxy:
                    ydl_opts["proxy"] = self.proxy
                    ydl_opts["source_address"] = "0.0.0.0"
                    ydl_opts["socket_timeout"] = 30

                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    ydl.download([url])

                if self.finished_callback:
                    self.finished_callback(
                        f"✅ Download complete!\n📁 Location: {download_dir}"
                    )

            except Exception as e:
                if self.error_callback:
                    self.error_callback(f"❌ Error: {str(e)}")

        thread = threading.Thread(target=download_thread, daemon=True)
        thread.start()
        return thread

    def download_playlist(
        self,
        url,
        format_id,
        quality_name,
        is_audio=False,
        download_subs=False,
        max_items=None,
    ):
        """دانلود پلی‌لیست با قابلیت محدود کردن تعداد"""

        def download_thread():
            try:
                date_str = datetime.now().strftime("%Y-%m-%d")
                download_dir = os.path.join(self.download_path, f"YouTube_{date_str}")
                os.makedirs(download_dir, exist_ok=True)

                ydl_opts = {
                    "format": format_id if not is_audio else "bestaudio/best",
                    "outtmpl": os.path.join(download_dir, "%(title)s.%(ext)s"),
                    "progress_hooks": [self.progress_hook],
                    "quiet": True,
                    "no_warnings": True,
                    "ignoreerrors": True,
                    "nocheckcertificate": True,
                    "retries": 10,
                    "fragment_retries": 10,
                    "http_chunk_size": 10485760,
                    "concurrent_fragment_downloads": 5,
                    "extractor_args": {
                        "youtube": {
                            "skip": ["hls", "dash"] if not is_audio else [],
                        }
                    },
                }

                if max_items:
                    ydl_opts["playlistend"] = max_items

                if download_subs:
                    ydl_opts["writesubtitles"] = True
                    ydl_opts["writeautomaticsub"] = True
                    ydl_opts["subtitleslangs"] = ["en", "fa"]
                    ydl_opts["subtitlesformat"] = "srt"

                if is_audio:
                    ydl_opts["postprocessors"] = [
                        {
                            "key": "FFmpegExtractAudio",
                            "preferredcodec": "mp3",
                            "preferredquality": "192",
                        }
                    ]

                if self.proxy:
                    ydl_opts["proxy"] = self.proxy
                    ydl_opts["source_address"] = "0.0.0.0"
                    ydl_opts["socket_timeout"] = 30

                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    ydl.download([url])

                if self.finished_callback:
                    self.finished_callback(
                        f"✅ Playlist downloaded!\n📁 Location: {download_dir}"
                    )

            except Exception as e:
                if self.error_callback:
                    self.error_callback(f"❌ Error: {str(e)}")

        thread = threading.Thread(target=download_thread, daemon=True)
        thread.start()
        return thread

    def download_multiple(self, urls, format_id, is_audio=False, download_subs=False):
        """دانلود همزمان چند ویدیو"""

        def download_thread():
            try:
                date_str = datetime.now().strftime("%Y-%m-%d")
                download_dir = os.path.join(self.download_path, f"YouTube_{date_str}")
                os.makedirs(download_dir, exist_ok=True)

                for i, url in enumerate(urls):
                    if self.queue_callback:
                        self.queue_callback(
                            i + 1, len(urls), f"Downloading {i+1}/{len(urls)}"
                        )

                    ydl_opts = {
                        "format": format_id if not is_audio else "bestaudio/best",
                        "outtmpl": os.path.join(download_dir, "%(title)s.%(ext)s"),
                        "progress_hooks": [self.progress_hook],
                        "quiet": True,
                        "no_warnings": True,
                        "ignoreerrors": True,
                        "nocheckcertificate": True,
                        "retries": 10,
                        "fragment_retries": 10,
                        "http_chunk_size": 10485760,
                        "concurrent_fragment_downloads": 5,
                    }

                    if download_subs:
                        ydl_opts["writesubtitles"] = True
                        ydl_opts["writeautomaticsub"] = True
                        ydl_opts["subtitleslangs"] = ["en", "fa"]
                        ydl_opts["subtitlesformat"] = "srt"

                    if is_audio:
                        ydl_opts["postprocessors"] = [
                            {
                                "key": "FFmpegExtractAudio",
                                "preferredcodec": "mp3",
                                "preferredquality": "192",
                            }
                        ]

                    if self.proxy:
                        ydl_opts["proxy"] = self.proxy
                        ydl_opts["source_address"] = "0.0.0.0"
                        ydl_opts["socket_timeout"] = 30

                    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                        ydl.download([url])

                if self.finished_callback:
                    self.finished_callback(
                        f"✅ All downloads complete!\n📁 Location: {download_dir}"
                    )

            except Exception as e:
                if self.error_callback:
                    self.error_callback(f"❌ Error: {str(e)}")

        thread = threading.Thread(target=download_thread, daemon=True)
        thread.start()
        return thread

    def progress_hook(self, d):
        if d["status"] == "downloading":
            if self.progress_callback:
                percent = d.get("_percent_str", "0%").strip("%")
                try:
                    percent_float = float(percent)
                except:
                    percent_float = 0

                speed = d.get("_speed_str", "N/A")
                eta = d.get("_eta_str", "N/A")
                downloaded = d.get("_downloaded_str", "N/A")
                total = d.get("_total_bytes_str", "N/A")

                self.progress_callback(
                    percent_float,
                    f"⚡ {speed}  •  ETA: {eta}",
                    f"{downloaded} / {total}",
                )
        elif d["status"] == "finished":
            if self.progress_callback:
                self.progress_callback(100, "✅ Finalizing...", "Complete!")
