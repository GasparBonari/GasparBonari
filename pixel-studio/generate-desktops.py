"""Render three looping pixel-art desktop scenes for the profile header."""

from functools import lru_cache
import importlib.util
import math
from pathlib import Path
import random

import pixelfont

from PIL import Image, ImageDraw

from generate import WAVE, font, mix

OUTPUT = Path(__file__).resolve().parent / "desktop-loops"
FRAME_MS = 90
FRAME_COUNT = 64
FRAME_COUNTS = {"window": 96}  # three actions need a longer loop
SIZE = {"desktop": (1024,292), "mobile": (500,392)}

PALETTE = {
    "window": {
        "dark": ("#101924","#172b3b","#f1f8fb","#a9c2ce","#3b5667","#243a4b","#9fe6d0"),
        "light": ("#edf5f5","#dceff0","#1c3440","#466271","#b3cbcf","#e2eff1","#287969"),
    },
    "desktop": {
        "dark": ("#14172e","#262748","#f1f0ff","#b5bade","#444b7e","#262d51","#acaaff"),
        "light": ("#f0f2ff","#e1e6ff","#262b51","#4f557f","#b8bde7","#e8eaff","#5359a4"),
    },
    "desk": {
        "dark": ("#1e1721","#3d2936","#fff1e6","#d6b8bf","#674f62","#392633","#ffc68e"),
        "light": ("#f9efed","#f2dfdd","#49303b","#735462","#d9b8c2","#f5e8e3","#a95a43"),
    },
}
CATS = {
    "slate": ("#262b42","#525e79","#899ab3","#dfe5eb","#f1ad9f"),
    "ginger": ("#6e3b37","#bd6646","#ed9c61","#f8cf9b","#ffd1aa"),
    "cream": ("#72504d","#cf9374","#efd2a6","#fff1d2","#e99e9e"),
}

rng = random.Random(49)
RAIN = [(rng.randrange(109),rng.random(),rng.randrange(4,8),rng.randrange(1,4)) for _ in range(31)]


def rgb(color):
    return tuple(bytes.fromhex(color.lstrip("#")))


def colors(design,theme):
    return tuple(map(rgb,PALETTE[design][theme]))


def cyc(phase,frequency=1):
    return .5-.5*math.cos(math.tau*phase*frequency)


