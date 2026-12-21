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


def logical_view() -> None:
    image, draw = new_canvas(1000)
    draw_group(draw, (40, 30, 560, 260), "认证与权限包", "blue")
    draw_group(draw, (600, 30, 1800, 400), "商品主数据包", "green")
    draw_group(draw, (40, 440, 1120, 960), "仓储业务包", "orange")
    draw_group(draw, (1160, 440, 1800, 960), "统计分析包", "teal")

    draw_box(draw, (70, 120, 200, 220), "User\n用户")
    draw_box(draw, (225, 120, 355, 220), "Role\n角色")
    draw_box(draw, (380, 120, 530, 220), "Auth\n权限")

    product_boxes = [
        (630, 120, 940, 210, "Product\n商品"),
        (970, 120, 1280, 210, "ProductType\n商品分类"),
        (1310, 120, 1770, 210, "Brand / Unit / Place\n品牌 / 单位 / 产地"),
        (630, 245, 940, 350, "Supply\n供应商"),
        (970, 245, 1280, 350, "Store\n仓库"),
        (1310, 245, 1770, 350, "商品审核与上下架\n状态约束"),
    ]
    for x1, y1, x2, y2, label in product_boxes:
        draw_box(draw, (x1, y1, x2, y2), label, "green")

    business_boxes = [
        (80, 535, 550, 700, "Purchase\n采购单"),
        (590, 535, 1070, 700, "InStore\n入库单"),
        (80, 750, 550, 915, "OutStore\n出库单"),
        (590, 750, 1070, 915, "确认与记账\n单据状态 + 库存变更"),
    ]
    for x1, y1, x2, y2, label in business_boxes:
        draw_box(draw, (x1, y1, x2, y2), label, "orange")

    draw_box(draw, (1210, 545, 1740, 700), "StatisticsService\n统计查询与汇总", "teal")
    draw_box(
        draw,
        (1210, 750, 1740, 915),
        "库存分布 / 出入库趋势\n采购占比 / 数据导出",
        "teal",
    )

    draw_arrow(draw, [(555, 170), (600, 170)])
    draw_arrow(draw, [(300, 260), (300, 440)])
    draw_label(draw, (386, 350), "操作权限约束")
    draw_arrow(draw, [(1200, 400), (1200, 440), (930, 440), (930, 535)])
    draw_arrow(draw, [(1070, 828), (1160, 828)])

    save_diagram(image, "图4-1_逻辑视图.png")


if __name__ == "__main__":
    logical_view()
