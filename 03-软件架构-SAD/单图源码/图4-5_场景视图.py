from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


OUT_DIR = Path(__file__).resolve().parent / "输出图片"
FONT_PATH = Path(r"C:\Windows\Fonts\simsun.ttc")
BOLD_FONT_PATH = Path(r"C:\Windows\Fonts\simsunb.ttf")

WIDTH = 1840
FONT_SIZE = 40  # 9.5 pt when the image is inserted at 15.5 cm wide.
LABEL_FONT_SIZE = 36  # Arrow labels are one size smaller and have no frame.
LINE_GAP = 8

FONT = ImageFont.truetype(str(FONT_PATH), FONT_SIZE)
LABEL_FONT = ImageFont.truetype(str(FONT_PATH), LABEL_FONT_SIZE)
# SimSunB lacks some Chinese glyphs in this environment. Keeping the regular
# family for emphasis preserves the required character set and exact 9.5 pt size.
FONT_BOLD = FONT

INK = "#111111"
MUTED = "#333333"
LINE = "#222222"
WHITE = "#FFFFFF"

# The report template requires UML diagrams to use a white background and black
# lines. Grayscale fills only separate grouping levels; they do not encode
# semantics by hue.
PALETTE = {
    "blue": (WHITE, INK, "#ECECEC"),
    "green": ("#FCFCFC", INK, "#E6E6E6"),
    "orange": ("#F7F7F7", INK, "#DEDEDE"),
    "gray": (WHITE, INK, "#EAEAEA"),
    "red": ("#FAFAFA", INK, "#E3E3E3"),
    "teal": ("#FDFDFD", INK, "#E9E9E9"),
}


def new_canvas(height: int) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    image = Image.new("RGB", (WIDTH, height), WHITE)
    draw = ImageDraw.Draw(image)
    return image, draw


def text_size(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont) -> tuple[int, int]:
    box = draw.multiline_textbbox((0, 0), text, font=font, spacing=LINE_GAP, align="center")
    return box[2] - box[0], box[3] - box[1]


def draw_text_center(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    text: str,
    fill: str = INK,
    font: ImageFont.FreeTypeFont = FONT,
) -> None:
    x1, y1, x2, y2 = box
    bbox = draw.multiline_textbbox(
        (0, 0), text, font=font, spacing=LINE_GAP, align="center"
    )
    width = bbox[2] - bbox[0]
    height = bbox[3] - bbox[1]
    x = (x1 + x2 - width) / 2 - bbox[0]
    y = (y1 + y2 - height) / 2 - bbox[1]
    draw.multiline_text(
        (x, y), text, font=font, fill=fill, spacing=LINE_GAP, align="center"
    )


def draw_box(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    text: str,
    palette: str = "gray",
    radius: int = 14,
    outline_width: int = 3,
    bold: bool = False,
) -> None:
    fill, stroke, accent = PALETTE[palette]
    draw.rounded_rectangle(
        box,
        radius=radius,
        fill=fill,
        outline=stroke,
        width=outline_width,
    )
    x1, y1, x2, y2 = box
    draw.rounded_rectangle(
        (x1 + 2, y1 + 2, x2 - 2, y1 + 13),
        radius=8,
        fill=accent,
    )
    draw_text_center(
        draw,
        (x1 + 16, y1 + 14, x2 - 16, y2 - 12),
        text,
        font=FONT_BOLD if bold else FONT,
    )


def draw_group(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    title: str,
    palette: str = "blue",
) -> None:
    _, stroke, accent = PALETTE[palette]
    draw.rounded_rectangle(box, radius=20, fill=WHITE, outline=stroke, width=3)
    x1, y1, x2, y2 = box
    draw.rounded_rectangle(
        (x1 + 2, y1 + 2, x2 - 2, y1 + 55),
        radius=17,
        fill=accent,
    )
    draw_text_center(
        draw,
        (x1 + 18, y1 + 6, x2 - 18, y1 + 52),
        title,
        fill=INK,
        font=FONT_BOLD,
    )


def draw_arrowhead(
    draw: ImageDraw.ImageDraw,
    start: tuple[float, float],
    end: tuple[float, float],
    color: str,
    size: int = 16,
) -> None:
    angle = math.atan2(end[1] - start[1], end[0] - start[0])
    left = (
        end[0] - size * math.cos(angle - math.pi / 6),
        end[1] - size * math.sin(angle - math.pi / 6),
    )
    right = (
        end[0] - size * math.cos(angle + math.pi / 6),
        end[1] - size * math.sin(angle + math.pi / 6),
    )
    draw.polygon([end, left, right], fill=color)


def draw_dashed_line(
    draw: ImageDraw.ImageDraw,
    start: tuple[float, float],
    end: tuple[float, float],
    color: str,
    width: int = 3,
    dash: int = 16,
    gap: int = 10,
) -> None:
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    length = math.hypot(dx, dy)
    if length == 0:
        return
    ux, uy = dx / length, dy / length
    pos = 0.0
    while pos < length:
        p1 = (start[0] + ux * pos, start[1] + uy * pos)
        p2 = (start[0] + ux * min(pos + dash, length), start[1] + uy * min(pos + dash, length))
        draw.line([p1, p2], fill=color, width=width)
        pos += dash + gap


