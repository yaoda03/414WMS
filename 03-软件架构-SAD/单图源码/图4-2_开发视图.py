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


def development_view() -> None:
    image, draw = new_canvas(1180)
    draw_group(draw, (30, 25, 1810, 260), "浏览器客户端", "blue")
    client_boxes = [
        (55, 105, 465, 225, "Vue 3 视图层\nviews/*"),
        (495, 105, 905, 225, "路由与页面组织\ncommon/router"),
        (935, 105, 1345, 225, "Axios 请求与令牌\ncommon/request/token"),
        (1375, 105, 1785, 225, "ECharts 与导出\n图表 / Excel"),
    ]
    for x1, y1, x2, y2, label in client_boxes:
        draw_box(draw, (x1, y1, x2, y2), label, "blue")

    draw_box(
        draw,
        (350, 295, 1490, 360),
        "RESTful JSON  /  Token 请求头  /  HTTP(S)",
        "gray",
        bold=True,
    )

    layer_boxes = [
        (100, 395, 1280, 500, "filter/SecurityFilter\n登录令牌与白名单校验"),
        (100, 525, 1280, 630, "controller/*Controller\n参数接收、当前用户识别、统一响应"),
        (100, 655, 1280, 760, "service/*Service + impl\n业务规则、库存记账、事务边界"),
        (100, 785, 1280, 890, "mapper/*Mapper + XML\nMyBatis SQL 映射与分页查询"),
    ]
    for x1, y1, x2, y2, label in layer_boxes:
        draw_box(draw, (x1, y1, x2, y2), label, "orange")

    draw_box(
        draw,
        (1350, 395, 1780, 630),
        "共享模型与配置\nentity / dto / page\nconfig / exception\nutils",
        "gray",
    )
    draw_box(
        draw,
        (1350, 660, 1780, 890),
        "缓存与认证支撑\nTokenUtils\nAuthService / Redis\nRedisTemplate",
        "green",
    )

    draw_arrow(draw, [(690, 260), (690, 295)], dashed=False)
    draw_arrow(draw, [(690, 360), (690, 405)])
    draw_arrow(draw, [(690, 500), (690, 525)])
    draw_arrow(draw, [(690, 630), (690, 655)])
    draw_arrow(draw, [(690, 760), (690, 785)])

    draw_arrow(draw, [(1350, 495), (1280, 495)], dashed=True)
    draw_arrow(draw, [(1350, 690), (1280, 690)], dashed=True)

    draw_box(draw, (300, 990, 860, 1140), "MySQL 8.0\ndb_warehouse", "green")
    draw_box(draw, (1020, 990, 1580, 1140), "Redis 7.0\nToken / 验证码 / 权限树", "red")
    draw_arrow(draw, [(690, 890), (690, 990)])
    draw_label(draw, (802, 940), "JDBC / SQL")
    draw_arrow(draw, [(1230, 890), (1230, 930), (1780, 930), (1780, 890)], dashed=True)
    draw_label(draw, (1440, 950), "令牌与权限树")
    draw_arrow(draw, [(460, 500), (1120, 500), (1120, 990)], dashed=True)
    draw_label(draw, (1130, 960), "令牌查询")
    draw_arrow(draw, [(1280, 690), (1350, 690)], dashed=False)

    save_diagram(image, "图4-2_开发视图.png")


if __name__ == "__main__":
    development_view()
