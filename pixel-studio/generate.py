"""Render Pixel Studio with Gaspar's original 24-frame wave sprite."""

from functools import lru_cache
from pathlib import Path
import math

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "assets" / "pixel-studio"
FONTS = Path("/usr/share/fonts/truetype/dejavu")
FRAME_MS = 80
FRAME_COUNT = 54
SIZES = {"desktop": (1024,292), "mobile": (500,392)}
THEMES = {
    "dark": {
        "background": (18, 19, 32), "glow": (32, 39, 67), "ink": (245, 244, 253),
        "muted": (174, 182, 207), "line": (68, 77, 114), "chip": (29, 34, 53),
        "studio": (29, 34, 58), "shadow": (18, 23, 40), "edge": (65, 77, 117),
        "frame": (37, 45, 70), "bevel": (88, 98, 142), "screen": (15, 26, 45),
        "teal": (113, 231, 207), "iris": (175, 166, 255), "lamp": (255, 199, 144),
        "wood": (111, 76, 80), "wood_lit": (178, 128, 119), "floor": (31, 35, 54),
    },
    "light": {
        "background": (244, 244, 253), "glow": (227, 233, 252), "ink": (25, 30, 58),
        "muted": (60, 67, 102), "line": (172, 181, 219), "chip": (233, 238, 251),
        "studio": (216, 225, 250), "shadow": (165, 176, 214), "edge": (132, 143, 191),
        "frame": (124, 138, 187), "bevel": (190, 201, 237), "screen": (34, 48, 80),
        "teal": (120, 236, 208), "iris": (183, 166, 255), "lamp": (209, 137, 77),
        "wood": (144, 104, 100), "wood_lit": (192, 154, 142), "floor": (201, 211, 240),
    },
}

with Image.open(ROOT / "character-wave.png") as original:
    strip = original.convert("RGBA")
    if strip.size != (1152,56):
        raise ValueError("Expected the portfolio sprite sheet with 24 frames of 48×56.")
    WAVE = [strip.crop((index*48,0,(index+1)*48,56)) for index in range(24)]


def mix(a, b, amount):
    amount = max(0, min(1, amount))
    return tuple(round(x+(y-x)*amount) for x,y in zip(a,b))


def smooth(start, end, value):
    fraction = max(0,min(1,(value-start)/(end-start)))
    return fraction*fraction*(3-2*fraction)


