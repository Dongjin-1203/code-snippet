"""
용도: PIL 이미지와 NumPy 배열을 서로 변환한다 (정규화, 채널 순서 HWC/CHW 지원).
의존성: Pillow>=9.4, numpy>=1.24
사용 예:
    arr = image_to_array(img)                                    # (H, W, C) uint8
    x = image_to_array(img, normalize=True, channels_first=True)  # (C, H, W) float32, 0~1
    img2 = array_to_image(x, channels_first=True)                 # 다시 PIL 이미지로
출처: -
"""
import numpy as np
from PIL import Image


def image_to_array(
    img: Image.Image, normalize: bool = False, channels_first: bool = False
) -> np.ndarray:
    """PIL 이미지를 NumPy 배열로 바꾼다.

    PIL의 size는 (W, H)지만 배열 shape은 (H, W) 또는 (H, W, C)다.
    흑백(L) 이미지는 채널 축 없이 (H, W)로 나온다.

    Args:
        img: 변환할 이미지.
        normalize: True면 float32로 바꾸고 0~1로 나눈다 (uint8은 255, uint16은 65535).
        channels_first: True면 (C, H, W)로 바꾼다 (PyTorch 입력 형식).

    Returns:
        이미지 배열. 원본 이미지와 메모리를 공유하지 않으므로 수정해도 된다.
    """
    arr = np.array(img)
    if normalize:
        max_value = np.iinfo(arr.dtype).max if np.issubdtype(arr.dtype, np.integer) else 1.0
        arr = arr.astype(np.float32) / max_value
    if channels_first and arr.ndim == 3:
        arr = arr.transpose(2, 0, 1)
    return arr


def array_to_image(arr: np.ndarray, channels_first: bool = False) -> Image.Image:
    """NumPy 배열을 PIL 이미지로 바꾼다.

    float 배열은 0~1 범위로 보고 0~255 uint8로 되돌린다 (범위 밖 값은 잘라낸다).

    Args:
        arr: (H, W), (H, W, C) 또는 channels_first면 (C, H, W) 배열.
        channels_first: 입력이 (C, H, W)이면 True.

    Returns:
        PIL 이미지. 채널 수에 따라 모드가 L, RGB, RGBA로 정해진다.
    """
    if channels_first and arr.ndim == 3:
        arr = arr.transpose(1, 2, 0)
    if np.issubdtype(arr.dtype, np.floating):
        arr = (np.clip(arr, 0.0, 1.0) * 255).round().astype(np.uint8)
    if arr.ndim == 3 and arr.shape[2] == 1:
        arr = arr[:, :, 0]
    return Image.fromarray(arr)


if __name__ == "__main__":
    image = Image.open("/path/to/image.jpg").convert("RGB")
    x = image_to_array(image, normalize=True, channels_first=True)
    print(x.shape, x.dtype, x.min(), x.max())
    print(array_to_image(x, channels_first=True).size)
