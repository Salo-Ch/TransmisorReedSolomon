import cv2
import numpy as np

DENSITY =  " .:-=+*#%@"

def px_to_char(pixel : int) -> str:
    mapping = 255 / len(DENSITY)
    char_index = int(round(pixel / mapping, 0)) - 1
    if char_index < 0: char_index = 0
    
    char = DENSITY[char_index]
    return char

def calculate_size(image, size : int, vertical_scale = False) -> tuple:
    (i_w, i_h) = image.shape[:2]
    
    if vertical_scale:
        new_w = round(float(i_h / i_w) * float(size))
        return (new_w, size)
    else:
        new_h = round((i_w / i_h) * float(size))
        return (size, new_h)

def convert_image_from_file(uploaded_file, resize = False, size_a = 120, vertical_scale = False) -> str:
    if uploaded_file is None:
        return ""

    img_bytes = np.frombuffer(uploaded_file.read(), np.uint8)
    img = cv2.imdecode(img_bytes, cv2.IMREAD_GRAYSCALE)
    return convert_image(img, resize, size_a, vertical_scale)

def convert_image(img, resize = False, size_a = 120, vertical_scale = False) -> str:
    """Función para convertir imagen a ASCII Art, usando size_a como dimensión en X, a menos que vetical_scale esté activado."""
    
    rows = ""
    if resize:
        size = calculate_size(img, size_a, vertical_scale)
        img = cv2.resize(img, size, interpolation=cv2.INTER_AREA)
    w,h = img.shape[:2]

    for row in range(0, w, 2):
        rowstr = ""
        for col in range(h):
            rowstr += px_to_char(img[row, col])
        rows += rowstr + "\n"
        
    return rows[:-1]