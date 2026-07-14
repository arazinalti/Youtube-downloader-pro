from downloader import YouTubeDownloader
from ui import DownloaderUI

if __name__ == "__main__":
    # Default proxy (you can change this)
    proxy = "socks5://127.0.0.1:1080"

    # If you don't want to use a proxy:
    # proxy = None

    downloader = YouTubeDownloader(proxy=proxy)
    app = DownloaderUI(downloader)
    app.run()
