"""图3-1_系统总体架构图。运行后在脚本所在目录生成同名 PNG。"""

from pathlib import Path
from math import atan2, cos, sin, pi
from PIL import Image, ImageDraw, ImageFont


OUT = Path(__file__).parent
FONT = r'C:\Windows\Fonts\msyh.ttc'
BOLD = r'C:\Windows\Fonts\msyhbd.ttc'
W = 1400


def canvas(height):
    global im, d
    im = Image.new('RGB', (W, height), 'white')
    d = ImageDraw.Draw(im)


def label(x, y, s, size=31, anchor='mm', bold=False):
    d.text((x, y), s, fill='black', font=ImageFont.truetype(BOLD if bold else FONT, size), anchor=anchor)


def line(points, dashed=False, width=3):
    if not dashed:
        d.line(points, fill='black', width=width, joint='curve')
        return
    for (x1,y1),(x2,y2) in zip(points,points[1:]):
        length = ((x2-x1)**2+(y2-y1)**2)**.5
        for k in range(0,int(length),19):
            q = min(length,k+11)
            d.line((x1+(x2-x1)*k/length,y1+(y2-y1)*k/length,x1+(x2-x1)*q/length,y1+(y2-y1)*q/length),fill='black',width=width)


def arrow(points, dashed=False, hollow=False):
    line(points,dashed)
    (a,b),(x,y)=points[-2:]
    r=atan2(y-b,x-a)
    tip=[(x-17*cos(r-pi/6),y-17*sin(r-pi/6)),(x,y),(x-17*cos(r+pi/6),y-17*sin(r+pi/6))]
    if hollow: line(tip)
    else: d.polygon(tip,fill='black')


def rect(x,y,w,h):
    d.rectangle((x,y,x+w,y+h),outline='black',width=3,fill='white')


def box(x,y,w,h,title,rows=(),size=29,title_size=32):
    rect(x,y,w,h)
    if not rows:
        label(x+w/2,y+h/2,title,size,bold=True)
        return
    label(x+w/2,y+28,title,title_size,bold=True)
    line([(x,y+55),(x+w,y+55)])
    for i,s in enumerate(rows): label(x+w/2,y+78+i*40,s,size)


def architecture():
    canvas(794)
    for y,t,s in [(24,'表现层｜浏览器 Web 工作台','Vue 3 · Element Plus · Axios · ECharts'),(192,'接口入口｜Controller','JWT 过滤 · RBAC 鉴权 · 参数校验 · 统一响应'),(345,'业务逻辑层｜Service 接口与实现','认证、用户、角色、商品、采购、入库、出库、统计'),(499,'数据访问层｜MyBatis Mapper','业务实体映射、分页与统计 SQL')]:
        box(54,y,890,111,t,[s])
    for a,b in [(135,192),(303,345),(456,499),(610,670)]: arrow([(499,a),(499,b)])
    label(658,160,'RESTful JSON / HTTPS',28)
    box(122,670,754,101,'MySQL 8.0',['业务事实与事务'],27)
    box(1030,316,346,176,'Redis 7.0',['验证码','热点查询与会话辅助'],26)
    arrow([(944,385),(1030,385)])
    im.save(OUT / (Path(__file__).stem + '.png'), dpi=(220, 220))


if __name__ == "__main__":
    architecture()