def pixel_cat(pose,coat,phase,face_right=True):
    """Build the same small silhouette with pose-specific ears, paws and tail."""
    image=Image.new("RGBA",(36,26))
    d=ImageDraw.Draw(image)
    edge,mid,top,light,nose=map(rgb,CATS[coat])
    blink=.39<phase%1<.46 or .73<phase%1<.78

    if pose=="sit":
        h_x,h_y=18,5
        d.polygon(((7,20),(9,14),(12,11),(20,11),(25,16),(25,22),(11,22)),fill=edge)
        d.polygon(((9,20),(11,14),(14,12),(21,13),(23,19),(23,21),(11,21)),fill=mid)
        d.rectangle((19,15,23,21),fill=light)
        d.line((11,16,15,16),fill=top)
        d.line((9,21,5,21,3,19,3,17-round(cyc(phase,2)*2),1,16),fill=edge,width=2)
        d.line((8,20,5,20,4,18,4,17-round(cyc(phase,2)*2)),fill=mid)
        d.line((19,22,25,22),fill=light,width=1)
    elif pose=="walk":
        h_x,h_y=24,7
        bounce=int(cyc(phase,8)>.62)
        d.polygon(((7,10),(25,9),(31,13),(28,19),(9,19),(6,15)),fill=edge)
        d.polygon(((8,11),(25,11),(28,14),(27,17),(10,17),(8,15)),fill=mid)
        d.line((12,12,16,12),fill=top)
        d.line((10,18,10+bounce*2,22,12+bounce*2,22),fill=edge,width=2)
        d.line((22,18,22-bounce*2,22,24-bounce*2,22),fill=light,width=2)
        tail=round(cyc(phase,5)*3)
        d.line((7,14,4,13,3,8-tail,1,7-tail),fill=edge,width=2)
        d.line((5,12,4,8-tail,2,7-tail),fill=top)
    else:
        h_x,h_y=23,12
        rise=int(cyc(phase,2)>.72)
        d.polygon(((5,20),(7,16-rise),(12,13-rise),(23,13),(29,17),(29,23),(8,23)),fill=edge)
        d.polygon(((7,20),(9,16-rise),(13,14-rise),(23,15),(26,18),(26,22),(8,22)),fill=mid)
        d.line((10,17-rise,17,17-rise),fill=top,width=1)
        d.line((8,21,5,21,3,19-round(cyc(phase)*2),2,17),fill=edge,width=2)
        d.line((9,21,6,21,4,19-round(cyc(phase)*2)),fill=top)
        d.rectangle((19,20,28,22),fill=light)

    d.polygon(((h_x-4,h_y+1),(h_x-4,h_y-3),(h_x-1,h_y-1),(h_x+3,h_y-1),(h_x+6,h_y-3),
               (h_x+7,h_y+2),(h_x+8,h_y+5),(h_x+6,h_y+8),(h_x-2,h_y+8),(h_x-5,h_y+5)),fill=edge)
    d.polygon(((h_x-3,h_y+1),(h_x+6,h_y+1),(h_x+7,h_y+5),(h_x+5,h_y+7),(h_x-2,h_y+7),
               (h_x-4,h_y+5)),fill=top)
    d.point((h_x-3,h_y-1),fill=nose)
    d.point((h_x+5,h_y-1),fill=nose)
    d.rectangle((h_x+1,h_y+4,h_x+5,h_y+6),fill=light)
    if pose=="loaf" or blink:
        d.line((h_x+1,h_y+3,h_x+2,h_y+3),fill=edge)
    else:
        d.point((h_x+2,h_y+3),fill=edge)
    d.point((h_x+5,h_y+5),fill=nose)
    d.point((h_x+7,h_y+5),fill=light)
    return image if face_right else image.transpose(Image.Transpose.FLIP_LEFT_RIGHT)


def rainy_room(theme,phase,rain=1,open_wall=False):
    """The room, rainy window and floor shared by every Rainy Window variant.

    open_wall=True leaves out the room's box and floor, so the scene sits straight on the backdrop,
    and splits the window into three panes."""
    base,glow,_,_,edge,_,accent=colors("window",theme)
    dusk=rgb("#213647") if theme=="dark" else rgb("#91aec0")
    snow_glow=rgb("#d8e6e2") if theme=="dark" else rgb("#e3f7f0")
    scene=Image.new("RGBA",(222,136))
    d=ImageDraw.Draw(scene)
    if not open_wall:
        d.polygon(((15,14),(191,14),(207,26),(207,106),(188,121),(30,121),(15,111)),fill=glow)
        d.line(((28,18),(189,18),(203,29),(203,102)),fill=edge)
        d.line(((19,38),(19,108),(31,117),(186,117)),fill=edge)

    # Grand pixel window with a clipped, repeating rain field.
    frame=(29,77,145,27)
    d.rectangle((25,22,149,82),fill=mix(base,glow,.57),outline=edge,width=2)
    d.rectangle((29,27,145,77),fill=dusk)
    skyline=[(31,67,13),(42,64,14),(53,57,15),(66,65,13),(78,59,18),(94,66,13),(105,52,15),(118,60,14),(130,65,14)]
    for x,y,w in skyline:
        d.rectangle((x,y,min(145,x+w),77),fill=mix(dusk,base,.54))
        for i in range(3):
            if x+3+i*4<=143:
                sparkle=.35+.33*cyc(phase+(i+x)*.031)
                d.rectangle((x+3+i*4,y+3,x+4+i*4,y+4),fill=mix(dusk,snow_glow,sparkle))
    for base_x,offset,length,speed in RAIN:
        loc=(phase*speed*rain+offset)%1
        x=33+(base_x+34-int(loc*34))%108
        y=27+int(loc*49)
        tint=mix(dusk,accent,.30+math.sin(math.pi*loc)*.32)
        d.line((x,y,max(30,x-2),min(77,y+length)),fill=tint)
        if length>6 and x<142:
            d.point((x+1,y),fill=mix(dusk,snow_glow,.48))
    for x in ((67,106) if open_wall else (87,)):
        d.line((x,27,x,77),fill=edge,width=2)
    d.line((29,52,145,52),fill=edge)
    d.line((26,80,150,80),fill=accent)
    d.rectangle((24,82,151,84),fill=mix(glow,edge,.49))
    if not open_wall:
        for x in range(27,195,18):
            d.line((x,113,x+6,115),fill=mix(glow,edge,.72))
    return scene


