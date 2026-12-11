"""Curses UI and subprocess runner for yt-dlp."""

from __future__ import annotations

import curses
import subprocess
import sys
from importlib.util import find_spec
from pathlib import Path

from .commands import available_formats, DownloadMode, build_download_command, validate_url


MODES = list(DownloadMode)


def run_download(
    url: str, mode: DownloadMode, output_dir: str, output_format: str
) -> tuple[bool, str]:
    """Execute yt-dlp and return success plus the final status line."""
    Path(output_dir).expanduser().mkdir(parents=True, exist_ok=True)
    command = build_download_command(url, mode, output_dir, output_format)
    if find_spec("yt_dlp") is not None:
        command[:1] = [sys.executable, "-m", "yt_dlp"]
    process = subprocess.Popen(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    last_line = "Starting download…"
    assert process.stdout is not None
    for line in process.stdout:
        if line.strip():
            last_line = line.strip()
    return process.wait() == 0, last_line


class DownloaderApp:
    def __init__(self, screen: curses.window) -> None:
        self.screen = screen
        self.url = ""
        self.output_dir = str(Path.home() / "Downloads")
        self.mode_index = 2
        self.format_indices = {mode: 0 for mode in MODES}
        self.focus = 0
        self.status = "YouTube links use Firefox cookies automatically."

    @property
    def mode(self) -> DownloadMode:
        return MODES[self.mode_index]

    @property
    def output_format(self) -> str:
        return available_formats(self.mode)[self.format_indices[self.mode]]

    def cycle_mode(self, direction: int = 1) -> None:
        self.mode_index = (self.mode_index + direction) % len(MODES)

    def cycle_format(self, direction: int = 1) -> None:
        options = available_formats(self.mode)
        self.format_indices[self.mode] = (self.format_indices[self.mode] + direction) % len(options)

    def draw(self) -> None:
        self.screen.erase()
        height, width = self.screen.getmaxyx()
        title = " YT-DLP  •  BEST QUALITY DOWNLOADER "
        self.screen.attron(curses.A_REVERSE | curses.A_BOLD)
        self.screen.addnstr(0, max(0, (width - len(title)) // 2), title, width - 1)
        self.screen.attroff(curses.A_REVERSE | curses.A_BOLD)

        rows = [
            ("URL", self.url or "https://…", 0),
            ("MODE", self.mode.value, 1),
            ("FORMAT", self.output_format.upper(), 2),
            ("SAVE TO", self.output_dir, 3),
        ]
        for row, (label, value, index) in enumerate(rows, start=3):
            marker = "▶" if self.focus == index else " "
            style = curses.A_BOLD if self.focus == index else curses.A_NORMAL
            self.screen.attron(style)
            self.screen.addnstr(row, 3, f"{marker} {label:<8} {value}", width - 6)
            self.screen.attroff(style)

        self.screen.addnstr(9, 3, "D / SPACE  Download     ↑↓  Navigate     ←→  Change selected     Q  Quit", width - 6)
        self.screen.attron(curses.A_REVERSE)
        self.screen.addnstr(height - 2, 3, f" {self.status} ", width - 6)
        self.screen.attroff(curses.A_REVERSE)
        self.screen.refresh()

    def prompt(self, label: str, current: str) -> str:
        height, width = self.screen.getmaxyx()
        self.screen.move(height - 4, 3)
        self.screen.clrtoeol()
        self.screen.addnstr(height - 4, 3, f"{label}: ", width - 6)
        curses.echo()
        curses.curs_set(1)
        value = self.screen.getstr(height - 4, len(label) + 5, width - len(label) - 9)
        curses.noecho()
        curses.curs_set(0)
        return value.decode().strip() or current

    def handle_download(self) -> None:
        if not validate_url(self.url):
            self.status = "Please enter a valid http:// or https:// URL."
            return
        self.status = "Downloading… this can take a moment."
        self.draw()
        try:
            success, detail = run_download(self.url, self.mode, self.output_dir, self.output_format)
            self.status = ("Done: " if success else "Download failed: ") + detail
        except OSError as error:
            self.status = f"Could not start yt-dlp: {error}"

    def run(self) -> None:
        curses.curs_set(0)
        while True:
            self.draw()
            key = self.screen.getch()
            if key in (ord("q"), ord("Q")):
                return
            if key in (curses.KEY_UP, ord("k")):
                self.focus = (self.focus - 1) % 4
            elif key in (curses.KEY_DOWN, ord("j")):
                self.focus = (self.focus + 1) % 4
            elif key in (curses.KEY_LEFT, curses.KEY_RIGHT) and self.focus == 1:
                self.cycle_mode(1 if key == curses.KEY_RIGHT else -1)
            elif key in (curses.KEY_LEFT, curses.KEY_RIGHT) and self.focus == 2:
                self.cycle_format(1 if key == curses.KEY_RIGHT else -1)
            elif key in (10, 13, curses.KEY_ENTER):
                if self.focus == 0:
                    self.url = self.prompt("URL", self.url)
                elif self.focus == 1:
                    self.cycle_mode()
                elif self.focus == 2:
                    self.cycle_format()
                else:
                    self.output_dir = self.prompt("Save to", self.output_dir)
            elif key == ord("d"):
                self.handle_download()
            elif key == ord(" "):
                self.handle_download()


def main() -> None:
    curses.wrapper(lambda screen: DownloaderApp(screen).run())


if __name__ == "__main__":
    main()