def draw_arrow(
    draw: ImageDraw.ImageDraw,
    points: list[tuple[float, float]],
    color: str = LINE,
    dashed: bool = False,
    width: int = 3,
) -> None:
    for start, end in zip(points, points[1:]):
        if dashed:
            draw_dashed_line(draw, start, end, color, width=width)
        else:
            draw.line([start, end], fill=color, width=width)
    if len(points) >= 2:
        draw_arrowhead(draw, points[-2], points[-1], color)


def draw_label(
    draw: ImageDraw.ImageDraw,
    center: tuple[int, int],
    text: str,
    fill: str = MUTED,
    background: str = WHITE,
) -> None:
    bbox = draw.multiline_textbbox(
        (0, 0), text, font=LABEL_FONT, spacing=LINE_GAP, align="center"
    )
    width = bbox[2] - bbox[0]
    height = bbox[3] - bbox[1]
    x = center[0] - width / 2
    y = center[1] - height / 2
    draw.rectangle(
        (x - 5, y - 3, x + width + 5, y + height + 4),
        fill=background,
    )
    draw.multiline_text(
        (x, y), text, font=LABEL_FONT, fill=fill, spacing=LINE_GAP, align="center"
    )


def save_diagram(image: Image.Image, filename: str) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    image.save(OUT_DIR / filename, "PNG", dpi=(300, 300), optimize=True)


def sequence_view() -> None:
    image, draw = new_canvas(1740)
    participants = [
        (100, "出库\n管理员"),
        (340, "出库\n页面"),
        (580, "登录\n校验"),
        (820, "出库\n控制器"),
        (1060, "出库\n服务"),
        (1300, "数据\n访问层"),
        (1560, "数据库"),
    ]
    colors = ["blue", "blue", "green", "orange", "orange", "gray", "gray", "green"]

    for (x, label), palette in zip(participants, colors):
        draw_box(
            draw,
            (x - 100, 25, x + 100, 120),
            label,
            palette,
            bold=True,
            radius=12,
        )
        draw_dashed_line(draw, (x, 120), (x, 1705), LINE, width=2, dash=12, gap=10)

    def message(
        y: int,
        x1: int,
        x2: int,
        label: str,
        dashed: bool = False,
        color: str = LINE,
    ) -> None:
        direction = 1 if x2 > x1 else -1
        end_x = x2 - direction * 4
        draw_arrow(draw, [(x1, y), (end_x, y)], color=color, dashed=dashed, width=3)
        draw_label(draw, ((x1 + x2) // 2, y - 30), label)

    def self_message(x: int, y: int, label: str) -> None:
        points = [(x, y), (x + 90, y), (x + 90, y + 55), (x + 5, y + 55)]
        draw_arrow(draw, points, color=LINE, width=3)
        draw_label(draw, (x + 120, y + 76), label)

    message(180, 100, 340, "1  点击“确认出库”")
    message(270, 340, 580, "2  提交出库单与登录凭证")
    message(400, 580, 820, "3  校验登录状态并放行")
    message(520, 820, 1060, "4  发起确认出库请求")

    draw.rounded_rectangle(
        (950, 590, 1635, 1640),
        radius=14,
        fill=None,
        outline=INK,
        width=2,
    )
    draw_text_center(
        draw,
        (970, 598, 1490, 638),
        "事务范围：确认出库",
        fill=MUTED,
        font=FONT_BOLD,
    )

    message(700, 1060, 1300, "5  查询出库单及商品")
    message(790, 1300, 1560, "6  读取当前库存")
    message(880, 1560, 1060, "7  返回当前库存", dashed=True, color=LINE)

    draw.rounded_rectangle(
        (940, 960, 1635, 1015),
        radius=10,
        fill="#F1F1F1",
        outline=INK,
        width=2,
    )
    draw_text_center(draw, (955, 965, 1620, 1010), "分支  [库存不足]")
    message(
        1050,
        1060,
        340,
        "8  提示库存不足\n单据保持待确认，库存不变",
        dashed=True,
        color=LINE,
    )

    draw.rounded_rectangle(
        (940, 1130, 1635, 1180),
        radius=10,
        fill="#E8E8E8",
        outline=INK,
        width=2,
    )
    draw_text_center(draw, (955, 1135, 1620, 1175), "[库存充足]")
    message(1220, 1060, 1300, "9  更新出库单为已完成")
    message(1310, 1300, 1560, "10  保存单据状态")
    message(1400, 1060, 1300, "11  扣减商品库存")
    message(1490, 1300, 1560, "12  保存库存数量")
    message(1580, 1560, 1060, "13  提交事务", dashed=True, color=LINE)
    message(1650, 1060, 340, "14  返回出库成功", dashed=True, color=LINE)

    draw_label(draw, (355, 1700), "15  刷新列表并提示")

    save_diagram(image, "图4-5_场景视图.png")


if __name__ == "__main__":
    sequence_view()
