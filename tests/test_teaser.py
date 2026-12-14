"""Run with python3 -m unittest discover -s tests. Requires ffmpeg and ffprobe."""
import array
from contextlib import contextmanager
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/atai-promo/scripts"))
import teaser


def ff(*args):
    return subprocess.check_output(["ffmpeg", "-v", "error", "-nostdin", *map(str, args)])


class TeaserTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.directory = Path(tmp.name)
        self.out = self.directory / "out.mp4"

    def test_preserve_offset_mkv_and_last_frame(self):
        source = self.directory / "delay.mkv"
        ff("-f", "lavfi", "-i", "color=blue:size=180x320:rate=30:duration=9",
           "-itsoffset", "1", "-f", "lavfi", "-i", "sine=frequency=440:duration=8",
           "-c:v", "libx264", "-c:a", "pcm_s16le", source)
        subprocess.run([sys.executable, teaser.__file__, source, ROOT / "assets/cards/phone.png",
                        self.out, "--seconds", "7", "--start", "0.25"], check=True)
        video, sound = teaser.probe(self.out)
        self.assertAlmostEqual(float(video["duration"]), 10, places=2)
        self.assertAlmostEqual(float(sound["duration"]), 10, places=2)
        audio = array.array("h", ff("-i", self.out, "-t", 2, "-ac", 1, "-ar", 8000,
                                    "-f", "s16le", "-"))
        onset = next(i for i, v in enumerate(audio) if abs(v) > 200)
        self.assertAlmostEqual(onset / 8000, .75, delta=.04)
        frame = ff("-ss", 9.95, "-i", self.out, "-frames:v", 1, "-vf", "scale=90:160",
                   "-pix_fmt", "gray", "-f", "rawvideo", "-")
        self.assertGreater(max(frame), 170)

    def test_no_partial_or_overwritten_file(self):
        with patch.object(teaser.shutil, "copyfileobj", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                teaser.save(Path(__file__), self.out)
        self.assertFalse(self.out.exists())
        original = Path.open

        @contextmanager
        def fail_close(path, mode):
            with original(path, mode) as stream:
                yield stream
            raise OSError("close failed")

        with patch.object(Path, "open", lambda p, m: fail_close(p, m) if m == "xb" else original(p, m)):
            with self.assertRaises(OSError):
                teaser.save(Path(__file__), self.out)
        self.assertFalse(self.out.exists())
        self.out.write_bytes(b"original")
        with self.assertRaises(FileExistsError):
            teaser.save(Path(__file__), self.out)
        self.assertEqual(self.out.read_bytes(), b"original")

    def test_skip_artwork_and_accept_small_rate_differences(self):
        art = {"codec_type": "video", "disposition": {"attached_pic": 1}}
        video = dict(codec_type="video", index=2, width=180, height=320,
                     avg_frame_rate="18000/601", r_frame_rate="30/1")
        with patch.object(subprocess, "check_output", return_value=json.dumps({"streams": [art, video]})):
            selected, _ = teaser.probe(self.out)
        self.assertEqual(selected["index"], 2)
        self.assertEqual(teaser.frame_rate(selected), 30)

    def test_upper_limit_and_short_input(self):
        source = ROOT / "examples/the-algorithm.mp4"
        command = [sys.executable, teaser.__file__, str(source), str(ROOT / "assets/cards/phone.png"),
                   str(self.out), "--seconds", "17"]
        subprocess.run(command, check=True)
        video, audio = teaser.probe(self.out)
        self.assertAlmostEqual(float(video["duration"]), 20, places=2)
        self.assertAlmostEqual(float(audio["duration"]), 20, delta=.024)
        self.out.unlink()
        result = subprocess.run(command + ["--start", "2"], capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.out.exists())
