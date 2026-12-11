# ytui

A small keyboard-first interface for downloading media through `yt-dlp`.

## Install

With [uv](https://docs.astral.sh/uv/getting-started/installation/) and Git access to this repository:

```sh
uv tool install 'git+https://github.com/baiehclaca/ytui.git'
```

Run from any directory:

```sh
ytui
```

The installer includes `yt-dlp`. Install `ffmpeg` for audio extraction and
video merging or remuxing. For YouTube, install [Deno](https://docs.deno.com/runtime/getting_started/installation/)
and sign in to YouTube in Firefox.

On macOS with Homebrew, `brew install uv ffmpeg deno` installs the prerequisites.

To run from a source checkout, use `python3 main.py` with `yt-dlp` on your PATH.

## Controls

- `↑` / `↓`: move between URL, mode, format, and folder
- `←` / `→`: change the selected mode or format
- `Enter`: edit the URL or folder, or cycle the selected mode or format
- `Space` or `d`: start download
- `q`: quit

Modes use yt-dlp's best available streams:

- **Audio only:** best audio, converted to MP3
- **Video only:** best video stream, no audio
- **Video + audio:** best compatible video and audio streams, merged to MKV

Choose **Format** in the interface for final output: MP3, M4A, Opus, or WAV for
audio; MP4, MKV, or WebM for video. Video format changes remux the existing streams
without re-encoding, so quality is retained.

The default destination is `~/Downloads`.

For YouTube links, `ytui` automatically reads cookies from Firefox and enables yt-dlp's
EJS challenge solver. Sign in to YouTube and refresh the page in Firefox before downloading.
