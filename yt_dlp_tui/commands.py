"""Safe yt-dlp command construction."""

from __future__ import annotations

from enum import Enum
from pathlib import Path
from urllib.parse import urlparse


class DownloadMode(str, Enum):
    AUDIO = "Audio only (MP3)"
    VIDEO = "Video only"
    VIDEO_AND_AUDIO = "Video + audio (best)"


FORMAT_OPTIONS: dict[DownloadMode, tuple[str, ...]] = {
    DownloadMode.AUDIO: ("mp3", "m4a", "opus", "wav"),
    DownloadMode.VIDEO: ("mp4", "mkv", "webm"),
    DownloadMode.VIDEO_AND_AUDIO: ("mkv", "mp4", "webm"),
}


def available_formats(mode: DownloadMode) -> tuple[str, ...]:
    """Return output formats supported by the given download mode."""
    return FORMAT_OPTIONS[mode]


def validate_url(value: str) -> bool:
    """Return whether value is an HTTP(S) URL accepted by yt-dlp."""
    parsed = urlparse(value.strip())
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def is_youtube_url(url: str) -> bool:
    """Return whether a URL belongs to a YouTube host."""
    host = (urlparse(url.strip()).hostname or "").lower()
    return host == "youtu.be" or host == "youtube.com" or host.endswith(".youtube.com")


def build_download_command(
    url: str, mode: DownloadMode, output_dir: str, output_format: str | None = None
) -> list[str]:
    """Build a yt-dlp invocation with best-quality format preferences."""
    destination = str(Path(output_dir).expanduser() / "%(title)s.%(ext)s")
    command = [
        "yt-dlp",
        "--newline",
        "--no-playlist",
        "--output",
        destination,
    ]

    if is_youtube_url(url):
        command.extend(
            ["--cookies-from-browser", "firefox", "--remote-components", "ejs:github"]
        )

    selected_format = output_format or available_formats(mode)[0]
    if mode is DownloadMode.AUDIO:
        command.extend(
            ["--format", "bestaudio/best", "--extract-audio", "--audio-format", selected_format]
        )
    elif mode is DownloadMode.VIDEO:
        command.extend(["--format", "bestvideo", "--remux-video", selected_format])
    else:
        command.extend(
            ["--format", "bestvideo*+bestaudio/best", "--merge-output-format", selected_format]
        )

    command.append(url.strip())
    return command
