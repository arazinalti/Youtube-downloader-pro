import os
import shutil
from downloader import YouTubeDownloader
from ui import DownloaderUI


def main():
    proxy = None
    downloader = YouTubeDownloader(proxy=proxy)
    app = DownloaderUI(downloader)

    try:
        icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icon.ico")
        if os.path.exists(icon_path):
            app.window.iconbitmap(icon_path)
    except Exception:
        pass

    if shutil.which("ffmpeg") is None:
        def warn():
            try:
                from CTkMessagebox import CTkMessagebox
                CTkMessagebox(
                    title="FFmpeg Missing",
                    message="FFmpeg not found in PATH. Video downloads will have no audio until FFmpeg is installed.",
                    icon="warning",
                )
            except Exception:
                pass
        app.window.after(300, warn)

    app.run()


if __name__ == "__main__":
    main()