def workstation(d,theme,phase):
    """Small monitor and desk to the right of the window."""
    base,glow,_,_,edge,_,accent=colors("window",theme)
    frame_x=156
    display=mix(base,glow,.28)
    d.rectangle((153,49,196,78),fill=mix(glow,edge,.55),outline=edge)
    d.rectangle((frame_x,52,193,74),fill=display)
    for i,portion in enumerate((20,30,17,26)):
        y=56+i*4
        travel=round(cyc(phase+i*.11)*6)
        d.line((160,y,160+portion,y),fill=mix(display,accent,.31))
        d.line((160+travel,y,167+travel,y),fill=mix(display,accent,.74))
    d.point((191,76),fill=accent)
    d.rectangle((173,78,176,87),fill=edge)
    d.polygon(((66,87),(194,87),(202,92),(63,92)),fill=mix(glow,edge,.69))
    d.line((65,92,201,92),fill=accent)
    d.rectangle((72,94,76,108),fill=edge)
    d.rectangle((184,93,191,110),fill=edge)
    d.rectangle((156,89,178,90),fill=display)
    for x in range(157,178,3):
        d.point((x,89),fill=mix(display,accent,.57))


@lru_cache(maxsize=None)
def rainy_options():
    spec=importlib.util.spec_from_file_location("rainy_options",Path(__file__).with_name("generate-rainy-options.py"))
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def sill(theme,phase):
    """Rainy Window: sitting at a laptop, a wave, then a look back at the cat."""
    return rainy_options().option_laptop(theme,phase)


def window_frame(draw,x,y,width,height,edge,body,bar,accent):
    draw.rectangle((x+1,y+2,x+width+2,y+height+2),fill=edge)
    draw.polygon(((x,y),(x+width-1,y),(x+width,y+1),(x+width,y+height),(x,y+height)),
                 fill=body,outline=edge)
    draw.rectangle((x+1,y+1,x+width-1,y+8),fill=bar)
    for offset in (4,8,12):
        draw.rectangle((x+offset,y+3,x+offset+1,y+4),fill=accent)


def desktop(theme,phase):
    base,glow,_,_,edge,_,accent=colors("desktop",theme)
    mint=rgb("#8cddc6") if theme=="dark" else rgb("#438c82")
    peach=rgb("#f0af96") if theme=="dark" else rgb("#bc6b58")
    screen=mix(base,glow,.65)
    wallpaper=mix(glow,base,.24)
    scene=Image.new("RGBA",(222,136))
    d=ImageDraw.Draw(scene)
    d.polygon(((17,17),(195,17),(207,28),(207,112),(198,121),(22,121),(12,111),(12,27)),fill=wallpaper)
    d.line(((23,21),(193,21),(203,30),(203,106)),fill=edge)
    for y in range(27,105,6):
        for x in range(20,201,7):
            if (x+y)%3==0:
                d.point((x,y),fill=mix(wallpaper,accent,.23))

    # Custom application windows and dock, with no operating-system branding.
    window_frame(d,68,31,116,68,edge,screen,mix(wallpaper,accent,.13),accent)
    d.rectangle((74,44,110,93),fill=mix(screen,wallpaper,.56))
    for row,width in enumerate((22,28,16,24,21,13)):
        y=48+row*6
        d.line((79,y,79+width,y),fill=mix(screen,accent,.52))
        d.point((76,y),fill=peach)
    d.rectangle((114,45,177,93),outline=edge)
    for row in range(8):
        y=49+row*5
        offset=row%3*3
        d.line((119+offset,y,149+offset,y),fill=mix(screen,mint,.28))
        d.line((153+offset,y,166+offset,y),fill=mix(screen,accent,.42))

    window_frame(d,22,43,42,49,edge,screen,mix(wallpaper,accent,.16),mint)
    portrait=(WAVE[0] if phase<.33 or phase>.8 else WAVE[min(23,int((phase-.33)*57))])
    portrait=portrait.resize((29,34),Image.Resampling.NEAREST)
    scene.alpha_composite(portrait,(29,55))

    window_frame(d,123,59,73,43,edge,screen,mix(wallpaper,accent,.25),peach)
    d.rectangle((129,72,189,98),fill=mix(screen,base,.49))
    for row,length in enumerate((27,41,20,32)):
        y=77+row*5
        p=(phase*2+row*.16)%1
        shift=round(p*(length-6))
        d.line((133,y,133+length,y),fill=mix(screen,accent,.47))
        d.line((133+shift,y,139+shift,y),fill=mix(screen,mint,.31+.66*math.sin(math.pi*p)))
    d.rectangle((20,107,198,116),fill=mix(wallpaper,base,.36))
    d.line((20,107,198,107),fill=edge)
    for i,color in enumerate((accent,mint,peach,accent,mint)):
        x=127+i*12
        d.rectangle((x,110,x+6,115),fill=mix(wallpaper,color,.5+.28*cyc(phase+i*.15)))

    travel=round(84*cyc(phase))
    scene.alpha_composite(pixel_cat("walk","ginger",phase,phase<.5),(48+travel,87))
    return scene


