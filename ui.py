import customtkinter as ctk
from CTkMessagebox import CTkMessagebox
import threading
import os
import re
from tkinter import filedialog
import socks
import requests

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class DownloaderUI:
    def __init__(self, downloader):
        self.downloader = downloader
        self.current_info = None
        self.current_url = None
        self.is_dark = True
        self.download_path = os.path.join(os.path.expanduser("~"), "Downloads")
        self.proxy_status = False
        self.checking_proxy = False
        self.is_playlist = False
        self.playlist_count = 0
        self.multiple_urls = []
        self.format_meta = {}
        self.current_page = "download"
        self.pages = {}

        self.BG = ("#f5f7fb", "#0b0d14")
        self.SIDEBAR = ("#ffffff", "#0e111a")
        self.CARD = ("#ffffff", "#131720")
        self.CARD_2 = ("#f0f3f9", "#181d28")
        self.BORDER = ("#dfe5f0", "#222b45")
        self.ACCENT = "#6366f1"
        self.ACCENT_HOVER = "#4f46e5"
        self.SUCCESS = "#22c55e"
        self.DANGER = "#ef4444"
        self.TEXT = ("#111827", "#e8ecf4")
        self.MUTED = ("#6b7280", "#8a93a6")
        self.INPUT_BG = ("#f8fafc", "#0b0d14")

        self.font = "Segoe UI"

        self.window = ctk.CTk()
        self.window.title("YouTube Downloader Pro")
        self.window.geometry("1220x840")
        self.window.minsize(1080, 760)
        self.window.configure(fg_color=self.BG)

        self.window.grid_columnconfigure(1, weight=1)
        self.window.grid_rowconfigure(0, weight=1)

        self.build_sidebar()
        self.build_content_area()

        self.downloader.set_callbacks(
            self.update_progress,
            self.download_finished,
            self.show_error,
            self.update_queue_status,
        )

        self.show_page("download")

    def make_card(self, parent, row, pady=(0, 8), sticky="ew"):
        card = ctk.CTkFrame(
            parent,
            fg_color=self.CARD,
            corner_radius=18,
            border_width=1,
            border_color=self.BORDER,
        )
        card.grid(row=row, column=0, padx=28, pady=pady, sticky=sticky)
        card.grid_columnconfigure(0, weight=1)
        return card

    def build_sidebar(self):
        sidebar = ctk.CTkFrame(
            self.window,
            width=240,
            corner_radius=0,
            fg_color=self.SIDEBAR,
            border_width=0,
        )
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)
        sidebar.grid_rowconfigure(3, weight=1)

        brand = ctk.CTkFrame(sidebar, fg_color="transparent")
        brand.grid(row=0, column=0, padx=22, pady=(26, 10), sticky="ew")
        brand.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            brand,
            text="YouTube",
            font=ctk.CTkFont(size=23, weight="bold", family=self.font),
            text_color=self.TEXT,
            anchor="w",
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkLabel(
            brand,
            text="Downloader Pro",
            font=ctk.CTkFont(size=23, weight="bold", family=self.font),
            text_color=self.ACCENT,
            anchor="w",
        ).grid(row=1, column=0, sticky="w")

        ctk.CTkLabel(
            brand,
            text="v3.1",
            font=ctk.CTkFont(size=10, weight="bold", family=self.font),
            text_color=self.MUTED,
            anchor="w",
        ).grid(row=2, column=0, sticky="w", pady=(4, 0))

        nav = ctk.CTkFrame(sidebar, fg_color="transparent")
        nav.grid(row=1, column=0, padx=14, pady=(18, 0), sticky="ew")
        nav.grid_columnconfigure(0, weight=1)

        self.nav_download = ctk.CTkButton(
            nav,
            text="Download",
            height=44,
            corner_radius=12,
            font=ctk.CTkFont(size=13, weight="bold", family=self.font),
            fg_color=self.ACCENT,
            hover_color=self.ACCENT_HOVER,
            text_color="#ffffff",
            anchor="w",
            command=lambda: self.show_page("download"),
        )
        self.nav_download.grid(row=0, column=0, sticky="ew", pady=4)

        self.nav_settings = ctk.CTkButton(
            nav,
            text="Settings",
            height=44,
            corner_radius=12,
            font=ctk.CTkFont(size=13, weight="bold", family=self.font),
            fg_color="transparent",
            hover_color=self.CARD_2,
            text_color=self.MUTED,
            anchor="w",
            command=lambda: self.show_page("settings"),
        )
        self.nav_settings.grid(row=1, column=0, sticky="ew", pady=4)

        spacer = ctk.CTkFrame(sidebar, fg_color="transparent")
        spacer.grid(row=3, column=0, sticky="nsew")

        theme_row = ctk.CTkFrame(sidebar, fg_color="transparent")
        theme_row.grid(row=4, column=0, padx=18, pady=(0, 22), sticky="ew")
        theme_row.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            theme_row,
            text="Theme",
            font=ctk.CTkFont(size=12, family=self.font),
            text_color=self.MUTED,
            anchor="w",
        ).grid(row=0, column=0, sticky="w")

        self.theme_btn = ctk.CTkButton(
            theme_row,
            text="Dark",
            width=72,
            height=32,
            corner_radius=9,
            font=ctk.CTkFont(size=11, weight="bold", family=self.font),
            fg_color=self.CARD_2,
            hover_color=self.BORDER,
            text_color=self.TEXT,
            command=self.toggle_theme,
        )
        self.theme_btn.grid(row=0, column=1, sticky="e")

    def build_content_area(self):
        self.content = ctk.CTkFrame(self.window, fg_color=self.BG, corner_radius=0)
        self.content.grid(row=0, column=1, sticky="nsew")
        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(0, weight=1)

        self.pages["download"] = self.build_download_page()
        self.pages["settings"] = self.build_settings_page()

    def build_page_header(self, parent, title, subtitle):
        header = ctk.CTkFrame(parent, fg_color="transparent")
        header.grid(row=0, column=0, padx=28, pady=(24, 8), sticky="ew")
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text=title,
            font=ctk.CTkFont(size=24, weight="bold", family=self.font),
            text_color=self.TEXT,
            anchor="w",
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkLabel(
            header,
            text=subtitle,
            font=ctk.CTkFont(size=12, family=self.font),
            text_color=self.MUTED,
            anchor="w",
        ).grid(row=1, column=0, sticky="w", pady=(4, 0))

    def build_download_page(self):
        page = ctk.CTkFrame(self.content, fg_color="transparent")
        page.grid_columnconfigure(0, weight=1)
        page.grid_rowconfigure(3, weight=1)

        self.build_page_header(
            page,
            "Download videos",
            "Paste a YouTube link, choose quality, and download with audio.",
        )
        self.build_url_card(page)
        self.build_options_card(page)
        self.build_content_card(page)
        self.build_bottom_card(page)

        return page

    def build_url_card(self, parent):
        card = self.make_card(parent, 1, pady=(0, 8))
        card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            card,
            text="Video URL",
            font=ctk.CTkFont(size=11, weight="bold", family=self.font),
            text_color=self.MUTED,
            anchor="w",
        ).grid(row=0, column=0, padx=18, pady=(14, 6), sticky="w")

        row = ctk.CTkFrame(card, fg_color="transparent")
        row.grid(row=1, column=0, padx=18, pady=(0, 16), sticky="ew")
        row.grid_columnconfigure(0, weight=1)

        self.url_entry = ctk.CTkEntry(
            row,
            placeholder_text="https://www.youtube.com/watch?v=...",
            height=44,
            font=ctk.CTkFont(size=13, family=self.font),
            corner_radius=10,
            border_width=1,
            border_color=self.BORDER,
            fg_color=self.INPUT_BG,
            text_color=self.TEXT,
        )
        self.url_entry.grid(row=0, column=0, sticky="ew", padx=(0, 8))

        ctk.CTkButton(
            row,
            text="Paste",
            width=64,
            height=44,
            corner_radius=10,
            font=ctk.CTkFont(size=12, weight="bold", family=self.font),
            fg_color=self.CARD_2,
            hover_color=self.BORDER,
            text_color=self.TEXT,
            command=self.paste_from_clipboard,
        ).grid(row=0, column=1, padx=(0, 8))

        self.get_info_btn = ctk.CTkButton(
            row,
            text="Fetch Info",
            width=108,
            height=44,
            corner_radius=10,
            font=ctk.CTkFont(size=13, weight="bold", family=self.font),
            fg_color=self.ACCENT,
            hover_color=self.ACCENT_HOVER,
            text_color="#ffffff",
            command=self.get_info,
        )
        self.get_info_btn.grid(row=0, column=2)

        ctk.CTkLabel(
            card,
            text="Single video, playlist, or multiple URLs separated by comma or new line.",
            font=ctk.CTkFont(size=10, family=self.font),
            text_color=self.MUTED,
            anchor="w",
        ).grid(row=2, column=0, padx=18, pady=(0, 12), sticky="w")

    def build_options_card(self, parent):
        card = self.make_card(parent, 2, pady=8)

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.grid(row=0, column=0, padx=18, pady=14, sticky="ew")
        inner.grid_columnconfigure(0, weight=1)
        inner.grid_columnconfigure(1, weight=1)
        inner.grid_columnconfigure(2, weight=1)
        inner.grid_columnconfigure(3, weight=1)

        self.auto_quality_var = ctk.BooleanVar(value=True)
        self.subs_var = ctk.BooleanVar(value=False)
        self.audio_var = ctk.BooleanVar(value=False)
        self.playlist_var = ctk.BooleanVar(value=False)

        ctk.CTkCheckBox(
            inner,
            text="Auto Quality",
            variable=self.auto_quality_var,
            font=ctk.CTkFont(size=12, family=self.font),
            text_color=self.TEXT,
            fg_color=self.ACCENT,
            hover_color=self.ACCENT_HOVER,
        ).grid(row=0, column=0, sticky="w", padx=6)

        self.subs_check = ctk.CTkCheckBox(
            inner,
            text="Subtitles",
            variable=self.subs_var,
            font=ctk.CTkFont(size=12, family=self.font),
            text_color=self.TEXT,
            fg_color=self.ACCENT,
            hover_color=self.ACCENT_HOVER,
        )
        self.subs_check.grid(row=0, column=1, sticky="w", padx=6)

        ctk.CTkCheckBox(
            inner,
            text="MP3 Audio",
            variable=self.audio_var,
            font=ctk.CTkFont(size=12, family=self.font),
            text_color=self.TEXT,
            fg_color=self.ACCENT,
            hover_color=self.ACCENT_HOVER,
            command=self.toggle_audio_mode,
        ).grid(row=0, column=2, sticky="w", padx=6)

        ctk.CTkCheckBox(
            inner,
            text="Playlist",
            variable=self.playlist_var,
            font=ctk.CTkFont(size=12, family=self.font),
            text_color=self.TEXT,
            fg_color=self.ACCENT,
            hover_color=self.ACCENT_HOVER,
            command=self.toggle_playlist_mode,
        ).grid(row=0, column=3, sticky="w", padx=6)

        row2 = ctk.CTkFrame(inner, fg_color="transparent")
        row2.grid(row=1, column=0, columnspan=4, sticky="ew", pady=(10, 0))
        row2.grid_columnconfigure(0, weight=0)
        row2.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            row2,
            text="Max items",
            font=ctk.CTkFont(size=11, family=self.font),
            text_color=self.MUTED,
        ).grid(row=0, column=0, sticky="w")

        self.max_items_entry = ctk.CTkEntry(
            row2,
            placeholder_text="All",
            width=80,
            height=30,
            font=ctk.CTkFont(size=12, family=self.font),
            corner_radius=8,
            border_width=1,
            border_color=self.BORDER,
            fg_color=self.INPUT_BG,
            text_color=self.TEXT,
            state="disabled",
        )
        self.max_items_entry.grid(row=0, column=1, sticky="w", padx=(10, 0))

    def build_content_card(self, parent):
        card = self.make_card(parent, 3, pady=8, sticky="nsew")
        card.grid_columnconfigure(0, weight=2)
        card.grid_columnconfigure(1, weight=1)
        card.grid_rowconfigure(0, weight=1)

        info = ctk.CTkFrame(card, fg_color="transparent")
        info.grid(row=0, column=0, padx=20, pady=18, sticky="nsew")
        info.grid_columnconfigure(0, weight=1)
        info.grid_rowconfigure(1, weight=1)

        self.info_label = ctk.CTkLabel(
            info,
            text="Paste a URL and fetch info",
            font=ctk.CTkFont(size=14, family=self.font),
            text_color=self.MUTED,
        )
        self.info_label.grid(row=0, column=0, pady=(10, 0), sticky="n")

        self.details_frame = ctk.CTkFrame(
            info,
            fg_color=self.CARD_2,
            corner_radius=12,
        )
        self.details_frame.grid(row=1, column=0, sticky="nsew", pady=(12, 0))
        self.details_frame.grid_columnconfigure(0, weight=1)
        self.details_frame.grid_rowconfigure(2, weight=1)

        self.title_label = ctk.CTkLabel(
            self.details_frame,
            text="",
            font=ctk.CTkFont(size=14, weight="bold", family=self.font),
            text_color=self.TEXT,
            wraplength=430,
            justify="left",
        )
        self.title_label.grid(row=0, column=0, padx=14, pady=(12, 4), sticky="w")

        self.meta_label = ctk.CTkLabel(
            self.details_frame,
            text="",
            font=ctk.CTkFont(size=11, family=self.font),
            text_color=self.MUTED,
            justify="left",
        )
        self.meta_label.grid(row=1, column=0, padx=14, pady=(0, 10), sticky="w")

        self.queue_frame = ctk.CTkFrame(self.details_frame, fg_color="transparent")
        self.queue_frame.grid(row=2, column=0, padx=14, pady=(0, 12), sticky="ew")
        self.queue_frame.grid_columnconfigure(0, weight=1)

        self.queue_label = ctk.CTkLabel(
            self.queue_frame,
            text="",
            font=ctk.CTkFont(size=11, family=self.font),
            text_color=self.MUTED,
        )
        self.queue_label.grid(row=0, column=0, sticky="w")

        self.details_frame.grid_remove()

        quality = ctk.CTkFrame(card, fg_color="transparent")
        quality.grid(row=0, column=1, padx=(10, 20), pady=18, sticky="nsew")
        quality.grid_columnconfigure(0, weight=1)
        quality.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            quality,
            text="Quality",
            font=ctk.CTkFont(size=12, weight="bold", family=self.font),
            text_color=self.TEXT,
            anchor="w",
        ).grid(row=0, column=0, sticky="w", pady=(0, 8))

        self.quality_list_frame = ctk.CTkScrollableFrame(
            quality,
            fg_color=self.CARD_2,
            corner_radius=12,
            height=180,
        )
        self.quality_list_frame.grid(row=1, column=0, sticky="nsew")
        self.quality_list_frame.grid_columnconfigure(0, weight=1)

        self.quality_var = ctk.StringVar(value="")
        self.quality_buttons = []

        self.quality_msg = ctk.CTkLabel(
            self.quality_list_frame,
            text="Waiting for info",
            font=ctk.CTkFont(size=12, family=self.font),
            text_color=self.MUTED,
        )
        self.quality_msg.grid(row=0, column=0, pady=30)

    def build_bottom_card(self, parent):
        card = self.make_card(parent, 4, pady=(8, 24))

        self.progress_bar = ctk.CTkProgressBar(
            card,
            height=5,
            corner_radius=2,
            fg_color=self.CARD_2,
            progress_color=self.ACCENT,
        )
        self.progress_bar.grid(row=0, column=0, padx=18, pady=(16, 8), sticky="ew")
        self.progress_bar.set(0)

        status = ctk.CTkFrame(card, fg_color="transparent")
        status.grid(row=1, column=0, padx=18, pady=(0, 10), sticky="ew")
        status.grid_columnconfigure(0, weight=1)

        self.status_label = ctk.CTkLabel(
            status,
            text="Ready",
            font=ctk.CTkFont(size=11, family=self.font),
            text_color=self.MUTED,
            anchor="w",
        )
        self.status_label.grid(row=0, column=0, sticky="w")

        self.speed_label = ctk.CTkLabel(
            status,
            text="",
            font=ctk.CTkFont(size=11, family=self.font),
            text_color=self.MUTED,
            anchor="e",
        )
        self.speed_label.grid(row=0, column=1, sticky="e")

        actions = ctk.CTkFrame(card, fg_color="transparent")
        actions.grid(row=2, column=0, padx=18, pady=(0, 16), sticky="ew")
        actions.grid_columnconfigure(0, weight=1)

        self.download_btn = ctk.CTkButton(
            actions,
            text="Download",
            height=44,
            corner_radius=10,
            font=ctk.CTkFont(size=14, weight="bold", family=self.font),
            fg_color=self.ACCENT,
            hover_color=self.ACCENT_HOVER,
            text_color="#ffffff",
            command=self.start_download,
            state="disabled",
        )
        self.download_btn.grid(row=0, column=0, sticky="ew", padx=(0, 8))

        ctk.CTkButton(
            actions,
            text="Folder",
            width=72,
            height=44,
            corner_radius=10,
            font=ctk.CTkFont(size=11, weight="bold", family=self.font),
            fg_color=self.CARD_2,
            hover_color=self.BORDER,
            text_color=self.TEXT,
            command=self.open_download_folder,
        ).grid(row=0, column=1, padx=(0, 6))

        ctk.CTkButton(
            actions,
            text="Clear",
            width=64,
            height=44,
            corner_radius=10,
            font=ctk.CTkFont(size=11, weight="bold", family=self.font),
            fg_color=self.CARD_2,
            hover_color=self.BORDER,
            text_color=self.TEXT,
            command=self.clear_all,
        ).grid(row=0, column=2, padx=(0, 6))

        ctk.CTkButton(
            actions,
            text="Retry",
            width=64,
            height=44,
            corner_radius=10,
            font=ctk.CTkFont(size=11, weight="bold", family=self.font),
            fg_color=self.CARD_2,
            hover_color=self.BORDER,
            text_color=self.TEXT,
            command=self.retry,
        ).grid(row=0, column=3)

    def build_settings_page(self):
        page = ctk.CTkFrame(self.content, fg_color="transparent")
        page.grid_columnconfigure(0, weight=1)

        self.build_page_header(
            page,
            "Settings",
            "Proxy, save location, and app information.",
        )

        proxy_card = self.make_card(page, 1, pady=(0, 8))

        ctk.CTkLabel(
            proxy_card,
            text="Proxy",
            font=ctk.CTkFont(size=12, weight="bold", family=self.font),
            text_color=self.TEXT,
            anchor="w",
        ).grid(row=0, column=0, padx=18, pady=(14, 8), sticky="w")

        proxy_row = ctk.CTkFrame(proxy_card, fg_color="transparent")
        proxy_row.grid(row=1, column=0, padx=18, pady=(0, 14), sticky="ew")
        proxy_row.grid_columnconfigure(0, weight=1)

        self.proxy_entry = ctk.CTkEntry(
            proxy_row,
            placeholder_text="socks5://127.0.0.1:1080",
            height=38,
            font=ctk.CTkFont(size=12, family=self.font),
            corner_radius=10,
            border_width=1,
            border_color=self.BORDER,
            fg_color=self.INPUT_BG,
            text_color=self.TEXT,
        )
        self.proxy_entry.grid(row=0, column=0, sticky="ew", padx=(0, 8))

        if self.downloader.proxy:
            self.proxy_entry.insert(0, self.downloader.proxy)

        self.proxy_status_label = ctk.CTkLabel(
            proxy_row,
            text="Off",
            width=54,
            font=ctk.CTkFont(size=11, family=self.font),
            text_color=self.MUTED,
        )
        self.proxy_status_label.grid(row=0, column=1, padx=(0, 8))

        ctk.CTkButton(
            proxy_row,
            text="Test",
            width=64,
            height=38,
            corner_radius=10,
            font=ctk.CTkFont(size=11, weight="bold", family=self.font),
            fg_color=self.CARD_2,
            hover_color=self.BORDER,
            text_color=self.TEXT,
            command=self.check_proxy,
        ).grid(row=0, column=2, padx=(0, 6))

        ctk.CTkButton(
            proxy_row,
            text="Apply",
            width=68,
            height=38,
            corner_radius=10,
            font=ctk.CTkFont(size=11, weight="bold", family=self.font),
            fg_color=self.ACCENT,
            hover_color=self.ACCENT_HOVER,
            text_color="#ffffff",
            command=self.apply_proxy,
        ).grid(row=0, column=3)

        folder_card = self.make_card(page, 2, pady=8)

        ctk.CTkLabel(
            folder_card,
            text="Save Location",
            font=ctk.CTkFont(size=12, weight="bold", family=self.font),
            text_color=self.TEXT,
            anchor="w",
        ).grid(row=0, column=0, padx=18, pady=(14, 8), sticky="w")

        folder_row = ctk.CTkFrame(folder_card, fg_color="transparent")
        folder_row.grid(row=1, column=0, padx=18, pady=(0, 14), sticky="ew")
        folder_row.grid_columnconfigure(0, weight=1)

        self.folder_entry = ctk.CTkEntry(
            folder_row,
            height=38,
            font=ctk.CTkFont(size=12, family=self.font),
            corner_radius=10,
            border_width=1,
            border_color=self.BORDER,
            fg_color=self.INPUT_BG,
            text_color=self.TEXT,
        )
        self.folder_entry.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self.folder_entry.insert(0, self.download_path)
        self.folder_entry.configure(state="readonly")

        ctk.CTkButton(
            folder_row,
            text="Browse",
            width=76,
            height=38,
            corner_radius=10,
            font=ctk.CTkFont(size=11, weight="bold", family=self.font),
            fg_color=self.ACCENT,
            hover_color=self.ACCENT_HOVER,
            text_color="#ffffff",
            command=self.choose_folder,
        ).grid(row=0, column=1)

        about_card = self.make_card(page, 3, pady=8)

        ctk.CTkLabel(
            about_card,
            text="About",
            font=ctk.CTkFont(size=12, weight="bold", family=self.font),
            text_color=self.TEXT,
            anchor="w",
        ).grid(row=0, column=0, padx=18, pady=(14, 6), sticky="w")

        ctk.CTkLabel(
            about_card,
            text="YouTube Downloader Pro v3.1. FFmpeg is required for audio merging and MP3 conversion.",
            font=ctk.CTkFont(size=11, family=self.font),
            text_color=self.MUTED,
            wraplength=720,
            justify="left",
            anchor="w",
        ).grid(row=1, column=0, padx=18, pady=(0, 14), sticky="w")

        return page

    def show_page(self, name):
        self.current_page = name

        for key, page in self.pages.items():
            if key == name:
                page.grid(row=0, column=0, sticky="nsew")
            else:
                page.grid_remove()

        if name == "download":
            self.nav_download.configure(fg_color=self.ACCENT, text_color="#ffffff")
            self.nav_settings.configure(fg_color="transparent", text_color=self.MUTED)
        else:
            self.nav_download.configure(fg_color="transparent", text_color=self.MUTED)
            self.nav_settings.configure(fg_color=self.ACCENT, text_color="#ffffff")

    def paste_from_clipboard(self):
        try:
            text = self.window.clipboard_get()
            if text:
                self.url_entry.delete(0, "end")
                self.url_entry.insert(0, text)
        except Exception:
            CTkMessagebox(title="Error", message="Clipboard is empty", icon="warning")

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

    def check_proxy(self):
        proxy_text = self.proxy_entry.get().strip()
        if not proxy_text:
            CTkMessagebox(title="Error", message="Enter proxy address", icon="warning")
            return
        if self.checking_proxy:
            return

        self.checking_proxy = True
        self.proxy_status_label.configure(text="Testing", text_color=self.MUTED)

        def worker():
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
                except Exception:
                    status = self.test_proxy_socket(proxy_text)
                self.window.after(0, lambda: self.update_proxy_status(status))
            except Exception:
                self.window.after(0, lambda: self.update_proxy_status(False))
            finally:
                self.checking_proxy = False

        threading.Thread(target=worker, daemon=True).start()

    def test_proxy_socket(self, proxy_text):
        try:
            match = re.search(r"://([^:/]+)(?::(\d+))?", proxy_text)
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
            self.proxy_status_label.configure(text="Online", text_color=self.SUCCESS)
            self.proxy_status = True
        else:
            self.proxy_status_label.configure(text="Offline", text_color=self.DANGER)
            self.proxy_status = False

    def apply_proxy(self):
        proxy_text = self.proxy_entry.get().strip()
        if proxy_text:
            self.downloader.proxy = proxy_text
            self.check_proxy()
        else:
            self.downloader.proxy = None
            self.proxy_status_label.configure(text="Off", text_color=self.MUTED)
            self.proxy_status = False
            CTkMessagebox(title="Info", message="Proxy disabled", icon="info")

    def choose_folder(self):
        folder = filedialog.askdirectory(
            title="Select folder", initialdir=self.download_path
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
        self.theme_btn.configure(text="Dark" if self.is_dark else "Light")

    def build_quality_buttons(self, formats):
        for btn in self.quality_buttons:
            btn.destroy()
        self.quality_buttons.clear()
        self.format_meta.clear()
        self.quality_msg.grid_remove()

        auto_btn = ctk.CTkRadioButton(
            self.quality_list_frame,
            text="Auto (Best Quality)",
            variable=self.quality_var,
            value="bestvideo+bestaudio",
            font=ctk.CTkFont(size=12, weight="bold", family=self.font),
            text_color=self.TEXT,
            fg_color=self.ACCENT,
            hover_color=self.ACCENT_HOVER,
        )
        auto_btn.grid(row=0, column=0, sticky="w", pady=5, padx=8)
        self.quality_buttons.append(auto_btn)
        self.format_meta["bestvideo+bestaudio"] = "auto"

        row_index = 1
        for f in formats[:30]:
            fid = str(f.get("format_id", ""))
            if not fid:
                continue
            quality_text = str(f.get("quality", fid))
            self.format_meta[fid] = quality_text
            display = quality_text
            if "video only" in quality_text.lower():
                display = f"{quality_text} (audio added)"
            btn = ctk.CTkRadioButton(
                self.quality_list_frame,
                text=display,
                variable=self.quality_var,
                value=fid,
                font=ctk.CTkFont(size=12, family=self.font),
                text_color=self.TEXT,
                fg_color=self.ACCENT,
                hover_color=self.ACCENT_HOVER,
            )
            btn.grid(row=row_index, column=0, sticky="w", pady=4, padx=8)
            self.quality_buttons.append(btn)
            row_index += 1

        self.quality_var.set("bestvideo+bestaudio")

    def get_info(self):
        url = self.url_entry.get().strip()
        if not url:
            CTkMessagebox(title="Error", message="Enter a URL", icon="warning")
            return

        if "\n" in url or "," in url:
            urls = [u.strip() for u in re.split(r"[\n,]+", url) if u.strip()]
            if len(urls) > 1:
                self.multiple_urls = urls
                self.is_playlist = False
                self.playlist_count = len(urls)
                self.update_info_ui(
                    {
                        "title": f"Multiple Videos ({len(urls)})",
                        "uploader": "Multiple",
                        "duration": 0,
                        "formats": [],
                        "is_playlist": False,
                        "playlist_count": len(urls),
                    },
                    url,
                )
                return

        self.multiple_urls = []
        self.get_info_btn.configure(state="disabled", text="Fetching")
        self.info_label.configure(text="Fetching video info...")

        def worker():
            info = self.downloader.get_video_info(url)
            self.window.after(0, lambda: self.update_info_ui(info, url))

        threading.Thread(target=worker, daemon=True).start()

    def update_info_ui(self, info, url):
        self.get_info_btn.configure(state="normal", text="Fetch Info")
        if not info:
            self.info_label.configure(text="Failed to fetch info")
            return

        self.current_info = info
        self.current_url = url
        self.is_playlist = bool(info.get("is_playlist", False))
        self.playlist_count = info.get("playlist_count", 0)

        self.info_label.configure(text="")
        self.details_frame.grid()

        title_text = info.get("title", "Untitled")
        if len(title_text) > 55:
            title_text = title_text[:55] + "..."

        if self.multiple_urls:
            title_text = f"Multiple Videos ({len(self.multiple_urls)})"
        elif self.is_playlist:
            title_text = f"Playlist: {title_text}"
            if self.playlist_count:
                title_text += f"  ({self.playlist_count} videos)"

        self.title_label.configure(text=title_text)

        if self.multiple_urls:
            meta_text = f"Batch  |  {len(self.multiple_urls)} items"
        elif self.is_playlist:
            meta_text = f"Playlist  |  {self.playlist_count} items"
        else:
            duration = self.format_duration(info.get("duration", 0))
            meta_text = f"Uploader: {info.get('uploader', 'Unknown')}  |  Duration: {duration}  |  Formats: {len(info.get('formats', []))}"

        self.meta_label.configure(text=meta_text)

        formats = info.get("formats", []) if not self.is_playlist else []
        self.build_quality_buttons(formats)

        self.download_btn.configure(state="normal")
        self.progress_bar.set(0)
        self.progress_bar.configure(progress_color=self.ACCENT)
        self.status_label.configure(text="Ready to download")
        self.speed_label.configure(text="")

    def resolve_format(self, selected):
        if not selected or selected == "bestvideo+bestaudio":
            return "bestvideo+bestaudio/best"
        if "+" in selected:
            return selected
        meta = self.format_meta.get(selected, "")
        if "video only" in meta.lower():
            return f"{selected}+bestaudio[ext=m4a]/best"
        return selected

    def start_download(self):
        if not self.current_url:
            CTkMessagebox(title="Error", message="Fetch info first", icon="warning")
            return

        selected = self.quality_var.get()
        if not selected:
            CTkMessagebox(title="Error", message="Select a quality", icon="warning")
            return

        selected = self.resolve_format(selected)

        is_audio = self.audio_var.get()
        download_subs = self.subs_var.get()
        is_playlist = self.playlist_var.get()
        max_items = None

        if is_playlist and self.max_items_entry.get().strip():
            try:
                max_items = int(self.max_items_entry.get().strip())
            except Exception:
                pass

        self.download_btn.configure(state="disabled", text="Downloading")
        self.get_info_btn.configure(state="disabled")
        self.downloader.download_path = self.download_path

        if self.multiple_urls and len(self.multiple_urls) > 1:
            self.downloader.download_multiple(
                self.multiple_urls,
                selected,
                is_audio=is_audio,
                download_subs=download_subs,
            )
        elif is_playlist and self.is_playlist:
            self.downloader.download_playlist(
                self.current_url,
                selected,
                "Auto",
                is_audio=is_audio,
                download_subs=download_subs,
                max_items=max_items,
            )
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
        value = max(0, min(100, percent)) / 100
        self.window.after(0, lambda: self.progress_bar.set(value))
        self.window.after(0, lambda: self.status_label.configure(text=status_text))
        self.window.after(0, lambda: self.speed_label.configure(text=detail_text))

    def update_queue_status(self, current, total, message):
        if total > 1:
            self.queue_label.configure(text=f"{message}  |  {current}/{total}")
            self.status_label.configure(text=f"Downloading {current}/{total}...")
        else:
            self.queue_label.configure(text="")

    def download_finished(self, message):
        self.window.after(0, lambda: self.progress_bar.set(1))
        self.window.after(0, lambda: self.status_label.configure(text=message))
        self.window.after(0, lambda: self.speed_label.configure(text="Done"))
        self.window.after(
            0, lambda: self.download_btn.configure(state="normal", text="Download")
        )
        self.window.after(0, lambda: self.get_info_btn.configure(state="normal"))
        self.window.after(
            0, lambda: self.progress_bar.configure(progress_color=self.SUCCESS)
        )
        CTkMessagebox(title="Success", message=message, icon="check")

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
            0, lambda: self.status_label.configure(text=f"Error: {error_message[:60]}")
        )
        self.window.after(0, lambda: self.speed_label.configure(text=""))
        self.window.after(
            0, lambda: self.progress_bar.configure(progress_color=self.DANGER)
        )

    def open_download_folder(self):
        if os.path.exists(self.download_path):
            os.startfile(self.download_path)
        else:
            CTkMessagebox(title="Error", message="Folder not found", icon="warning")

    def clear_all(self):
        self.url_entry.delete(0, "end")
        self.info_label.configure(text="Paste a URL and fetch info")
        self.details_frame.grid_remove()
        self.quality_msg.grid()
        self.progress_bar.set(0)
        self.progress_bar.configure(progress_color=self.ACCENT)
        self.status_label.configure(text="Ready")
        self.speed_label.configure(text="")
        self.download_btn.configure(state="disabled", text="Download")
        self.get_info_btn.configure(state="normal", text="Fetch Info")
        self.current_info = None
        self.current_url = None
        self.quality_var.set("")
        self.is_playlist = False
        self.multiple_urls = []
        self.queue_label.configure(text="")
        self.format_meta.clear()
        for btn in self.quality_buttons:
            btn.destroy()
        self.quality_buttons.clear()

    def retry(self):
        if self.current_url:
            self.start_download()
        else:
            CTkMessagebox(title="Info", message="No video selected", icon="info")

    def format_duration(self, seconds):
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        seconds = seconds % 60
        if hours > 0:
            return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        return f"{minutes:02d}:{seconds:02d}"

    def run(self):
        self.window.mainloop()
