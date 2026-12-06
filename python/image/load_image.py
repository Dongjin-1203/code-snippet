"""
용도: PIL로 이미지 파일을 읽어 EXIF 회전을 반영하고, 지정한 색상 모드로 변환해 반환한다.
의존성: Pillow>=9.4
사용 예:
    img = load_image("photo.jpg")              # RGB로 로드
    gray = load_image("photo.jpg", mode="L")   # 흑백으로 로드
    raw = load_image("icon.png", mode=None)    # 원본 모드(RGBA, P 등) 유지
출처: https://pillow.readthedocs.io/en/stable/reference/ImageOps.html#PIL.ImageOps.exif_transpose
"""
from pathlib import Path

from PIL import Image, ImageOps

DEFAULT_MODE = "RGB"


def load_image(path: str | Path, mode: str | None = DEFAULT_MODE) -> Image.Image:
    """이미지 파일을 읽어 메모리에 올린 PIL 이미지로 반환한다.

    스마트폰 사진처럼 EXIF에 회전 정보가 있으면 픽셀에 반영해 똑바로 세운다.
    파일 핸들은 함수 안에서 닫으므로, 반환 후 원본 파일을 지우거나 덮어써도 된다.

    Args:
        path: 읽을 이미지 파일 경로.
        mode: 변환할 색상 모드("RGB", "RGBA", "L" 등). None이면 원본 모드를 유지한다.

    Returns:
        로드된 이미지.

    Raises:
        FileNotFoundError: 파일이 없을 때.
        PIL.UnidentifiedImageError: 이미지로 읽을 수 없는 파일일 때.
    """
    with Image.open(path) as src:
        # exif_transpose는 항상 새 이미지를 반환하므로 src가 닫혀도 img는 쓸 수 있다.
        img = ImageOps.exif_transpose(src)
    if mode is not None and img.mode != mode:
        img = img.convert(mode)
    return img


if __name__ == "__main__":
    image = load_image("/path/to/image.jpg")
    print(image.size, image.mode)
