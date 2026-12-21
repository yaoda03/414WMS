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


def physical_view() -> None:
    image, draw = new_canvas(1000)
    draw.rounded_rectangle(
        (430, 55, 1800, 940),
        radius=24,
        fill=WHITE,
        outline=INK,
        width=3,
    )
    draw_text_center(
        draw,
        (500, 68, 1730, 112),
        "课程演示与单机部署边界（可按节点拆分）",
        fill=MUTED,
        font=FONT_BOLD,
    )

    draw_box(draw, (70, 300, 390, 690), "用户工作站\n\nChrome / Edge\n浏览器", "blue", bold=True)
    draw_box(
        draw,
        (500, 150, 950, 455),
        "Web / 静态资源\n服务器\n\nVue 3 构建产物\ndist\nHTTP(S) 80/443\nNginx / Vite",
        "teal",
        bold=True,
    )
    draw_box(
        draw,
        (500, 540, 950, 875),
        "应用服务器\n\nSpring Boot JAR\n内置 Tomcat :9999\n上下文 /warehouse",
        "orange",
        bold=True,
    )
    draw_box(
        draw,
        (1180, 180, 1700, 460),
        "MySQL 8.0 :3306\n\ndb_warehouse\n商品 / 单据\n权限 / 库存",
        "green",
        bold=True,
    )
    draw_box(
        draw,
        (1180, 580, 1700, 860),
        "Redis 7.0 :6379\n\n登录 Token 白名单\n验证码 / 权限树\n缓存",
        "red",
        bold=True,
    )
    draw_box(
        draw,
        (110, 870, 1760, 965),
        "V1.0 不依赖外部 ERP、财务系统或自动化仓储硬件；\nExcel 导出与标准 API 作为后续集成边界。",
        "gray",
    )

    draw_arrow(draw, [(390, 405), (500, 305)])
    draw_label(draw, (430, 315), "HTTPS\n静态资源")
    draw_arrow(draw, [(390, 600), (500, 705)])
    draw_label(draw, (410, 700), "REST / JSON\nToken")
    draw_arrow(draw, [(725, 455), (725, 540)])
    draw_label(draw, (930, 497), "反向代理\n/api")
    draw_arrow(draw, [(950, 650), (1180, 330)])
    draw_label(draw, (1060, 420), "JDBC / SQL")
    draw_arrow(draw, [(950, 740), (1180, 720)], dashed=True)
    draw_label(draw, (1060, 675), "Redis 协议")

    save_diagram(image, "图4-4_物理视图.png")


if __name__ == "__main__":
    physical_view()