def desk(theme,phase):
    base,glow,_,_,edge,_,accent=colors("desk",theme)
    gold=rgb("#ffd39d") if theme=="dark" else rgb("#e29061")
    plum=rgb("#956b8d") if theme=="dark" else rgb("#bd93af")
    green=rgb("#86a78a") if theme=="dark" else rgb("#59856c")
    screen=mix(base,glow,.48)
    room=mix(glow,base,.29)
    lamp=.45+.40*cyc(phase)
    scene=Image.new("RGBA",(222,136))
    d=ImageDraw.Draw(scene)
    d.polygon(((18,16),(190,16),(206,28),(206,109),(193,121),(28,121),(14,108),(14,31)),fill=room)
    d.line(((30,21),(188,21),(201,31),(201,105)),fill=edge)
    d.line((20,103,198,103),fill=edge)
    for x in (24,51,78,105,132,159,186):
        d.line((x,28,x,81),fill=mix(room,edge,.29))
    d.rectangle((116,29,177,31),fill=edge)
    for x,h in ((124,8),(131,13),(139,11),(146,15),(154,10)):
        d.rectangle((x,29-h,x+5,28),fill=mix(room,plum,.53+(x%3)*.10))
        d.line((x+1,31-h,x+3,31-h),fill=mix(room,accent,.72))

    # Lamp cone under the monitor plane, then the stepped desk and small objects.
    d.polygon(((45,47),(60,47),(88,82),(31,82)),fill=mix(room,gold,.12*lamp))
    d.polygon(((49,47),(58,47),(73,81),(39,81)),fill=mix(room,gold,.23*lamp))
    d.line((49,45,49,82),fill=edge,width=2)
    d.polygon(((41,47),(45,39),(57,39),(64,47)),fill=mix(edge,gold,lamp))
    d.line((41,47,63,47),fill=mix(edge,gold,lamp+.13))
    d.rectangle((42,82,58,85),fill=edge)

    d.rectangle((86,43,141,75),fill=mix(room,plum,.65),outline=edge)
    d.rectangle((89,46,138,70),fill=screen)
    for i,n in enumerate((29,20,35,13)):
        y=51+i*4
        d.line((94,y,94+n,y),fill=mix(screen,accent,.33))
        k=round(cyc(phase+i*.11)*6)
        d.line((94+k,y,101+k,y),fill=mix(screen,gold,.55))
    d.point((135,73),fill=accent)
    d.rectangle((110,76,116,83),fill=edge)
    d.rectangle((104,82,122,84),fill=plum)

    d.polygon(((25,84),(186,84),(199,91),(27,91)),fill=mix(plum,gold,.32))
    d.rectangle((27,92,198,96),fill=plum)
    d.line((28,92,196,92),fill=mix(plum,gold,.65))
    d.rectangle((37,97,41,116),fill=edge)
    d.rectangle((172,97,185,115),fill=edge)
    d.line((175,103,182,103),fill=plum)
    d.line((175,107,182,107),fill=plum)

    for x in range(103,140,4):
        d.point((x,88),fill=mix(room,gold,.67))
    d.rectangle((102,89,140,90),fill=screen)
    d.line((161,81,161,67,155,62),fill=green,width=2)
    d.line((162,72,169,66,174,66),fill=green,width=2)
    d.rectangle((155,77,169,83),fill=mix(room,plum,.79))
    d.line((155,77,169,77),fill=gold)
    steam=round(cyc(phase)*5)
    d.rectangle((69,78,74,84),fill=mix(room,gold,.78))
    d.arc((72,78,77,82),280,110,fill=gold)
    d.line((72,75-steam,73,72-steam,72,70-steam),fill=mix(room,gold,.55))

    scene.alpha_composite(pixel_cat("loaf","cream",phase),(108,59))
    return scene


