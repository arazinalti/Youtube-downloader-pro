import yt_dlp
import threading
import os
from datetime import datetime
from queue import Queue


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

    def build_format(self, format_id, is_audio):
        if is_audio:
            return "bestaudio[ext=m4a]/bestaudio/best"
        if not format_id or format_id == "bestvideo+bestaudio":
            return "bestvideo[ext=mp4]+bestaudio[ext=m4a]/bestvideo+bestaudio/best"
        if "+" in format_id:
            return f"{format_id}/best"
        return f"{format_id}+bestaudio[ext=m4a]/best"

    def base_opts(self, download_dir, is_audio=False, download_subs=False):
        opts = {
            "outtmpl": os.path.join(download_dir, "%(title)s.%(ext)s"),
            "progress_hooks": [self.progress_hook],
            "quiet": True,
            "no_warnings": True,
            "ignoreerrors": False,
            "nocheckcertificate": True,
            "retries": 10,
            "fragment_retries": 10,
            "http_chunk_size": 10485760,
            "concurrent_fragment_downloads": 5,
            "merge_output_format": "mp4",
            "format_sort": ["acodec:m4a", "acodec:aac"],
            "windowsfilenames": True,
        }
        if download_subs:
            opts["writesubtitles"] = True
            opts["writeautomaticsub"] = True
            opts["subtitleslangs"] = ["en", "fa"]
            opts["subtitlesformat"] = "srt"
        if is_audio:
            opts["postprocessors"] = [
                {
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "mp3",
                    "preferredquality": "192",
                }
            ]
        if self.proxy:
            opts["proxy"] = self.proxy
            opts["socket_timeout"] = 30
        return opts

    def get_video_info(self, url):
        try:
            ydl_opts = {
                "quiet": True,
                "no_warnings": True,
                "extract_flat": False,
                "ignoreerrors": False,
                "nocheckcertificate": True,
            }
            if self.proxy:
                ydl_opts["proxy"] = self.proxy
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                is_playlist = "entries" in info
                entries = info.get("entries", []) if is_playlist else []
                source = entries[0] if entries and entries[0] else info
                formats = []
                for f in source.get("formats", []):
                    vcodec = f.get("vcodec")
                    acodec = f.get("acodec")
                    height = f.get("height") or 0
                    if vcodec == "none":
                        continue
                    if not height:
                        continue
                    if acodec and acodec != "none":
                        quality = f"{height}p"
                    else:
                        quality = f"{height}p (video only)"
                    formats.append(
                        {
                            "format_id": str(f.get("format_id", "")),
                            "quality": quality,
                            "ext": f.get("ext", "mp4"),
                            "filesize": f.get("filesize") or 0,
                        }
                    )
                seen = set()
                unique_formats = []
                for f in formats:
                    if f["quality"] not in seen:
                        seen.add(f["quality"])
                        unique_formats.append(f)
                unique_formats.sort(
                    key=lambda x: int(x["quality"].split("p")[0]) if "p" in x["quality"] else 0,
                    reverse=True,
                )
                return {
                    "title": info.get("title", "Unknown"),
                    "duration": info.get("duration", 0),
                    "thumbnail": info.get("thumbnail", ""),
                    "formats": unique_formats[:20],
                    "uploader": info.get("uploader", "Unknown"),
                    "is_playlist": is_playlist,
                    "playlist_count": len(entries) if is_playlist else 0,
                    "entries": entries if is_playlist else [],
                }
        except Exception as e:
            if self.error_callback:
                self.error_callback(str(e))
            return None

    def download_video(self, url, format_id, quality_name, is_audio=False, download_subs=False):
        def worker():
            try:
                date_str = datetime.now().strftime("%Y-%m-%d")
                download_dir = os.path.join(self.download_path, f"YouTube_{date_str}")
                os.makedirs(download_dir, exist_ok=True)
                opts = self.base_opts(download_dir, is_audio, download_subs)
                opts["format"] = self.build_format(format_id, is_audio)
                with yt_dlp.YoutubeDL(opts) as ydl:
                    ydl.download([url])
                if self.finished_callback:
                    self.finished_callback(f"Download complete: {download_dir}")
            except Exception as e:
                if self.error_callback:
                    self.error_callback(f"Error: {str(e)}")
        thread = threading.Thread(target=worker, daemon=True)
        thread.start()
        return thread

    def download_playlist(self, url, format_id, quality_name, is_audio=False, download_subs=False, max_items=None):
        def worker():
            try:
                date_str = datetime.now().strftime("%Y-%m-%d")
                download_dir = os.path.join(self.download_path, f"YouTube_{date_str}")
                os.makedirs(download_dir, exist_ok=True)
                opts = self.base_opts(download_dir, is_audio, download_subs)
                opts["format"] = self.build_format(format_id, is_audio)
                if max_items:
                    opts["playlistend"] = max_items
                with yt_dlp.YoutubeDL(opts) as ydl:
                    ydl.download([url])
                if self.finished_callback:
                    self.finished_callback(f"Playlist downloaded: {download_dir}")
            except Exception as e:
                if self.error_callback:
                    self.error_callback(f"Error: {str(e)}")
        thread = threading.Thread(target=worker, daemon=True)
        thread.start()
        return thread

    def download_multiple(self, urls, format_id, is_audio=False, download_subs=False):
        def worker():
            try:
                date_str = datetime.now().strftime("%Y-%m-%d")
                download_dir = os.path.join(self.download_path, f"YouTube_{date_str}")
                os.makedirs(download_dir, exist_ok=True)
                total = len(urls)
                for i, url in enumerate(urls):
                    if self.queue_callback:
                        self.queue_callback(i + 1, total, f"Downloading {i + 1}/{total}")
                    opts = self.base_opts(download_dir, is_audio, download_subs)
                    opts["format"] = self.build_format(format_id, is_audio)
                    with yt_dlp.YoutubeDL(opts) as ydl:
                        ydl.download([url])
                if self.finished_callback:
                    self.finished_callback(f"All downloads complete: {download_dir}")
            except Exception as e:
                if self.error_callback:
                    self.error_callback(f"Error: {str(e)}")
        thread = threading.Thread(target=worker, daemon=True)
        thread.start()
        return thread

    def progress_hook(self, d):
        if d["status"] == "downloading":
            if self.progress_callback:
                percent_str = d.get("_percent_str", "0%")
                try:
                    percent_float = float(percent_str.replace("%", "").strip())
                except Exception:
                    downloaded = d.get("downloaded_bytes") or 0
                    total = d.get("total_bytes") or d.get("total_bytes_estimate") or 1
                    percent_float = (downloaded / total) * 100 if total else 0
                speed = d.get("_speed_str", "N/A")
                eta = d.get("_eta_str", "N/A")
                downloaded_str = d.get("_downloaded_str", "N/A")
                total_str = d.get("_total_bytes_str", "N/A")
                self.progress_callback(
                    percent_float,
                    f"Speed: {speed}  |  ETA: {eta}",
                    f"{downloaded_str} / {total_str}",
                )
        elif d["status"] == "finished":
            if self.progress_callback:
                self.progress_callback(100, "Finalizing...", "Complete")