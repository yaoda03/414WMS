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


def process_view() -> None:
    image, draw = new_canvas(1500)
    draw_box(
        draw,
        (590, 25, 1250, 120),
        "操作员提交\n确认入库 / 确认出库",
        "blue",
        bold=True,
    )
    draw_box(
        draw,
        (520, 145, 1320, 250),
        "Vue 页面组装 JSON、\n单据 ID 与 Token",
        "blue",
    )
    draw_box(
        draw,
        (520, 275, 1320, 380),
        "SecurityFilter 查询\nRedis 中的令牌",
        "green",
    )
    diamond = [(920, 405), (1080, 465), (920, 525), (760, 465)]
    draw.polygon(diamond, fill=PALETTE["gray"][0], outline=PALETTE["gray"][1])
    draw_text_center(draw, (790, 422, 1050, 508), "令牌有效？")
    draw_box(draw, (1320, 410, 1780, 520), "拒绝请求\n返回未登录", "red")

    draw_arrow(draw, [(920, 120), (920, 145)])
    draw_arrow(draw, [(920, 250), (920, 275)])
    draw_arrow(draw, [(920, 380), (920, 405)])
    draw_arrow(draw, [(1080, 465), (1320, 465)])
    draw_label(draw, (1200, 438), "否")

    draw_box(
        draw,
        (560, 560, 1280, 665),
        "Controller 接收请求\n并调用 Service",
        "orange",
    )
    draw_arrow(draw, [(920, 525), (920, 560)])
    draw_label(draw, (980, 542), "是")

    draw_group(draw, (55, 700, 875, 1350), "确认入库", "orange")
    draw_group(draw, (965, 700, 1785, 1360), "确认出库", "red")

    draw_box(draw, (115, 780, 815, 875), "Service 开启\n@Transactional", "orange")
    draw_box(draw, (115, 910, 815, 990), "更新入库单\nis_in = 1", "orange")
    draw_box(draw, (115, 1025, 815, 1105), "product_invent\n+= inNum", "orange")
    draw_box(draw, (115, 1140, 815, 1245), "提交事务并\n返回入库成功", "green")

    draw_arrow(draw, [(700, 665), (700, 700), (465, 700), (465, 780)])
    draw_arrow(draw, [(465, 875), (465, 910)])
    draw_arrow(draw, [(465, 990), (465, 1025)])
    draw_arrow(draw, [(465, 1105), (465, 1140)])

    draw_box(draw, (1025, 780, 1725, 875), "Service 开启\n@Transactional", "red")
    draw_box(draw, (1025, 910, 1725, 990), "查询该商品\n最新库存", "red")
    stock_diamond = [(1290, 1030), (1420, 1080), (1290, 1130), (1160, 1080)]
    draw.polygon(stock_diamond, fill=PALETTE["gray"][0], outline=PALETTE["gray"][1])
    draw_text_center(draw, (1180, 1048, 1395, 1112), "库存充足？")
    draw_box(draw, (1500, 1010, 1780, 1145), "返回库存不足\n事务回滚", "red")
    draw_box(draw, (1025, 1160, 1330, 1255), "更新出库单\nis_out = 1", "orange")
    draw_box(draw, (1395, 1160, 1725, 1255), "product_invent\n-= outNum", "orange")
    draw_box(draw, (1100, 1270, 1650, 1350), "提交事务并返回出库成功", "green")

    draw_arrow(draw, [(700, 665), (1290, 665), (1290, 780)], dashed=False)
    draw_arrow(draw, [(1290, 875), (1290, 910)])
    draw_arrow(draw, [(1290, 990), (1290, 1030)])
    draw_arrow(draw, [(1420, 1080), (1500, 1080)])
    draw_label(draw, (1460, 1045), "否")
    draw_arrow(draw, [(1290, 1130), (1290, 1160)])
    draw_label(draw, (1355, 1142), "是")
    draw_arrow(draw, [(1330, 1208), (1395, 1208)])
    draw_arrow(draw, [(1290, 1255), (1290, 1270)])

    draw_box(
        draw,
        (170, 1395, 1670, 1478),
        "并发策略：事务 + 原子库存更新；\n目标实现采用条件更新或行锁，避免“先查后改”超卖。",
        "gray",
    )

    save_diagram(image, "图4-3_进程视图.png")


if __name__ == "__main__":
    process_view()
