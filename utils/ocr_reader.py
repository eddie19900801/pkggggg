import easyocr
import numpy as np

reader = easyocr.Reader(['en'], gpu=False)

def read_text_from_image(image):
    """从 PIL.Image 或 np.ndarray 中读取文字"""
    if not isinstance(image, np.ndarray):
        image = np.array(image)
    result = reader.readtext(image)
    if not result:
        return ""
    return result[0][1]
