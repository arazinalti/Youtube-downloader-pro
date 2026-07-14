import customtkinter as ctk
from CTkMessagebox import CTkMessagebox
import threading
import os
from datetime import datetime
from tkinter import filedialog
import socket
import socks
import re
import requests

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class DownloaderUI:
    def __init__(self, downloader):
        self.downloader = downloader
        self.current_info = None
        self.is_dark = True
        self.download_path = os.path.join(os.path.expanduser("~"), "Downloads")
        self.proxy_status = False
        self.checking_proxy = False
        self.is_playlist = False
        self.playlist_count = 0
        self.multiple_urls = []

        self.window = ctk.CTk()
        self.window.title("YouTube Downloader Pro")
        self.window.geometry("1100x900")
        self.window.minsize(1000, 800)

        self.window.grid_columnconfigure(0, weight=1)
        self.window.grid_rowconfigure(0, weight=1)

        self.font_family = "Segoe UI"

        self.main_frame = ctk.CTkFrame(
            self.window, corner_radius=24, fg_color=("gray92", "gray10"), border_width=0
        )
        self.main_frame.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(0, weight=0)
        self.main_frame.grid_rowconfigure(1, weight=0)
        self.main_frame.grid_rowconfigure(2, weight=0)
        self.main_frame.grid_rowconfigure(3, weight=0)
        self.main_frame.grid_rowconfigure(4, weight=1)
        self.main_frame.grid_rowconfigure(5, weight=0)

        self.build_header()
        self.build_url_section()
        self.build_options_section()
        self.build_proxy_section()
        self.build_folder_section()
        self.build_content_section()
        self.build_download_section()

        self.downloader.set_callbacks(
            self.update_progress,
            self.download_finished,
            self.show_error,
            self.update_queue_status,
        )

    def build_header(self):
        header_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent", height=60)
        header_frame.grid(row=0, column=0, padx=30, pady=(20, 12), sticky="ew")
        header_frame.grid_columnconfigure(0, weight=1)
        header_frame.grid_columnconfigure(1, weight=0)

        title_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        title_frame.grid(row=0, column=0, sticky="w")

        title_label = ctk.CTkLabel(
            title_frame,
            text="YouTube Downloader Pro",
            font=ctk.CTkFont(size=28, weight="bold", family=self.font_family),
            text_color=("#1a1a2e", "#ffffff"),
        )
        title_label.pack(side="left")

        badge = ctk.CTkLabel(
            title_frame,
            text="v3.0",
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color="#6C63FF",
            fg_color=("#d0c8ff", "#2d2b4a"),
            corner_radius=6,
            padx=8,
            pady=2,
        )
        badge.pack(side="left", padx=(10, 0))

        self.theme_btn = ctk.CTkButton(
            header_frame,
            text="🌙",
            width=36,
            height=36,
            corner_radius=18,
            fg_color=("gray85", "gray20"),
            hover_color=("gray75", "gray30"),
            font=ctk.CTkFont(size=16),
            command=self.toggle_theme,
        )
        self.theme_btn.grid(row=0, column=1, sticky="e")

    def build_url_section(self):
        url_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        url_frame.grid(row=1, column=0, padx=30, pady=(4, 10), sticky="ew")
        url_frame.grid_columnconfigure(0, weight=1)
        url_frame.grid_columnconfigure(1, weight=0)
        url_frame.grid_columnconfigure(2, weight=0)

        url_label = ctk.CTkLabel(
            url_frame,
            text="Video URL",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=("gray50", "gray55"),
            anchor="w",
        )
        url_label.grid(row=0, column=0, sticky="w", pady=(0, 6))

        self.url_entry = ctk.CTkEntry(
            url_frame,
            placeholder_text="https://www.youtube.com/watch?v=... or playlist URL",
            height=44,
            font=ctk.CTkFont(size=13, family=self.font_family),
            corner_radius=12,
            border_width=1.5,
            border_color=("gray75", "gray30"),
            fg_color=("white", "gray16"),
        )
        self.url_entry.grid(row=1, column=0, sticky="ew", padx=(0, 8))

        self.paste_btn = ctk.CTkButton(
            url_frame,
            text="📋",
            width=40,
            height=40,
            corner_radius=20,
            font=ctk.CTkFont(size=13),
            fg_color=("gray85", "gray20"),
            hover_color=("gray75", "gray30"),
            command=self.paste_from_clipboard,
        )
        self.paste_btn.grid(row=1, column=1, padx=(0, 8))

        self.get_info_btn = ctk.CTkButton(
            url_frame,
            text="Fetch Info",
            height=44,
            width=100,
            corner_radius=12,
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#6C63FF",
            hover_color="#5A52D5",
            command=self.get_info,
        )
        self.get_info_btn.grid(row=1, column=2)

    def paste_from_clipboard(self):
        try:
            text = self.window.clipboard_get()
            if text:
                self.url_entry.delete(0, "end")
                self.url_entry.insert(0, text)
        except:
            CTkMessagebox(
                title="Error", message="No text in clipboard!", icon="warning"
            )

    def build_options_section(self):
        options_frame = ctk.CTkFrame(
            self.main_frame,
            fg_color=("gray96", "gray13"),
            corner_radius=14,
            border_width=1,
            border_color=("gray88", "gray22"),
        )
        options_frame.grid(row=2, column=0, padx=30, pady=(4, 8), sticky="ew")
        options_frame.grid_columnconfigure(0, weight=1)
        options_frame.grid_columnconfigure(1, weight=1)
        options_frame.grid_columnconfigure(2, weight=1)
        options_frame.grid_columnconfigure(3, weight=1)

        options_inner = ctk.CTkFrame(options_frame, fg_color="transparent")
        options_inner.grid(row=0, column=0, columnspan=4, padx=16, pady=12, sticky="ew")
        options_inner.grid_columnconfigure(0, weight=1)
        options_inner.grid_columnconfigure(1, weight=1)
        options_inner.grid_columnconfigure(2, weight=1)
        options_inner.grid_columnconfigure(3, weight=1)

        # Auto Quality
        self.auto_quality_var = ctk.BooleanVar(value=True)
        auto_quality_check = ctk.CTkCheckBox(
            options_inner,
            text="Auto Quality",
            variable=self.auto_quality_var,
            font=ctk.CTkFont(size=12, family=self.font_family),
        )
        auto_quality_check.grid(row=0, column=0, sticky="w", padx=10)

        # Download Subtitles
        self.subs_var = ctk.BooleanVar(value=False)
        subs_check = ctk.CTkCheckBox(
            options_inner,
            text="Subtitles",
            variable=self.subs_var,
            font=ctk.CTkFont(size=12, family=self.font_family),
        )
        subs_check.grid(row=0, column=1, sticky="w", padx=10)

        # Convert to MP3
        self.audio_var = ctk.BooleanVar(value=False)
        audio_check = ctk.CTkCheckBox(
            options_inner,
            text="MP3 Audio",
            variable=self.audio_var,
            font=ctk.CTkFont(size=12, family=self.font_family),
            command=self.toggle_audio_mode,
        )
        audio_check.grid(row=0, column=2, sticky="w", padx=10)

        # Download Playlist
        self.playlist_var = ctk.BooleanVar(value=False)
        playlist_check = ctk.CTkCheckBox(
            options_inner,
            text="Playlist",
            variable=self.playlist_var,
            font=ctk.CTkFont(size=12, family=self.font_family),
            command=self.toggle_playlist_mode,
        )
        playlist_check.grid(row=0, column=3, sticky="w", padx=10)

        # Max items in playlist
        self.max_items_label = ctk.CTkLabel(
            options_inner,
            text="Max Items:",
            font=ctk.CTkFont(size=11, family=self.font_family),
            text_color=("gray50", "gray55"),
        )
        self.max_items_label.grid(row=1, column=0, sticky="w", padx=10, pady=(8, 0))

        self.max_items_entry = ctk.CTkEntry(
            options_inner,
            placeholder_text="All",
            width=80,
            height=30,
            font=ctk.CTkFont(size=12, family=self.font_family),
            corner_radius=8,
            border_width=1,
            border_color=("gray80", "gray28"),
            fg_color=("white", "gray16"),
        )
        self.max_items_entry.grid(
            row=1, column=0, sticky="w", padx=(90, 0), pady=(8, 0)
        )

        # Multiple URLs indicator
        self.multiple_label = ctk.CTkLabel(
            options_inner,
            text="",
            font=ctk.CTkFont(size=11, family=self.font_family),
            text_color=("gray50", "gray55"),
        )
        self.multiple_label.grid(row=1, column=1, sticky="w", padx=10, pady=(8, 0))

    def toggle_audio_mode(self):
        if self.audio_var.get():
            self.subs_var.set(False)
            self.subs_check.configure(state="disabled")
        else:
            self.subs_check.configure(state="normal")

    def toggle_playlist_mode(self):
        if self.playlist_var.get():
            self.max_items_entry.configure(state="normal")
        else:
            self.max_items_entry.configure(state="disabled")
            self.max_items_entry.delete(0, "end")

    def build_proxy_section(self):
        proxy_frame = ctk.CTkFrame(
            self.main_frame,
            fg_color=("gray96", "gray13"),
            corner_radius=14,
            border_width=1,
            border_color=("gray88", "gray22"),
        )
        proxy_frame.grid(row=3, column=0, padx=30, pady=(4, 8), sticky="ew")
        proxy_frame.grid_columnconfigure(0, weight=0)
        proxy_frame.grid_columnconfigure(1, weight=1)
        proxy_frame.grid_columnconfigure(2, weight=0)
        proxy_frame.grid_columnconfigure(3, weight=0)
        proxy_frame.grid_columnconfigure(4, weight=0)
        proxy_frame.grid_columnconfigure(5, weight=0)

        proxy_inner = ctk.CTkFrame(proxy_frame, fg_color="transparent")
        proxy_inner.grid(row=0, column=0, columnspan=6, padx=16, pady=12, sticky="ew")
        proxy_inner.grid_columnconfigure(0, weight=0)
        proxy_inner.grid_columnconfigure(1, weight=1)
        proxy_inner.grid_columnconfigure(2, weight=0)
        proxy_inner.grid_columnconfigure(3, weight=0)
        proxy_inner.grid_columnconfigure(4, weight=0)
        proxy_inner.grid_columnconfigure(5, weight=0)

        proxy_label = ctk.CTkLabel(
            proxy_inner,
            text="Proxy",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=("gray50", "gray55"),
            anchor="w",
        )
        proxy_label.grid(row=0, column=0, sticky="w", padx=(0, 10))

        self.proxy_entry = ctk.CTkEntry(
            proxy_inner,
            placeholder_text="socks5://127.0.0.1:1080",
            height=36,
            font=ctk.CTkFont(size=12, family=self.font_family),
            corner_radius=10,
            border_width=1,
            border_color=("gray80", "gray28"),
            fg_color=("white", "gray16"),
        )
        self.proxy_entry.grid(row=0, column=1, sticky="ew", padx=(0, 8))

        if self.downloader.proxy:
            self.proxy_entry.insert(0, self.downloader.proxy)

        self.proxy_paste_btn = ctk.CTkButton(
            proxy_inner,
            text="📋",
            width=32,
            height=32,
            corner_radius=16,
            font=ctk.CTkFont(size=11),
            fg_color=("gray85", "gray20"),
            hover_color=("gray75", "gray30"),
            command=self.paste_proxy,
        )
        self.proxy_paste_btn.grid(row=0, column=2, padx=(0, 6))

        self.ping_btn = ctk.CTkButton(
            proxy_inner,
            text="🌐",
            width=32,
            height=32,
            corner_radius=16,
            font=ctk.CTkFont(size=12),
            fg_color=("gray85", "gray20"),
            hover_color=("gray75", "gray30"),
            command=self.check_proxy,
        )
        self.ping_btn.grid(row=0, column=3, padx=(0, 6))

        self.proxy_status_label = ctk.CTkLabel(
            proxy_inner, text="⚪", font=ctk.CTkFont(size=14), width=24
        )
        self.proxy_status_label.grid(row=0, column=4, padx=(0, 8))

        self.proxy_btn = ctk.CTkButton(
            proxy_inner,
            text="Apply",
            height=36,
            width=64,
            corner_radius=10,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#f39c12",
            hover_color="#d68910",
            command=self.apply_proxy,
        )
        self.proxy_btn.grid(row=0, column=5)

    def paste_proxy(self):
        try:
            text = self.window.clipboard_get()
            if text:
                self.proxy_entry.delete(0, "end")
                self.proxy_entry.insert(0, text)
        except:
            CTkMessagebox(
                title="Error", message="No text in clipboard!", icon="warning"
            )

    def check_proxy(self):
        proxy_text = self.proxy_entry.get().strip()
        if not proxy_text:
            CTkMessagebox(
                title="Error", message="Please enter a proxy address!", icon="warning"
            )
            return

        if self.checking_proxy:
            return

        self.checking_proxy = True
        self.proxy_status_label.configure(text="⏳", text_color="#f39c12")
        self.ping_btn.configure(state="disabled", text="⏳")

        def check_thread():
            try:
                proxies = {"http": proxy_text, "https": proxy_text}

                try:
                    response = requests.get(
                        "https://www.youtube.com",
                        proxies=proxies,
                        timeout=8,
                        headers={
                            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
                        },
                    )
                    status = response.status_code == 200
                except:
                    status = self.test_proxy_socket(proxy_text)

                self.window.after(0, lambda: self.update_proxy_status(status))

            except Exception:
                self.window.after(0, lambda: self.update_proxy_status(False))
            finally:
                self.checking_proxy = False
                self.window.after(
                    0, lambda: self.ping_btn.configure(state="normal", text="🌐")
                )

        threading.Thread(target=check_thread, daemon=True).start()

    def test_proxy_socket(self, proxy_text):
        try:
            pattern = r"://([^:/]+)(?::(\d+))?"
            match = re.search(pattern, proxy_text)
            if not match:
                return False

            host = match.group(1)
            port = int(match.group(2)) if match.group(2) else 1080

            sock = socks.socksocket()
            sock.set_proxy(socks.SOCKS5, host, port)
            sock.settimeout(5)
            sock.connect(("www.youtube.com", 80))
            sock.send(b"HEAD / HTTP/1.1\r\nHost: www.youtube.com\r\n\r\n")
            response = sock.recv(1024)
            sock.close()

            return b"200" in response or b"301" in response or b"302" in response

        except Exception:
            return False

    def update_proxy_status(self, status):
        if status:
            self.proxy_status_label.configure(text="●", text_color="#2ecc71")
            self.proxy_status = True
            CTkMessagebox(
                title="Success", message="Proxy is active and responding!", icon="check"
            )
        else:
            self.proxy_status_label.configure(text="●", text_color="#e74c3c")
            self.proxy_status = False
            CTkMessagebox(
                title="Error", message="Proxy is not responding!", icon="warning"
            )

    def apply_proxy(self):
        proxy_text = self.proxy_entry.get().strip()
        if proxy_text:
            self.downloader.proxy = proxy_text
            self.check_proxy()
        else:
            self.downloader.proxy = None
            self.proxy_status_label.configure(text="○", text_color="gray")
            self.proxy_status = False
            CTkMessagebox(title="Info", message="Proxy disabled!", icon="info")

    def build_folder_section(self):
        folder_frame = ctk.CTkFrame(
            self.main_frame,
            fg_color=("gray96", "gray13"),
            corner_radius=14,
            border_width=1,
            border_color=("gray88", "gray22"),
        )
        folder_frame.grid(row=4, column=0, padx=30, pady=(4, 12), sticky="ew")
        folder_frame.grid_columnconfigure(0, weight=0)
        folder_frame.grid_columnconfigure(1, weight=1)
        folder_frame.grid_columnconfigure(2, weight=0)

        folder_inner = ctk.CTkFrame(folder_frame, fg_color="transparent")
        folder_inner.grid(row=0, column=0, columnspan=3, padx=16, pady=10, sticky="ew")
        folder_inner.grid_columnconfigure(0, weight=0)
        folder_inner.grid_columnconfigure(1, weight=1)
        folder_inner.grid_columnconfigure(2, weight=0)

        folder_label = ctk.CTkLabel(
            folder_inner,
            text="Save Location",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=("gray50", "gray55"),
            anchor="w",
        )
        folder_label.grid(row=0, column=0, sticky="w", padx=(0, 10))

        self.folder_entry = ctk.CTkEntry(
            folder_inner,
            height=36,
            font=ctk.CTkFont(size=12, family=self.font_family),
            corner_radius=10,
            border_width=1,
            border_color=("gray80", "gray28"),
            fg_color=("white", "gray16"),
        )
        self.folder_entry.grid(row=0, column=1, sticky="ew", padx=(0, 8))
        self.folder_entry.insert(0, self.download_path)
        self.folder_entry.configure(state="readonly")

        self.folder_btn = ctk.CTkButton(
            folder_inner,
            text="📁 Browse",
            height=36,
            width=80,
            corner_radius=10,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color=("gray85", "gray20"),
            hover_color=("gray75", "gray30"),
            command=self.choose_folder,
        )
        self.folder_btn.grid(row=0, column=2)

    def choose_folder(self):
        folder = filedialog.askdirectory(
            title="Select folder to save videos", initialdir=self.download_path
        )
        if folder:
            self.download_path = folder
            self.folder_entry.configure(state="normal")
            self.folder_entry.delete(0, "end")
            self.folder_entry.insert(0, folder)
            self.folder_entry.configure(state="readonly")
            self.downloader.download_path = folder

    def toggle_theme(self):
        self.is_dark = not self.is_dark
        ctk.set_appearance_mode("dark" if self.is_dark else "light")
        self.theme_btn.configure(text="☀️" if self.is_dark else "🌙")

    def build_content_section(self):
        content_frame = ctk.CTkFrame(
            self.main_frame,
            fg_color=("gray96", "gray13"),
            corner_radius=14,
            border_width=1,
            border_color=("gray88", "gray22"),
        )
        content_frame.grid(row=5, column=0, padx=30, pady=4, sticky="nsew")
        content_frame.grid_columnconfigure(0, weight=2)
        content_frame.grid_columnconfigure(1, weight=1)
        content_frame.grid_rowconfigure(0, weight=1)

        info_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        info_frame.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        info_frame.grid_columnconfigure(0, weight=1)
        info_frame.grid_rowconfigure(0, weight=0)
        info_frame.grid_rowconfigure(1, weight=1)

        self.info_label = ctk.CTkLabel(
            info_frame,
            text="Enter a video URL to start",
            font=ctk.CTkFont(size=15, family=self.font_family),
            text_color=("gray50", "gray50"),
            justify="center",
        )
        self.info_label.grid(row=0, column=0, pady=(20, 0), sticky="n")

        self.details_frame = ctk.CTkFrame(
            info_frame, fg_color=("gray92", "gray16"), corner_radius=12
        )
        self.details_frame.grid(row=1, column=0, sticky="nsew", pady=(10, 0))
        self.details_frame.grid_columnconfigure(0, weight=1)
        self.details_frame.grid_rowconfigure(0, weight=0)
        self.details_frame.grid_rowconfigure(1, weight=0)
        self.details_frame.grid_rowconfigure(2, weight=1)
        self.details_frame.grid_remove()

        self.title_label = ctk.CTkLabel(
            self.details_frame,
            text="",
            font=ctk.CTkFont(size=15, weight="bold", family=self.font_family),
            wraplength=400,
            justify="right",
        )
        self.title_label.grid(row=0, column=0, padx=16, pady=(12, 6), sticky="w")

        self.meta_label = ctk.CTkLabel(
            self.details_frame,
            text="",
            font=ctk.CTkFont(size=12, family=self.font_family),
            text_color=("gray50", "gray55"),
            justify="right",
        )
        self.meta_label.grid(row=1, column=0, padx=16, pady=(0, 12), sticky="w")

        # Queue status
        self.queue_frame = ctk.CTkFrame(self.details_frame, fg_color="transparent")
        self.queue_frame.grid(row=2, column=0, padx=16, pady=(0, 12), sticky="ew")
        self.queue_frame.grid_columnconfigure(0, weight=1)

        self.queue_label = ctk.CTkLabel(
            self.queue_frame,
            text="",
            font=ctk.CTkFont(size=11, family=self.font_family),
            text_color=("gray50", "gray55"),
        )
        self.queue_label.grid(row=0, column=0, sticky="w")

        quality_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        quality_frame.grid(row=0, column=1, padx=(10, 20), pady=20, sticky="nsew")
        quality_frame.grid_columnconfigure(0, weight=1)
        quality_frame.grid_rowconfigure(0, weight=0)
        quality_frame.grid_rowconfigure(1, weight=1)

        quality_label = ctk.CTkLabel(
            quality_frame,
            text="Download Quality",
            font=ctk.CTkFont(size=13, weight="bold", family=self.font_family),
            anchor="w",
        )
        quality_label.grid(row=0, column=0, sticky="w", pady=(0, 10))

        self.quality_list_frame = ctk.CTkScrollableFrame(
            quality_frame, fg_color=("gray92", "gray16"), corner_radius=12, height=200
        )
        self.quality_list_frame.grid(row=1, column=0, sticky="nsew")
        self.quality_list_frame.grid_columnconfigure(0, weight=1)

        self.quality_var = ctk.StringVar(value="")
        self.quality_buttons = []

        self.quality_msg = ctk.CTkLabel(
            self.quality_list_frame,
            text="Waiting for video info...",
            font=ctk.CTkFont(size=13, family=self.font_family),
            text_color=("gray50", "gray50"),
        )
        self.quality_msg.grid(row=0, column=0, pady=30)

    def build_quality_buttons(self, formats):
        for btn in self.quality_buttons:
            btn.destroy()
        self.quality_buttons.clear()
        self.quality_msg.grid_remove()

        # Auto Quality (recommended)
        auto_btn = ctk.CTkRadioButton(
            self.quality_list_frame,
            text="🎯 Auto (Best Quality)",
            variable=self.quality_var,
            value="bestvideo+bestaudio",
            font=ctk.CTkFont(size=12, weight="bold", family=self.font_family),
        )
        auto_btn.grid(row=0, column=0, sticky="w", pady=4, padx=6)
        self.quality_buttons.append(auto_btn)

        for i, f in enumerate(formats[:25]):
            quality_text = f["quality"]
            if "video only" in quality_text:
                quality_text = quality_text.replace("video only", "🎞️ Video only")
            elif "p" in quality_text:
                quality_text = quality_text.replace("p", "p 📹")

            btn = ctk.CTkRadioButton(
                self.quality_list_frame,
                text=quality_text,
                variable=self.quality_var,
                value=f["format_id"],
                font=ctk.CTkFont(size=12, family=self.font_family),
            )
            btn.grid(row=i + 1, column=0, sticky="w", pady=3, padx=6)
            self.quality_buttons.append(btn)

        self.quality_var.set("bestvideo+bestaudio")

    def build_download_section(self):
        bottom_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        bottom_frame.grid(row=6, column=0, padx=30, pady=(14, 20), sticky="ew")
        bottom_frame.grid_columnconfigure(0, weight=1)
        bottom_frame.grid_rowconfigure(0, weight=0)
        bottom_frame.grid_rowconfigure(1, weight=0)
        bottom_frame.grid_rowconfigure(2, weight=0)

        progress_frame = ctk.CTkFrame(bottom_frame, fg_color="transparent")
        progress_frame.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        progress_frame.grid_columnconfigure(0, weight=1)

        self.progress_bar = ctk.CTkProgressBar(
            progress_frame,
            height=6,
            corner_radius=3,
            fg_color=("gray85", "gray22"),
            progress_color="#6C63FF",
        )
        self.progress_bar.grid(row=0, column=0, sticky="ew")
        self.progress_bar.set(0)

        status_frame = ctk.CTkFrame(bottom_frame, fg_color="transparent")
        status_frame.grid(row=1, column=0, sticky="ew", pady=(6, 4))
        status_frame.grid_columnconfigure(0, weight=1)
        status_frame.grid_columnconfigure(1, weight=0)

        self.status_label = ctk.CTkLabel(
            status_frame,
            text="Ready",
            font=ctk.CTkFont(size=12, family=self.font_family),
            anchor="w",
            text_color=("gray50", "gray55"),
        )
        self.status_label.grid(row=0, column=0, sticky="w")

        self.speed_label = ctk.CTkLabel(
            status_frame,
            text="",
            font=ctk.CTkFont(size=12, family=self.font_family),
            text_color=("gray50", "gray55"),
            anchor="e",
        )
        self.speed_label.grid(row=0, column=1, sticky="e")

        action_frame = ctk.CTkFrame(bottom_frame, fg_color="transparent")
        action_frame.grid(row=2, column=0, sticky="ew", pady=(8, 0))
        action_frame.grid_columnconfigure(0, weight=1)
        action_frame.grid_columnconfigure(1, weight=0)
        action_frame.grid_columnconfigure(2, weight=0)
        action_frame.grid_columnconfigure(3, weight=0)

        self.download_btn = ctk.CTkButton(
            action_frame,
            text="Download",
            height=46,
            corner_radius=12,
            font=ctk.CTkFont(size=15, weight="bold", family=self.font_family),
            fg_color="#6C63FF",
            hover_color="#5A52D5",
            command=self.start_download,
            state="disabled",
        )
        self.download_btn.grid(row=0, column=0, sticky="ew", padx=(0, 10))

        self.open_folder_btn = ctk.CTkButton(
            action_frame,
            text="📂",
            width=46,
            height=46,
            corner_radius=12,
            font=ctk.CTkFont(size=16),
            fg_color=("gray85", "gray20"),
            hover_color=("gray75", "gray30"),
            command=self.open_download_folder,
        )
        self.open_folder_btn.grid(row=0, column=1, padx=(0, 8))

        self.clear_btn = ctk.CTkButton(
            action_frame,
            text="✕",
            width=46,
            height=46,
            corner_radius=12,
            font=ctk.CTkFont(size=16),
            fg_color=("gray85", "gray20"),
            hover_color=("gray75", "gray30"),
            command=self.clear_all,
        )
        self.clear_btn.grid(row=0, column=2, padx=(0, 8))

        self.retry_btn = ctk.CTkButton(
            action_frame,
            text="↻",
            width=46,
            height=46,
            corner_radius=12,
            font=ctk.CTkFont(size=18),
            fg_color=("gray85", "gray20"),
            hover_color=("gray75", "gray30"),
            command=self.retry,
        )
        self.retry_btn.grid(row=0, column=3)

    def update_queue_status(self, current, total, message):
        """بروزرسانی وضعیت صف دانلود"""
        if total > 1:
            self.queue_label.configure(text=f"📥 {message}  •  {current}/{total}")
            self.status_label.configure(text=f"Downloading {current}/{total}...")
        else:
            self.queue_label.configure(text="")

    def get_info(self):
        url = self.url_entry.get().strip()
        if not url:
            CTkMessagebox(
                title="Error", message="Please enter a video URL!", icon="warning"
            )
            return

        # پشتیبانی از چند URL
        if "\n" in url or "," in url:
            urls = re.split(r"[\n,]+", url)
            urls = [u.strip() for u in urls if u.strip()]
            if len(urls) > 1:
                self.multiple_urls = urls
                self.is_playlist = True
                self.playlist_count = len(urls)
                self.update_info_ui(
                    {
                        "title": f"Multiple Videos ({len(urls)})",
                        "uploader": "Multiple",
                        "duration": 0,
                        "formats": [],
                        "is_playlist": True,
                        "playlist_count": len(urls),
                    },
                    url,
                )
                return

        self.get_info_btn.configure(state="disabled", text="⏳")
        self.info_label.configure(text="Fetching video info...")

        def fetch():
            info = self.downloader.get_video_info(url)
            self.window.after(0, lambda: self.update_info_ui(info, url))

        threading.Thread(target=fetch, daemon=True).start()

    def update_info_ui(self, info, url):
        self.get_info_btn.configure(state="normal", text="Fetch Info")

        if not info:
            self.info_label.configure(
                text="Error fetching info!\nPlease check the URL."
            )
            return

        self.current_info = info
        self.current_url = url

        self.is_playlist = info.get("is_playlist", False)
        self.playlist_count = info.get("playlist_count", 0)

        self.info_label.configure(text="")
        self.details_frame.grid()

        title_text = info["title"]
        if len(title_text) > 50:
            title_text = title_text[:50] + "..."

        if self.is_playlist:
            title_text = f"📁 Playlist: {title_text}"
            if self.playlist_count > 0:
                title_text += f"  •  {self.playlist_count} videos"

        self.title_label.configure(text=title_text)

        duration = self.format_duration(info["duration"])
        if self.is_playlist:
            meta_text = f"Playlist  •  {self.playlist_count} items"
        else:
            meta_text = f"Uploader: {info['uploader']}  •  Duration: {duration}  •  Formats: {len(info['formats'])}"

        self.meta_label.configure(text=meta_text)

        if not self.is_playlist and info.get("formats"):
            self.build_quality_buttons(info["formats"])
        else:
            self.build_quality_buttons(info.get("formats", []))

        self.download_btn.configure(state="normal")
        self.progress_bar.set(0)
        self.status_label.configure(text="Info fetched. Select quality and download.")
        self.speed_label.configure(text="")

        if self.is_playlist:
            CTkMessagebox(
                title="Playlist Detected",
                message=f"This is a playlist with {self.playlist_count} videos.",
                icon="info",
            )

    def start_download(self):
        if not hasattr(self, "current_url"):
            CTkMessagebox(
                title="Error", message="Please fetch video info first!", icon="warning"
            )
            return

        selected = self.quality_var.get()
        if not selected:
            CTkMessagebox(
                title="Error", message="Please select a quality!", icon="warning"
            )
            return

        is_audio = self.audio_var.get()
        download_subs = self.subs_var.get()
        is_playlist = self.playlist_var.get()
        max_items = None

        if is_playlist and self.max_items_entry.get().strip():
            try:
                max_items = int(self.max_items_entry.get().strip())
            except:
                pass

        self.download_btn.configure(state="disabled", text="⏳ Downloading")
        self.get_info_btn.configure(state="disabled")

        self.downloader.download_path = self.download_path

        # دانلود پلی‌لیست
        if is_playlist and self.is_playlist:
            self.downloader.download_playlist(
                self.current_url,
                selected,
                "Auto",
                is_audio=is_audio,
                download_subs=download_subs,
                max_items=max_items,
            )
        # دانلود چند ویدیو
        elif hasattr(self, "multiple_urls") and len(self.multiple_urls) > 1:
            self.downloader.download_multiple(
                self.multiple_urls,
                selected,
                is_audio=is_audio,
                download_subs=download_subs,
            )
        # دانلود تکی
        else:
            self.downloader.download_video(
                self.current_url,
                selected,
                "Auto",
                is_audio=is_audio,
                download_subs=download_subs,
            )

        self.status_label.configure(text="Starting download...")
        self.speed_label.configure(text="")

    def update_progress(self, percent, status_text, detail_text):
        self.window.after(0, lambda: self.progress_bar.set(percent / 100))
        self.window.after(0, lambda: self.status_label.configure(text=status_text))
        self.window.after(0, lambda: self.speed_label.configure(text=detail_text))

    def download_finished(self, message):
        self.window.after(0, lambda: self.progress_bar.set(1))
        self.window.after(0, lambda: self.status_label.configure(text=message))
        self.window.after(0, lambda: self.speed_label.configure(text="✅ Done"))
        self.window.after(
            0, lambda: self.download_btn.configure(state="normal", text="Download")
        )
        self.window.after(0, lambda: self.get_info_btn.configure(state="normal"))
        self.window.after(
            0, lambda: self.progress_bar.configure(progress_color="#2ecc71")
        )

        CTkMessagebox(
            title="Success",
            message="Download completed successfully!",
            icon="check",
            option_1="Open Folder",
            option_2="OK",
        )

    def show_error(self, error_message):
        self.window.after(
            0,
            lambda: CTkMessagebox(title="Error", message=error_message, icon="cancel"),
        )
        self.window.after(
            0, lambda: self.download_btn.configure(state="normal", text="Download")
        )
        self.window.after(0, lambda: self.get_info_btn.configure(state="normal"))
        self.window.after(
            0, lambda: self.status_label.configure(text=f"❌ {error_message[:60]}...")
        )
        self.window.after(0, lambda: self.speed_label.configure(text=""))
        self.window.after(
            0, lambda: self.progress_bar.configure(progress_color="#e74c3c")
        )

    def open_download_folder(self):
        if os.path.exists(self.download_path):
            os.startfile(self.download_path)
        else:
            CTkMessagebox(
                title="Error", message="Download folder does not exist!", icon="warning"
            )

    def clear_all(self):
        self.url_entry.delete(0, "end")
        self.info_label.configure(text="Enter a video URL to start")
        self.details_frame.grid_remove()
        self.quality_msg.grid()
        self.progress_bar.set(0)
        self.progress_bar.configure(progress_color="#6C63FF")
        self.status_label.configure(text="Ready")
        self.speed_label.configure(text="")
        self.download_btn.configure(state="disabled")
        self.current_info = None
        self.quality_var.set("")
        self.is_playlist = False
        self.multiple_urls = []
        self.queue_label.configure(text="")

        for btn in self.quality_buttons:
            btn.destroy()
        self.quality_buttons.clear()

    def retry(self):
        if hasattr(self, "current_url"):
            self.start_download()
        else:
            CTkMessagebox(
                title="Info", message="Please select a video first!", icon="info"
            )

    def format_duration(self, seconds):
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        seconds = seconds % 60
        if hours > 0:
            return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        else:
            return f"{minutes:02d}:{seconds:02d}"

    def run(self):
        self.window.mainloop()
