"""图3-2_系统核心类图。运行后在脚本所在目录生成同名 PNG。"""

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


def classes():
    canvas(1010)
    box(35,20,375,149,'InStoreController',['service: InStoreService','+ save() / confirm()'],27)
    box(505,20,405,149,'«interface» InStoreService',['+ page() / list()','+ save() / confirm()'],27,27)
    box(990,20,375,149,'InStoreServiceImpl',['+ save() / confirm()','实现入库服务'],27)
    arrow([(410,104),(505,104)],True,True)
    line([(990,104),(924,104)],True)
    d.polygon([(912,104),(929,94),(929,114)],fill='white',outline='black',width=2)
    box(505,264,405,147,'InStore',['inStoreId, quantity','productId, storeId'],27)
    arrow([(1178,169),(1178,221),(708,221),(708,264)],True,True)
    box(35,521,375,146,'Product',['productId, productName','price, status'],27)
    box(505,521,405,146,'Store',['storeId, storeName','storeAddress, contact'],27)
    box(990,521,375,146,'OutStore',['outStoreId, quantity','productId, storeId'],27)
    line([(505,341),(228,341),(228,521)])
    label(480,319,'0..*',26); label(193,493,'1',26)
    line([(708,411),(708,521)])
    label(755,434,'0..*',26); label(686,493,'1',26)
    line([(910,581),(990,581)])
    label(927,557,'1',24); label(960,609,'0..*',24)
    line([(1178,667),(1178,730),(227,730),(227,667)])
    label(1216,695,'0..*',24); label(200,695,'1',24)
    box(35,835,375,151,'Purchase',['purchaseId, productId','quantity, createTime'],27)
    box(505,835,405,151,'OutStoreController',['service: OutStoreService','+ save() / audit() / confirm()'],26)
    box(990,835,375,151,'«interface» OutStoreService',['+ save() / audit()','+ confirm()'],26,24)
    line([(128,835),(128,667)])
    label(80,808,'0..*',24);label(104,695,'1',24)
    arrow([(910,904),(990,904)],True,True)
    im.save(OUT / (Path(__file__).stem + '.png'), dpi=(220, 220))


if __name__ == "__main__":
    classes()
