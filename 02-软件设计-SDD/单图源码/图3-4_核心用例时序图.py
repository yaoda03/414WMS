"""图3-4_核心用例时序图。运行后在脚本所在目录生成同名 PNG。"""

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


def sequence():
    canvas(960)
    xs=[115,376,658,943,1237]
    titles=['出库管理员','出库页面','OutStoreController','OutStoreService','Mapper / MySQL']
    for x,t in zip(xs,titles):
        box(x-110,18,220,72,t,size=21)
        line([(x,90),(x,924)],True,width=2)
    for x,y,h in [(376,146,714),(658,222,575),(943,303,435),(1237,380,239)]:rect(x-7,y,14,h)
    def msg(i,j,y,s,ret=False):
        a,b=xs[i],xs[j]
        arrow([(a+(7 if b>a else -7),y),(b+(-7 if b>a else 7),y)],ret,ret)
        label((a+b)/2,y-22,s,24)
    msg(0,1,154,'1 确认出库')
    msg(1,2,225,'2 confirm(单据ID)')
    msg(2,3,307,'3 confirm(单据ID)')
    msg(3,4,389,'4 查单据与最新库存')
    msg(4,3,456,'4.1 返回状态与库存',True)
    line([(802,486),(1375,486),(1375,707),(802,707),(802,486)])
    label(821,510,'alt',23,'lm',True)
    label(1107,511,'[已审核、待确认、库存充足]',22)
    msg(3,4,563,'5 扣库存、完成单据')
    msg(4,3,621,'5.1 返回写入结果',True)
    line([(802,650),(1375,650)],True,width=2)
    label(1086,676,'[失败] 回滚或拒绝确认',23)
    msg(3,2,750,'6 返回确认结果',True)
    msg(2,1,815,'7 返回统一响应',True)
    msg(1,0,882,'8 展示结果',True)
    im.save(OUT / (Path(__file__).stem + '.png'), dpi=(220, 220))


if __name__ == "__main__":
    sequence()
