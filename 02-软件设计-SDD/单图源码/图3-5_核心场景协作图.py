"""图3-5_核心场景协作图。运行后在脚本所在目录生成同名 PNG。"""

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


def communication():
    canvas(700)
    positions=[(30,43,342,84,'出库管理员'),(533,43,342,84,'出库页面'),(1030,43,342,84,'OutStoreController'),(1030,404,342,90,'OutStoreService'),(533,404,342,90,'Mapper / MySQL')]
    for x,y,w,h,t in positions: box(x,y,w,h,t,size=29)
    arrow([(372,84),(533,84)])
    label(452,150,'1 确认出库',27);label(452,185,'8 展示结果',26)
    arrow([(875,84),(1030,84)])
    label(952,150,'2 confirm(单据ID)',25);label(952,185,'7 返回统一响应',25)
    arrow([(1200,127),(1200,404)])
    label(1180,249,'3 confirm(单据ID)',25,'rm');label(1180,295,'6 返回确认结果',25,'rm')
    arrow([(1030,444),(875,444)])
    for y,t in [(527,'4 查单据与最新库存'),(567,'4.1 返回状态与库存'),(607,'5 扣库存、完成单据'),(647,'5.1 返回写入结果')]:label(948,y,t,26)
    im.save(OUT / (Path(__file__).stem + '.png'), dpi=(220, 220))


if __name__ == "__main__":
    communication()
