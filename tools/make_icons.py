"""숙제 도장판 PWA 아이콘 생성기.

핑크 파스텔 배경 + 별 캐릭터(도장판) 아이콘을 PIL로 그려
icon-192.png / icon-512.png / icon-maskable-512.png / apple-touch-icon.png 를 만든다.

    python3 tools/make_icons.py

(4배 슈퍼샘플링 후 LANCZOS로 줄여 가장자리를 부드럽게 만든다.)
"""

import math
import os

from PIL import Image, ImageDraw

OUT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SS = 4  # supersampling factor


def lerp(a, b, t):
    return a + (b - a) * t


def gradient(size, top, bottom):
    img = Image.new("RGB", (size, size), top)
    d = ImageDraw.Draw(img)
    for y in range(size):
        t = y / max(1, size - 1)
        c = tuple(int(round(lerp(top[i], bottom[i], t))) for i in range(3))
        d.line([(0, y), (size, y)], fill=c)
    return img


def star_points(cx, cy, outer, inner, points=5, rot=-math.pi / 2):
    pts = []
    for i in range(points * 2):
        r = outer if i % 2 == 0 else inner
        ang = rot + i * math.pi / points
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts


def dashed_ring(d, cx, cy, r, width, color, dash_deg=7, round_cap=True):
    """점선 도장 테두리."""
    step = 0.6
    a = 0.0
    while a < 360:
        d.arc(
            [cx - r, cy - r, cx + r, cy + r],
            start=a,
            end=min(a + dash_deg, 360),
            fill=color,
            width=width,
        )
        a += dash_deg * 1.75 + step


def sparkle(d, cx, cy, r, color):
    pts = star_points(cx, cy, r, r * 0.36, points=4, rot=-math.pi / 2)
    d.polygon(pts, fill=color)


def draw_icon(size, maskable=False):
    S = size * SS
    img = gradient(S, (255, 232, 241), (255, 199, 218)).convert("RGBA")
    d = ImageDraw.Draw(img)

    # 배경에 은은한 물방울 패턴
    dot = S * 0.022
    for gx in range(-1, 6):
        for gy in range(-1, 6):
            x = gx * S * 0.22 + (S * 0.11 if gy % 2 else 0)
            y = gy * S * 0.22
            d.ellipse([x - dot, y - dot, x + dot, y + dot], fill=(255, 255, 255, 38))

    # 마스커블은 안전 영역(중앙 80%) 안으로
    k = 0.78 if maskable else 0.92
    cx, cy = S * 0.5, S * 0.52

    # 도장 점선 링
    d.ellipse(
        [cx - S * 0.40 * k, cy - S * 0.40 * k, cx + S * 0.40 * k, cy + S * 0.40 * k],
        outline=(255, 255, 255, 120),
        width=int(S * 0.012),
    )
    dashed_ring(
        d, cx, cy, S * 0.365 * k, int(S * 0.016), (255, 107, 149, 150), dash_deg=9
    )

    # 별 몸통
    outer = S * 0.29 * k
    inner = S * 0.135 * k
    pts = star_points(cx, cy, outer, inner)
    d.polygon(pts, fill=(255, 253, 249, 255))
    outline_w = max(2, int(S * 0.018))
    d.line(pts + [pts[0]], fill=(255, 107, 149, 255), width=outline_w, joint="curve")

    # 얼굴
    ey = cy + S * 0.012 * k
    ex = S * 0.062 * k
    er = S * 0.024 * k
    d.ellipse([cx - ex - er, ey - er, cx - ex + er, ey + er], fill=(58, 45, 45, 255))
    d.ellipse([cx + ex - er, ey - er, cx + ex + er, ey + er], fill=(58, 45, 45, 255))
    # 반짝 눈망울
    hr = er * 0.38
    d.ellipse(
        [cx - ex - hr, ey - er * 1.1 - hr, cx - ex + hr, ey - er * 1.1 + hr],
        fill=(255, 255, 255, 235),
    )
    d.ellipse(
        [cx + ex - hr, ey - er * 1.1 - hr, cx + ex + hr, ey - er * 1.1 + hr],
        fill=(255, 255, 255, 235),
    )
    # 볼
    cheek_y = cy + S * 0.072 * k
    cw = S * 0.038 * k
    ch = S * 0.02 * k
    d.ellipse([cx - S * 0.115 * k - cw, cheek_y - ch, cx - S * 0.115 * k + cw, cheek_y + ch], fill=(255, 179, 198, 200))
    d.ellipse([cx + S * 0.115 * k - cw, cheek_y - ch, cx + S * 0.115 * k + cw, cheek_y + ch], fill=(255, 179, 198, 200))
    # 입
    m = S * 0.026 * k
    d.arc([cx - m, cy + S * 0.045 * k, cx + m, cy + S * 0.10 * k], start=15, end=165, fill=(58, 45, 45, 255), width=max(2, int(S * 0.011)))

    # 반짝이들
    sparkle(d, cx - S * 0.30 * k, cy - S * 0.27 * k, S * 0.045 * k, (255, 212, 59, 255))
    sparkle(d, cx + S * 0.31 * k, cy - S * 0.12 * k, S * 0.033 * k, (255, 255, 255, 230))
    sparkle(d, cx + S * 0.20 * k, cy + S * 0.27 * k, S * 0.026 * k, (32, 201, 151, 220))

    return img.resize((size, size), Image.LANCZOS)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    targets = [
        ("icon-192.png", 192, False),
        ("icon-512.png", 512, False),
        ("icon-maskable-512.png", 512, True),
        ("apple-touch-icon.png", 180, False),
    ]
    for name, size, maskable in targets:
        im = draw_icon(size, maskable=maskable)
        path = os.path.join(OUT_DIR, name)
        im.convert("RGB").save(path, "PNG", optimize=True)
        print("wrote", path, im.size)


if __name__ == "__main__":
    main()
