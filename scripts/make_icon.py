#!/usr/bin/env python3
"""生成 1024x1024 的 App 图标（蓝色渐变底 + 白色待办卡片）。

只需运行一次，产物写入 Assets.xcassets/AppIcon.appiconset/AppIcon.png。
"""
from pathlib import Path

from PIL import Image, ImageDraw

SIZE = 1024
TOP = (37, 99, 235)      # 蓝
BOTTOM = (99, 102, 241)  # 靛蓝

ACCENT = (37, 99, 235)
MUTED = (203, 213, 225)


def vertical_gradient(size, top, bottom):
    img = Image.new("RGB", (size, size))
    pixels = img.load()
    for y in range(size):
        t = y / (size - 1)
        color = tuple(round(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        for x in range(size):
            pixels[x, y] = color
    return img


def draw_card(draw):
    # 白色圆角卡片
    draw.rounded_rectangle((150, 150, 874, 874), radius=180, fill=(255, 255, 255))

    rows = [(320, True, 770), (500, False, 745), (680, False, 700)]
    for cy, done, bar_right in rows:
        cx = 300
        r = 58
        if done:
            draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=ACCENT)
            draw.line(
                [(cx - 26, cy + 2), (cx - 6, cy + 24), (cx + 30, cy - 22)],
                fill=(255, 255, 255),
                width=18,
                joint="curve",
            )
        else:
            draw.ellipse(
                (cx - r, cy - r, cx + r, cy + r),
                outline=ACCENT,
                width=16,
            )
        bar_left = cx + r + 44
        draw.rounded_rectangle(
            (bar_left, cy - 15, bar_right, cy + 15),
            radius=15,
            fill=ACCENT if done else MUTED,
        )


def main():
    root = Path(__file__).resolve().parent.parent
    out = (
        root
        / "TodoApp"
        / "Assets.xcassets"
        / "AppIcon.appiconset"
        / "AppIcon.png"
    )
    img = vertical_gradient(SIZE, TOP, BOTTOM)
    draw = ImageDraw.Draw(img)
    draw_card(draw)
    img.save(out, "PNG")
    print(f"wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
