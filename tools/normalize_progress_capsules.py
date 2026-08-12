import argparse
from pathlib import Path
from shutil import copyfile

from PIL import Image


CANVAS_SIZE = 1254
TARGET_WIDTH = 1000
TARGET_HEIGHT = 1080
TARGET_BOTTOM = 1170
ALPHA_THRESHOLD = 16


def alpha_bbox(image: Image.Image, threshold: int = ALPHA_THRESHOLD):
    alpha = image.convert("RGBA").getchannel("A")
    return alpha.point(lambda value: 255 if value > threshold else 0).getbbox()


def normalize_image(
    image: Image.Image,
    target_width: int = TARGET_WIDTH,
    target_height: int = TARGET_HEIGHT,
    canvas_size: int = CANVAS_SIZE,
    bottom: int = TARGET_BOTTOM,
) -> Image.Image:
    source = image.convert("RGBA")
    bbox = alpha_bbox(source)
    if bbox is None:
        raise ValueError("알파 채널에서 캡슐 영역을 찾을 수 없습니다.")

    cropped = source.crop(bbox)
    if target_width > canvas_size:
        raise ValueError("정규화한 캡슐 너비가 캔버스보다 큽니다.")

    resized = cropped.resize(
        (target_width, target_height),
        Image.Resampling.LANCZOS,
    )
    canvas = Image.new("RGBA", (canvas_size, canvas_size), (0, 0, 0, 0))
    left = (canvas_size - target_width) // 2
    top = bottom - target_height
    canvas.alpha_composite(resized, (left, top))
    return canvas


def normalize_directory(folder: Path) -> None:
    sources = {}
    for index in range(1, 14):
        path = folder / f"closed-{index}.png"
        if not path.exists():
            raise FileNotFoundError(f"캡슐 이미지가 없습니다: {path}")
        with Image.open(path) as image:
            sources[index] = image.convert("RGBA").copy()

    for index in range(1, 14):
        source = sources[6] if index == 13 else sources[index]
        result = normalize_image(source)
        destination = folder / f"closed-{index}.png"
        temporary = destination.with_suffix(".tmp.png")
        result.save(temporary, format="PNG", optimize=True)
        try:
            temporary.replace(destination)
        except PermissionError:
            copyfile(temporary, destination)
            temporary.unlink()


def main():
    parser = argparse.ArgumentParser(
        description="취향 테스트의 닫힌 진행 캡슐 PNG 크기를 정규화합니다."
    )
    parser.add_argument(
        "folder",
        nargs="?",
        type=Path,
        default=(
            Path(__file__).resolve().parents[1]
            / "frontend"
            / "src"
            / "assets"
            / "images"
            / "taste-progress-capsules"
        ),
    )
    args = parser.parse_args()
    normalize_directory(args.folder)


if __name__ == "__main__":
    main()
