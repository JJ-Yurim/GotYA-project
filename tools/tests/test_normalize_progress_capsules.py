from pathlib import Path
import re
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from PIL import Image, ImageDraw

from tools.normalize_progress_capsules import (
    alpha_bbox,
    normalize_directory,
    normalize_image,
)


class NormalizeProgressCapsulesTests(TestCase):
    def test_normalize_image_sets_visible_height_and_bottom_alignment(self):
        source = Image.new("RGBA", (1254, 1254), (0, 0, 0, 0))
        ImageDraw.Draw(source).rectangle((300, 200, 900, 900), fill=(40, 120, 220, 255))

        result = normalize_image(source)
        bbox = alpha_bbox(result)

        self.assertEqual(result.size, (1254, 1254))
        self.assertEqual(result.mode, "RGBA")
        self.assertEqual(bbox[2] - bbox[0], 1000)
        self.assertEqual(bbox[3] - bbox[1], 1080)
        self.assertEqual(bbox[3], 1170)
        self.assertEqual(result.getpixel((0, 0))[3], 0)

    def test_active_progress_capsule_does_not_change_image_scale(self):
        stylesheet = (
            Path(__file__).resolve().parents[2]
            / "frontend"
            / "src"
            / "assets"
            / "taste-test.css"
        ).read_text(encoding="utf-8")
        active_rule = re.search(
            r"\.question-step\.active img\s*\{(?P<body>[^}]*)\}",
            stylesheet,
        )

        self.assertIsNotNone(active_rule)
        self.assertNotIn("scale(", active_rule.group("body"))

    def test_normalize_directory_uses_closed_six_as_closed_thirteen_source(self):
        with TemporaryDirectory() as directory:
            folder = Path(directory)
            for index in range(1, 14):
                image = Image.new("RGBA", (1254, 1254), (0, 0, 0, 0))
                color = (30, 100, 220, 255) if index == 6 else (220, 80, 80, 255)
                ImageDraw.Draw(image).ellipse((300, 200, 900, 900), fill=color)
                image.save(folder / f"closed-{index}.png")

            normalize_directory(folder)

            closed_six = Image.open(folder / "closed-6.png").convert("RGBA")
            closed_thirteen = Image.open(folder / "closed-13.png").convert("RGBA")
            self.assertEqual(closed_six.tobytes(), closed_thirteen.tobytes())

    def test_normalize_directory_falls_back_when_atomic_replace_is_denied(self):
        with TemporaryDirectory() as directory:
            folder = Path(directory)
            for index in range(1, 14):
                image = Image.new("RGBA", (1254, 1254), (0, 0, 0, 0))
                ImageDraw.Draw(image).ellipse((300, 200, 900, 900), fill=(30, 100, 220, 255))
                image.save(folder / f"closed-{index}.png")

            with patch.object(Path, "replace", side_effect=PermissionError):
                normalize_directory(folder)

            normalized = Image.open(folder / "closed-1.png").convert("RGBA")
            bbox = alpha_bbox(normalized)
            self.assertEqual((bbox[2] - bbox[0], bbox[3] - bbox[1]), (1000, 1080))
