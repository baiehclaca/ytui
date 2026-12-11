import unittest

from yt_dlp_tui.commands import DownloadMode, build_download_command, validate_url


class DownloadCommandTests(unittest.TestCase):
    def test_audio_mode_requests_best_audio_and_mp3_conversion(self):
        command = build_download_command(
            url="https://www.youtube.com/watch?v=abc",
            mode=DownloadMode.AUDIO,
            output_dir="/tmp/downloads",
        )

        self.assertEqual(command[0], "yt-dlp")
        self.assertIn("bestaudio/best", command)
        self.assertIn("mp3", command)
        self.assertIn("/tmp/downloads/%(title)s.%(ext)s", command)

    def test_video_mode_requests_best_video_stream(self):
        command = build_download_command(
            url="https://example.com/video",
            mode=DownloadMode.VIDEO,
            output_dir=".",
        )

        self.assertIn("bestvideo", command)
        self.assertNotIn("--extract-audio", command)

    def test_video_and_audio_requests_merged_best_quality(self):
        command = build_download_command(
            url="https://example.com/video",
            mode=DownloadMode.VIDEO_AND_AUDIO,
            output_dir=".",
        )

        self.assertIn("bestvideo*+bestaudio/best", command)
        self.assertIn("--merge-output-format", command)
        self.assertIn("mkv", command)

    def test_uses_firefox_cookies_and_ejs_solver_for_youtube(self):
        command = build_download_command(
            url="https://www.youtube.com/watch?v=abc",
            mode=DownloadMode.VIDEO_AND_AUDIO,
            output_dir=".",
        )

        self.assertIn("--cookies-from-browser", command)
        self.assertIn("firefox", command)
        self.assertIn("--remote-components", command)
        self.assertIn("ejs:github", command)

    def test_does_not_read_browser_cookies_for_non_youtube_sites(self):
        command = build_download_command(
            url="https://example.com/video",
            mode=DownloadMode.AUDIO,
            output_dir=".",
        )

        self.assertNotIn("--cookies-from-browser", command)

    def test_audio_format_can_be_selected(self):
        command = build_download_command(
            url="https://example.com/video",
            mode=DownloadMode.AUDIO,
            output_dir=".",
            output_format="opus",
        )

        self.assertEqual(command[command.index("--audio-format") + 1], "opus")

    def test_video_only_format_is_remuxed_without_reencoding(self):
        command = build_download_command(
            url="https://example.com/video",
            mode=DownloadMode.VIDEO,
            output_dir=".",
            output_format="mp4",
        )

        self.assertEqual(command[command.index("--remux-video") + 1], "mp4")

    def test_merged_video_format_can_be_selected(self):
        command = build_download_command(
            url="https://example.com/video",
            mode=DownloadMode.VIDEO_AND_AUDIO,
            output_dir=".",
            output_format="webm",
        )

        self.assertEqual(command[command.index("--merge-output-format") + 1], "webm")

    def test_rejects_blank_and_non_web_urls(self):
        self.assertFalse(validate_url(""))
        self.assertFalse(validate_url("ftp://example.com/file"))
        self.assertTrue(validate_url("https://youtu.be/example"))