@lru_cache(maxsize=None)
def font(size,bold=False):
    return ImageFont.truetype(str(FONTS / ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")),size)


@lru_cache(maxsize=None)
def background(width,height,theme):
    p=THEMES[theme]
    cx,cy=width*.77,height*.53
    pixels=[
        mix(p["background"],p["glow"], max(0,1-math.hypot((x-cx)/(width*.69),(y-cy)/(height*.8))))
        for y in range(height) for x in range(width)
    ]
    image=Image.new("RGB",(width,height))
    image.putdata(pixels)
    return image


def monitor(draw,p,area,lit):
    x,y,width,height=area
    draw.rectangle((x+1,y+1,x+width+1,y+height+2),fill=p["shadow"])
    draw.polygon(((x,y),(x+width-2,y),(x+width,y+2),(x+width,y+height),(x+2,y+height),(x,y+height-2)),fill=p["frame"])
    draw.line((x+2,y+1,x+width-3,y+1),fill=p["bevel"])
    draw.rectangle((x+3,y+4,x+width-3,y+height-5),fill=mix(p["screen"],p["iris"],.07*lit))
    draw.point((x+width-5,y+height-2),fill=mix(p["edge"],p["teal"],lit))
    draw.rectangle((x+width//2-2,y+height+1,x+width//2+2,y+height+6),fill=p["frame"])
    draw.rectangle((x+width//2-9,y+height+6,x+width//2+9,y+height+7),fill=p["bevel"])


def code_screen(draw,p,lit,time):
    if lit<=.02:
        return
    draw.line((91,49,135,49),fill=mix(p["screen"],p["iris"],.56*lit))
    for index,(indent,length) in enumerate(((0,25),(3,34),(3,25),(6,21),(3,30),(0,19))):
        reveal = smooth(.52+index*.17,.78+index*.17,time)
        start=95+indent
        end=start+round(length*reveal)
        color=mix(p["screen"], p["teal"] if index%3 else p["iris"],lit*.82)
        y=54+index*3
        draw.line((91,y,92,y),fill=mix(p["screen"],p["iris"],lit*.52))
        if end>start:
            draw.line((start,y,end,y),fill=color)
            if end-start>12:
                draw.line((start+9,y,start+11,y),fill=p["screen"])
    if .8<time<4.2 and int(time*4)%2==0:
        draw.rectangle((124,70,126,72),fill=mix(p["screen"],p["teal"],lit))


def graph_screen(draw,p,lit,time):
    off=p["screen"]
    muted=mix(off,p["iris"],lit*.52)
    graph=((160,63),(168,63),(172,58),(177,67),(183,56),(189,62),(197,62))
    if lit<=.02:
        return
    draw.line(graph,fill=muted)
    for x in (161,173,185,197):
        for y in (54,59,64,69):
            draw.point((x,y),fill=mix(off,p["bevel"],lit*.53))
    index=int(max(0,time-1.0)*9)%len(graph)
    x,y=graph[index]
    draw.rectangle((x-1,y-1,x+1,y+1),fill=mix(off,p["teal"],lit))
    draw.line((161,71,180,71),fill=mix(off,p["iris"],lit*.61))


def workstation(theme,time,still=False,*,cycle=None):
    p=THEMES[theme]
    scene=Image.new("RGBA",(218,134))
    draw=ImageDraw.Draw(scene)
    lit=1 if still else smooth(.48,1.30,time)
    warm=.92 if still else .20+.78*smooth(.28,.92,time)
    code_time=3.8 if still else time
    graph_time=2.1 if still else time
    if cycle and not still:
        phase=time/cycle
        glow=.5-.5*math.cos(math.tau*phase)
        lit=.72+.28*glow
        warm=.58+.35*glow
        code_time=2.0+.8*glow
        graph_time=1+(phase*14+.06)/9

    # The studio uses a strict one-pixel grid before the scene is scaled.
    draw.polygon(((18,12),(199,12),(211,23),(211,110),(198,122),(25,122),(11,111),(11,25)),
                 fill=p["studio"])
    draw.line(((29,16),(195,16),(207,26),(207,106)),fill=p["edge"])
    draw.line(((17,32),(17,108),(27,118),(197,118)),fill=p["edge"])
    for x,y in ((23,24),(195,24),(23,111),(195,111)):
        draw.rectangle((x,y,x+2,y+2),fill=p["bevel"])

    draw.rectangle((68,24,194,88),fill=mix(p["studio"],p["screen"],.37))
    draw.rectangle((71,27,191,85),outline=p["edge"])
    draw.line((73,30,188,30),fill=p["bevel"])
    draw.line((93,28,93,85),fill=p["edge"])
    draw.line((177,28,177,85),fill=p["edge"])
    for x,y in ((76,35),(84,61),(107,33),(126,35),(153,33),(173,67),(183,42)):
        draw.point((x,y),fill=mix(p["studio"],p["iris"],.55))
    for x in (31,41,51):
        draw.line((x,34,x,82),fill=mix(p["studio"],p["edge"],.46))
    draw.line((23,38,53,38),fill=p["edge"])
    draw.rectangle((26,31,34,37),fill=p["frame"])
    draw.rectangle((36,27,43,37),fill=p["bevel"])
    draw.rectangle((45,31,52,37),fill=p["frame"])
    draw.point((31,33),fill=p["iris"])

    draw.polygon(((10,100),(206,100),(213,111),(199,123),(29,123),(7,112)),fill=p["floor"])
    draw.line((13,105,207,105),fill=p["edge"])
    draw.line((13,112,208,112),fill=mix(p["floor"],p["bevel"],.42))
    for start,end in ((32,27),(65,59),(101,100),(135,142),(171,184),(197,211)):
        draw.line((start,100,end,123),fill=mix(p["floor"],p["edge"],.49))
    draw.polygon(((60,118),(83,110),(198,110),(206,116),(194,121),(93,123)),fill=mix(p["floor"],p["shadow"],.58))

    # Bench, drawers, and two offset displays.
    draw.polygon(((68,83),(192,83),(203,90),(64,90)),fill=p["wood_lit"])
    draw.rectangle((64,91,202,94),fill=p["wood"])
    draw.line((66,91,198,91),fill=mix(p["wood_lit"],p["lamp"],.2*warm))
    draw.rectangle((72,95,76,113),fill=p["frame"])
    draw.rectangle((181,95,196,113),fill=p["frame"])
    draw.line((185,101,193,101),fill=p["bevel"])
    draw.line((185,106,193,106),fill=p["bevel"])
    draw.point((192,104),fill=p["teal"])
    monitor(draw,p,(87,43,55,34),lit)
    monitor(draw,p,(155,48,45,29),lit)
    code_screen(draw,p,lit,code_time)
    graph_screen(draw,p,lit,graph_time)

    draw.polygon(((100,86),(128,86),(133,89),(98,89)),fill=p["shadow"])
    for x in range(102,128,3):
        draw.point((x,87),fill=p["bevel"])
    draw.point((134,87),fill=p["teal"])
    draw.rectangle((145,86,149,88),fill=p["frame"])
    draw.line((147,86,147,87),fill=p["bevel"])

    # The lamp's direct light reaches the desk in three rasterized falloffs.
    draw.polygon(((74,58),(86,58),(96,83),(69,83)),fill=mix(p["studio"],p["lamp"],.13*warm))
    draw.polygon(((77,58),(84,58),(89,81),(73,81)),fill=mix(p["studio"],p["lamp"],.25*warm))
    draw.line((76,58,76,83),fill=p["bevel"],width=2)
    draw.polygon(((72,58),(76,51),(84,51),(89,58)),fill=mix(p["edge"],p["lamp"],warm*.83))
    draw.line((72,58,88,58),fill=mix(p["frame"],p["lamp"],warm))
    draw.rectangle((70,83,84,85),fill=p["edge"])
    draw.point((198,89),fill=mix(p["wood"],p["lamp"],warm))

    wave_index=10 if still else max(0,min(23,int((time-1.05)*12)))
    if cycle and wave_index>=23:
        wave_index=0
    draw.ellipse((35,111,75,119),fill=mix(p["floor"],p["shadow"],.65))
    scene.alpha_composite(WAVE[wave_index],(33,63))
    return scene


def render(size,theme,time,still=False):
    width,height=size
    p=THEMES[theme]
    mobile=width<900
    image=background(width,height,theme).copy()
    studio=workstation(theme,time,still)
    studio=studio.resize((436,268),Image.Resampling.NEAREST)
    x,y=(32,131) if mobile else (548,13)
    image.paste(studio,(x,y),studio)
    draw=ImageDraw.Draw(image)
    text_x,text_y=(28,27) if mobile else (54,79)
    draw.text((text_x,text_y),"Gaspar Bonari",font=font(43 if mobile else 60,True),fill=p["ink"])
    role_top=text_y+(55 if mobile else 72)
    draw.text((text_x+1,role_top),"Senior Full-Stack Developer · Remote",font=font(19 if mobile else 22),fill=p["ink"])
    draw.text((text_x+1,role_top+27),"Software architecture · Technical leadership",font=font(13 if mobile else 16),fill=p["muted"])
    pill_font=font(12)
    left=text_x+1
    for label in ("React","TypeScript","Node.js","Python","SQL","Docker"):
        width_text=pill_font.getlength(label)
        top=role_top+50
        draw.rounded_rectangle((left,top,left+width_text+16,top+22),radius=11,fill=p["chip"],outline=p["line"])
        draw.text((left+8,top+3),label,font=pill_font,fill=p["muted"])
        left+=width_text+22
    draw.rounded_rectangle((1,1,width-2,height-2),radius=17,outline=p["line"],width=1)
    return image


def main():
    OUTPUT.mkdir(parents=True,exist_ok=True)
    for layout,size in SIZES.items():
        for theme in THEMES:
            target=f"{layout}-{theme}"
            frames=[render(size,theme,i*FRAME_MS/1000) for i in range(FRAME_COUNT)]
            frames[0].save(
                OUTPUT / f"{target}-motion.webp",save_all=True,append_images=frames[1:],
                duration=[FRAME_MS]*(FRAME_COUNT-1)+[260],loop=1,lossless=True,method=5,minimize_size=True,
            )
            render(size,theme,2.3,True).save(OUTPUT / f"{target}-still.webp",lossless=True,method=5)
            print(layout,theme,flush=True)


if __name__=="__main__":
    main()
