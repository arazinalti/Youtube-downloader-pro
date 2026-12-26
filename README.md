<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=6366f1&height=200&section=header&text=YouTube%20Downloader%20Pro&fontSize=42&fontColor=ffffff&animation=fadeIn&fontAlignY=38&desc=Download%20YouTube%20videos%20with%20a%20modern%20desktop%20UI&descAlignY=58&descSize=16" alt="header" />

<a href="https://github.com/arazinalti/Youtube-downloader-pro">
  <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=600&size=24&duration=3000&pause=1000&color=6366F1&center=true&vCenter=true&width=650&lines=Download+YouTube+videos+and+playlists;Choose+quality+up+to+4K;Convert+to+MP3+with+one+click;Modern+dark+and+light+UI;Built+with+Python+%2B+CustomTkinter" alt="Typing SVG" />
</a>

<br/>

<a href="https://www.python.org/">
  <img src="https://img.shields.io/badge/Python-3.12+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
</a>
<a href="https://github.com/TomSchimansky/CustomTkinter">
  <img src="https://img.shields.io/badge/CustomTkinter-6.0-6366F1?style=for-the-badge&logo=python&logoColor=white" alt="CustomTkinter" />
</a>
<a href="https://github.com/yt-dlp/yt-dlp">
  <img src="https://img.shields.io/badge/yt--dlp-latest-red?style=for-the-badge&logo=youtube&logoColor=white" alt="yt-dlp" />
</a>
<a href="https://ffmpeg.org/">
  <img src="https://img.shields.io/badge/FFmpeg-required-007808?style=for-the-badge&logo=ffmpeg&logoColor=white" alt="FFmpeg" />
</a>
<a href="LICENSE">
  <img src="https://img.shields.io/badge/License-MIT-22c55e?style=for-the-badge&logo=opensourceinitiative&logoColor=white" alt="License" />
</a>
<a href="https://github.com/arazinalti/Youtube-downloader-pro/stargazers">
  <img src="https://img.shields.io/github/stars/arazinalti/Youtube-downloader-pro?style=for-the-badge&color=facc15&logo=github" alt="Stars" />
</a>
<a href="https://github.com/arazinalti/Youtube-downloader-pro/network/members">
  <img src="https://img.shields.io/github/forks/arazinalti/Youtube-downloader-pro?style=for-the-badge&color=6366f1&logo=github" alt="Forks" />
</a>
<a href="https://github.com/arazinalti/Youtube-downloader-pro/issues">
  <img src="https://img.shields.io/github/issues/arazinalti/Youtube-downloader-pro?style=for-the-badge&color=ef4444&logo=github" alt="Issues" />
</a>

<br/><br/>

<a href="#-demo">
  <img src="https://img.shields.io/badge/%E2%96%B6%EF%B8%8F%20Watch%20Demo-6366F1?style=for-the-badge&logo=youtube&logoColor=white" alt="Watch Demo" />
</a>
<a href="#-installation">
  <img src="https://img.shields.io/badge/%F0%9F%93%A6%20Installation-22c55e?style=for-the-badge" alt="Installation" />
</a>
<a href="https://github.com/arazinalti/Youtube-downloader-pro/issues">
  <img src="https://img.shields.io/badge/%F0%9F%90%9B%20Report%20Bug-ef4444?style=for-the-badge" alt="Report Bug" />
</a>

</div>

---

## 📋 Table of Contents

- [✨ About](#-about)
- [🎬 Demo](#-demo)
- [🚀 Features](#-features)
- [🛠️ Tech Stack](#-tech-stack)
- [⚙️ Requirements](#-requirements)
- [📦 Installation](#-installation)
- [🎯 How to Use](#-how-to-use)
- [📁 Project Structure](#-project-structure)
- [🧯 Troubleshooting](#-troubleshooting)
- [🤝 Contributing](#-contributing)
- [⭐ Star History](#-star-history)
- [📄 License](#-license)
- [📞 Contact](#-contact)

---

## ✨ About

**YouTube Downloader Pro** is a modern desktop application built with Python and CustomTkinter. It provides a clean, professional graphical interface for downloading YouTube videos, playlists, and audio — without ever touching a command line.

Whether you want to save a single video, grab an entire playlist, or extract audio as MP3, the app handles it with a smooth progress bar, quality selector, and dark/light themes.

> 🎯 **Design goal:** A polished, native-feeling desktop experience that looks and feels like a modern paid tool.

---

## 🎬 Demo

<div align="center">

![Demo](screenshots/demo.gif)

</div>

> 💡 *If the animation above doesn't play, replace `screenshots/demo.gif` with your own screen recording. See [How to record the demo](#-how-to-record-the-demo) below.*

### 📸 Screenshots

<div align="center">

| Dark Theme | Light Theme |
|:---:|:---:|
| ![Dark](screenshots/main-dark.png) | ![Light](screenshots/main-light.png) |

| Settings | Download in Progress |
|:---:|:---:|
| ![Settings](screenshots/settings.png) | ![Progress](screenshots/progress.png) |

</div>

---

## 🚀 Features

<table>
<tr>
<td width="50%">

### 📥 Download
- Single video download
- Playlist download with optional limit
- Multiple URLs at once (batch mode)
- Quality selection up to 4K
- Auto quality mode (picks the best)

</td>
<td width="50%">

### 🎵 Audio & Subtitles
- Convert video to MP3 (192 kbps)
- Download available subtitles (EN & FA)
- Audio-only mode
- Automatic audio merging

</td>
</tr>
<tr>
<td>

### 🎨 Interface
- Modern dark / light themes
- Sidebar navigation
- Real-time progress with speed and ETA
- Queue status for batch downloads
- Native desktop feel

</td>
<td>

### 🌐 Network
- HTTP and SOCKS5 proxy support
- Proxy connectivity test
- Retry logic and fragment retries
- Configurable save location

</td>
</tr>
</table>

---

## 🛠️ Tech Stack

<div align="center">

| Component | Role | Version |
|:---:|:---:|:---:|
| 🐍 **Python** | Core language | 3.12+ |
| 🎨 **CustomTkinter** | Modern UI framework | 6.0 |
| 📥 **yt-dlp** | YouTube download engine | latest |
| 🎬 **FFmpeg** | Audio merging & conversion | latest |
| 🧵 **Threading** | Concurrent downloads | built-in |
| 🌐 **Requests + PySocks** | Proxy support | latest |

</div>

---

## ⚙️ Requirements

Before you start, make sure you have:

- ✅ **Python 3.12 or newer** — [Download](https://www.python.org/downloads/)
- ✅ **FFmpeg** — **required** for audio merging and MP3 conversion
  - Windows: `winget install Gyan.FFmpeg` or [download](https://ffmpeg.org/download.html)
  - macOS: `brew install ffmpeg`
  - Linux: `sudo apt install ffmpeg`

> ⚠️ **Important:** Without FFmpeg, downloaded videos will have **no audio**. FFmpeg must be in your system PATH.

---

## 📦 Installation

### 1. Clone the repository

```bash
git clone https://github.com/arazinalti/Youtube-downloader-pro.git
cd Youtube-downloader-pro
