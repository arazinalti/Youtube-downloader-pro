# 🎬 YouTube Downloader Pro

<div align="center">

**A simple and user-friendly desktop application for downloading YouTube videos.**

[![Python](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org/)
[![CustomTkinter](https://img.shields.io/badge/UI-CustomTkinter-purple.svg)](https://github.com/TomSchimansky/CustomTkinter)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-orange.svg)](http://makeapullrequest.com)

</div>

---

## Overview

YouTube Downloader Pro is a desktop application built with Python and CustomTkinter. It provides a graphical interface for downloading YouTube videos and playlists, selecting video quality, and converting videos to MP3 audio.

The goal is to provide a simple and accessible downloading experience without requiring users to interact with command-line tools.

## Features

- **Video Downloads:** Download individual YouTube videos.
- **Playlist Downloads:** Download entire YouTube playlists.
- **Quality Selection:** Choose video quality from 240p up to 4K, depending on availability.
- **MP3 Conversion:** Extract and convert video audio to MP3.
- **Subtitle Support:** Download available subtitles.
- **Proxy Support:** Connect through proxy servers.
- **Modern Interface:** Dark and light appearance modes.
- **Download Progress:** Monitor download progress through the graphical interface.

## Requirements

Before installing the application, make sure you have:

- Python 3.12 or newer.
- FFmpeg (required for audio conversion and certain media processing operations).

## Installation

### 1. Clone the repository

Open your terminal or command prompt and run:

```bash
git clone https://github.com/arazinalti/Youtube-downloader-pro.git
```

### 2. Open the project directory

```bash
cd Youtube-downloader-pro
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the application

**Windows:**

```bash
python main.py
```

**Linux / macOS:**

```bash
python3 main.py
```

**Note:** Cross-platform compatibility is still being improved. Some features may not work correctly on all operating systems.

## How to Use

1. Launch the application.
2. Paste a YouTube video or playlist URL into the URL field.
3. Click **Fetch Info** to retrieve the available video information.
4. Select your preferred video quality or audio format.
5. Choose the download location.
6. Start the download and monitor its progress.

## Project Structure

The main project files include:

| File | Description |
|---|---|
| `main.py` | Application entry point |
| `downloader.py` | Video downloading functionality |
| `ui.py` | Graphical user interface |
| `requirements.txt` | Python dependencies |

## Troubleshooting

If you encounter problems while running the application:

- Make sure Python 3.12 or newer is installed.
- Verify that all dependencies have been installed successfully.
- Make sure FFmpeg is installed and accessible if you are using audio conversion.
- Check your internet connection and proxy configuration.
- Make sure the YouTube URL is valid and accessible.

If the problem persists, please open an issue on GitHub and include the error message and relevant logs.

## Contributing

Suggestions, bug reports, and contributions are welcome.

If you find a bug or have an idea for improvement, feel free to open an issue or submit a pull request.

## License

This project is distributed under the MIT License. See the [LICENSE](LICENSE) file for more information.

## Contact

For questions, suggestions, or bug reports, please use the GitHub Issues section.