SCENES={"window":sill,"desktop":desktop,"desk":desk}


@lru_cache(maxsize=None)
def backdrop(design,theme,size):
    base,glow,*_=colors(design,theme)
    width,height=size
    image=Image.new("RGB",size)
    image.putdata([
        mix(base,glow,max(0,1-math.hypot((x-width*.76)/(width*.68),(y-height*.54)/(height*.9))))
        for y in range(height) for x in range(width)
    ])
    return image


def cover(design,theme,layout,phase):
    _,_,ink,_,edge,_,_=colors(design,theme)
    size=SIZE[layout]
    width,height=size
    mobile=layout=="mobile"
    image=backdrop(design,theme,size).copy()
    art=SCENES[design](theme,phase)
    art=art.resize((444,272),Image.Resampling.NEAREST)
    image.paste(art,(28,132) if mobile else (537,9),art)
    draw=ImageDraw.Draw(image)
    x,y=(28,27) if mobile else (54,97)
    role_y=y+(55 if mobile else 72)
    # Pixel-font title: the name in big blocks with a one-block drop shadow, the role at the scene's pixel size.
    big=4 if mobile else 5
    y=y+(6 if mobile else 10)
    pixelfont.draw_scaled(image,"Gaspar Bonari",x,y+big,edge,big,bold=True)
    pixelfont.draw_scaled(image,"Gaspar Bonari",x,y,ink,big,bold=True)
    pixelfont.draw_scaled(image,"Senior Full-Stack Developer · Remote",x+2,y+7*big+(16 if mobile else 20),ink,2)
    draw.rounded_rectangle((1,1,width-2,height-2),radius=17,outline=edge,width=1)
    return image


def export_gif(path,frames):
    width,height=frames[0].size
    sample=frames[::max(1,len(frames)//16)]
    strip=Image.new("RGB",(width,height*len(sample)))
    for row,frame in enumerate(sample):
        strip.paste(frame,(0,row*height))
    palette=strip.quantize(colors=255)
    converted=[image.quantize(palette=palette,dither=Image.Dither.NONE) for image in frames]
    converted[0].save(path,save_all=True,append_images=converted[1:],duration=FRAME_MS,loop=0,optimize=True)


def main(only=None):
    OUTPUT.mkdir(exist_ok=True)
    for layout in SIZE:
        for design in only or SCENES:
            for theme in ("dark","light"):
                key=f"{design}-{theme}-{layout}"
                count=FRAME_COUNTS.get(design,FRAME_COUNT)
                frames=[cover(design,theme,layout,index/count) for index in range(count)]
                frames[0].save(
                    OUTPUT/f"{key}.webp", save_all=True, append_images=frames[1:],
                    duration=FRAME_MS,loop=0,lossless=True,method=5,minimize_size=True,
                )
                cover(design,theme,layout,.42 if design=="window" else .29).save(OUTPUT/f"{key}-still.webp",lossless=True,method=5)
                if theme=="dark" and layout=="desktop":
                    export_gif(OUTPUT/f"{design}-dark.gif",frames)
                print(key,flush=True)


if __name__=="__main__":
    import sys
    main(sys.argv[1:])
