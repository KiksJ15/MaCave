"""
Wine label OCR using pytesseract with PIL preprocessing.
"""
import io
import re
from PIL import Image, ImageFilter, ImageEnhance


def extract_text_from_image(image_bytes: bytes) -> str:
    import pytesseract
    img = Image.open(io.BytesIO(image_bytes))

    # Resize small images
    width, height = img.size
    if width < 1500:
        scale = 1500 / width
        img = img.resize((int(width * scale), int(height * scale)), Image.LANCZOS)

    # Grayscale
    img = img.convert('L')

    # Enhance contrast
    img = ImageEnhance.Contrast(img).enhance(2.0)

    # Sharpen
    img = img.filter(ImageFilter.SHARPEN)

    # OCR with French + English
    text = pytesseract.image_to_string(img, lang='fra+eng', config='--psm 6 --oem 3')
    return _clean_ocr_text(text)


def extract_wine_info(text: str) -> dict:
    info = {'raw_text': text, 'name': '', 'vintage': None, 'appellation': ''}

    # Extract vintage (4-digit year)
    years = re.findall(r'\b(19[5-9]\d|20[0-3]\d)\b', text)
    if years:
        info['vintage'] = int(years[0])

    # Known appellation patterns
    aoc_pattern = re.compile(
        r'((?:AOC|AOP|IGP|VDP|DOC|DOCG)\s+[\w\s-]+)|'
        r'((?:Appellation|APPELLATION)\s+[\w\s-]+\s+(?:Controlee|CONTROLEE|Protegee|PROTEGEE))',
        re.IGNORECASE
    )
    aoc_match = aoc_pattern.search(text)
    if aoc_match:
        info['appellation'] = aoc_match.group(0).strip()

    # Wine name: longest meaningful line
    lines = [l.strip() for l in text.split('\n') if len(l.strip()) > 3]
    # Remove lines that are just years or short words
    lines = [l for l in lines if not re.match(r'^\d{4}$', l)]
    if lines:
        # Prefer lines with uppercase (likely wine name on label)
        upper_lines = [l for l in lines if sum(1 for c in l if c.isupper()) > len(l) * 0.3]
        if upper_lines:
            info['name'] = max(upper_lines, key=len)
        else:
            info['name'] = max(lines, key=len)

    return info


def _clean_ocr_text(text: str) -> str:
    text = re.sub(r'[|{}[\]<>~`]', '', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()
