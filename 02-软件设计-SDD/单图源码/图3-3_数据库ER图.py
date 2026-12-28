"""图3-3_数据库ER图。运行后在脚本所在目录生成同名 PNG。"""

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


def er():
    canvas(875)
    data=[(32,17,410,142,'product',['PK  product_id','商品编码 / 上下架状态']), (495,17,410,142,'store',['PK  store_id','仓库编码 / 名称']), (956,17,410,142,'supply',['PK  supply_id','供应商编码 / 名称']),
          (32,317,410,184,'buy_list',['PK  buy_id','FK  product_id / store_id','FK  supply_id']), (495,317,410,184,'in_store',['PK  ins_id','FK  product_id / store_id','入库数量 / 确认状态']), (956,317,410,184,'out_store',['PK  outs_id','FK  product_id / store_id','出库数量 / 确认状态'])]
    for x,y,w,h,t,rows in data: box(x,y,w,h,t,rows,26)
    for points in [[(128,159),(128,317)],[(237,159),(237,218),(588,218),(588,317)],[(350,159),(350,193),(1048,193),(1048,317)],[(596,159),(596,258),(340,258),(340,317)],[(710,159),(710,317)],[(813,159),(813,236),(1150,236),(1150,317)],[(1263,159),(1263,280),(410,280),(410,317)]]:
        line(points)
        x,y=points[0]; label(x+20,y+14,'1',21)
        x,y=points[-1]; label(x+12,y-15,'N',21)
    arrow([(442,448),(495,448)],True,True)
    label(445,541,'采购来源逻辑关联  0..1 对 0..1',26)
    for x,title,rows in [(22,'user_info',['PK user_id']), (296,'user_role',['FK user_id / role_id']), (572,'role',['PK role_id']), (848,'role_auth',['FK role_id / auth_id']), (1124,'auth_info',['PK auth_id'])]:
        box(x,635,251,108,title,rows,22)
    for x,left,right in [(273,'1','N'),(547,'N','1'),(823,'1','N'),(1099,'N','1')]:
        line([(x,695),(x+23,695)])
        label(x-13,673,left,20); label(x+36,673,right,20)
    rect(230,786,940,67)
    label(700,819,'库存余额（逻辑实体）  键：store_id + product_id  ·  账面数量',29)
    im.save(OUT / (Path(__file__).stem + '.png'), dpi=(220, 220))


if __name__ == "__main__":
    er()
