# Draws the port's icon: a teal hexagon with a heartbeat line on a dark rounded square, the launcher's
# logo. An original drawing, with nothing from the game.
#
#   python tools/make_icon.py
#
# writes packaging/windows/TraumaCenterSO.ico (the launcher's and the game's on Windows) and
# packaging/macos/TraumaCenterSO.icns (the game's app on macOS). Needs Pillow.
#
# Dibuja el ícono del port (un hexágono turquesa con una línea de latido sobre un cuadrado oscuro) y
# escribe el .ico de Windows y el .icns de macOS.
from pathlib import Path

from PIL import Image, ImageDraw


def draw(size):
    scale = 4
    s = size * scale
    image = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(image)
    r = s * 0.18
    # dark plate with a soft vertical gradient
    plate = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    pd = ImageDraw.Draw(plate)
    for y in range(s):
        t = y / (s - 1)
        c = (int(0x4A + (0x2A - 0x4A) * t), int(0x4A + (0x2A - 0x4A) * t), int(0x50 + (0x2E - 0x50) * t), 255)
        pd.line([(0, y), (s, y)], fill=c)
    mask = Image.new('L', (s, s), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, s - 1, s - 1], radius=r, fill=255)
    image.paste(plate, (0, 0), mask)
    # hexagon
    cx, cy = s / 2, s / 2
    hx = [(0.5, 0.06), (0.885, 0.28), (0.885, 0.72), (0.5, 0.94), (0.115, 0.72), (0.115, 0.28)]
    pts = [(x * s, y * s) for x, y in hx]
    w = max(2, int(s * 0.075))
    d.line(pts + [pts[0], pts[1]], fill=(0x5F, 0xE2, 0xDF, 255), width=w, joint='curve')
    # heartbeat
    ecg = [(0.2, 0.55), (0.38, 0.55), (0.46, 0.33), (0.54, 0.72), (0.62, 0.55), (0.8, 0.55)]
    d.line([(x * s, y * s) for x, y in ecg], fill=(255, 255, 255, 255), width=max(2, int(s * 0.07)), joint='curve')
    return image.resize((size, size), Image.LANCZOS)


def main():
    repository = Path(__file__).resolve().parent.parent
    sizes = [16, 24, 32, 48, 64, 128, 256]
    images = [draw(n) for n in sizes]
    images[-1].save(repository / 'packaging/windows/TraumaCenterSO.ico', format='ICO',
                    sizes=[(n, n) for n in sizes], append_images=images[:-1])
    # Pillow makes every size an .icns holds from the largest one.
    draw(1024).save(repository / 'packaging/macos/TraumaCenterSO.icns', format='ICNS')


if __name__ == '__main__':
    main()
