"""图3-6_页面结构与工作台布局。运行后在脚本所在目录生成同名 PNG。"""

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


def ui():
    canvas(742)
    rect(25,23,1350,695)
    rect(25,23,1350,90)
    label(55,68,'仓库管理系统',38,'lm',True);label(1340,68,'当前用户 / 退出',29,'rm')
    rect(25,113,320,605)
    for i,txt in enumerate(['授权导航','工作台','商品管理','采购管理','入库管理','出库管理','统计查询','用户 / 角色管理']):
        label(55,152+i*59,txt,30,'lm',i==0 or i==5)
    label(380,158,'出库管理 / 出库单列表',36,'lm',True)
    rect(378,207,966,86)
    label(861,250,'仓库　商品　日期区间　状态　｜　查询 / 重置',29)
    rect(378,319,966,236)
    for y in [372,431,490]:line([(378,y),(1344,y)],width=2)
    for x,t in [(456,'单据'),(626,'仓库'),(776,'商品'),(912,'数量'),(1058,'状态'),(1243,'操作')]:label(x,345,t,29,bold=True)
    label(1240,403,'详情 / 确认',26)
    label(410,588,'分页 / 当前筛选保留',27,'lm')
    box(583,621,761,63,'确认对话框 → 完成提示 / 库存不足提示',size=26)
    im.save(OUT / (Path(__file__).stem + '.png'), dpi=(220, 220))


if __name__ == "__main__":
    ui()
