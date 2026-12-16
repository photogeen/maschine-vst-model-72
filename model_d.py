"""Model-D panel renderer for the 480 x 237 Lab content areas."""
from functools import lru_cache
from math import sin,cos,radians
from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageFilter
from params import params,pages,spec,norm,presets,Path

ASSETS=Path('artwork/worn')
CREAM='#f4f0e2'
AMBER='#ff904d'
S=3
AA=Image.Resampling.LANCZOS
GROUPS=[
 ('PERFORMANCE','FILTER & OUTPUT'),
 ('OSCILLATOR BANK','FREQUENCY & WAVEFORM'),
 ('OSCILLATORS 1 & 2','OSCILLATOR 3 & NOISE'),
 ('FILTER CONTROL','FILTER CONTOUR'),
 ('GLIDE & CONTOUR','LOUDNESS CONTOUR'),
 ('CONTROLLERS','MODULATION'),
 ('FEEDBACK & PRIORITY','OUTPUT'),
 ('STEREO FIELD','VOICE CHARACTER')]
NAMES={12:'OSC 2 FREQ',15:'OSC 3 FREQ',19:'EXT INPUT',44:'GLIDE',45:'DECAY',
       35:'ATTACK',36:'DECAY',37:'F SUSTAIN',38:'ATTACK',39:'DECAY',40:'SUSTAIN',
       59:'OUT TO EXT',5:'GLIDE TIME',34:'CONTOUR',30:'KEYBOARD 1',31:'KEYBOARD 2',
       47:'BEND RANGE',8:'OSC 3 CTRL',28:'FILTER MODE',49:'DRIVE (dB)',50:'LEVEL (dB)'}
@lru_cache(None)
def asset(name):
    return Image.open(ASSETS/(name+'.png')).convert('RGBA')

@lru_cache(None)
def font(n):
    return ImageFont.truetype(str(ASSETS/'Jost-600-Semi.ttf'),n*S)

def text(d,x,y,s,n,color=CREAM,width=112,anchor='mm'):
    while font(n).getlength(s)>width*S:n-=1
    d.text((round(x*S),round(y*S)),s,font=font(n),fill=color,anchor=anchor)

def stamp(bg,part,x,y,w,h):
    img=asset(part).resize((w*S,h*S),AA)
    bg.paste(img,(x*S,y*S),img)

def line(d,xy,color=CREAM,w=1):
    d.line([(round(x*S),round(y*S)) for x,y in xy],fill=color,width=round(S*w))

def xy(x,y,r,angle):
    return (x+r*sin(radians(angle)),y-r*cos(radians(angle)))

def scale(d,x,i):
    a,b,opts=spec(i)
    if i==0 or len(opts)==3:
        for dy,s in zip([-25,0,25] if len(opts)==3 else [-25,25],reversed(opts)):
            text(d,x+21,124+dy,s.upper(),10,width=36,anchor='lm')
        return
    if len(opts)==2:
        for dx,s in zip([-27,27],opts):
            text(d,x+dx,151,s.upper(),10,width=39)
        return
    if len(opts)==6:
        waves=[[(0,1),(.5,0),(1,1)],[(0,1),(.5,0),(.5,.6),(1,1)],[(0,1),(1,0),(1,1)]]
        if i==16:waves[1]=[(0,1),(0,0),(1,1)]
        for f in [.5,.32,.16]:waves.append([(0,1),(0,0),(f,0),(f,1),(1,1)])
        for j in range(6):
            t=-112.5+45*j
            line(d,[xy(x,124,r,t) for r in (34,39)],w=1.6)
            cx,cy=xy(x,124,48,t)
            if 'waveform' in params[i]['key']:
                line(d,[(cx+12*(u-.5),cy+7*(v-.5)) for u,v in waves[j]],w=1.3)
            else:text(d,cx,cy,opts[j],11)
        return
    n={72:18,2:8,49:12}.get(i,10)
    for j in range(n+1):
        angle=-150+300*j/n
        major=j in (0,n//2,n)
        line(d,[xy(x,124,r,angle) for r in (32,40 if major else 38)],w=1.8 if major else 1.4)
        if major:
            value=a+(b-a)*j/n
            if i==72:value+=1
            if i==47:value=round(value,2)
            cx,cy=xy(x,124,48,angle)
            text(d,cx,cy,f'{value:g}',11)

@lru_cache(None)
def frame(part,position):
    canvas=Image.new('RGBA',(66*S,66*S))
    if part in ('knob','knob-big','pointer'):
        diameter=66 if part=='pointer' else 61
        angle=position*(225 if part=='pointer' else 300)
        img=asset(part).rotate(-angle,resample=Image.Resampling.BICUBIC)
        img=img.resize((diameter*S,diameter*S),AA)
        pos=((66*S-img.width)//2,(66*S-img.height)//2)
    elif part=='toggle':
        img=asset('toggle-'+position).resize((36*S,59*S),AA)
        pos=(7*S,4*S)
    else:
        img=asset('rocker-orange' if part=='orange' else 'rocker-blue')
        if part=='ivory':
            ivory=ImageOps.colorize(ImageOps.grayscale(img),'#171615','#fffbe1',blackpoint=10,whitepoint=146)
            ivory.putalpha(img.getchannel('A'))
            img=ivory
        if position:img=ImageOps.mirror(img)
        img=img.resize((64*S,25*S),AA)
        pos=(S,21*S)
        lamp=asset('jewel').resize((12*S,12*S),AA)
        if not position:
            lamp=lamp.point([int(j*.4) for j in range(256)]*3+list(range(256)))
        canvas.alpha_composite(lamp,(27*S,51*S))
        if position:
            glow=Image.new('RGBA',canvas.size)
            ImageDraw.Draw(glow).ellipse((27*S,51*S,39*S,63*S),fill=(255,45,9,180))
            canvas.alpha_composite(glow.filter(ImageFilter.GaussianBlur(3*S)))
            lens=ImageDraw.Draw(canvas)
            lens.ellipse((29*S,53*S,37*S,61*S),fill='#ff3212')
            lens.ellipse((30*S,54*S,33*S,57*S),fill='#fff3c8')
    shadow=Image.new('RGBA',canvas.size)
    shadow.paste((0,0,0,170),(pos[0]+S,pos[1]+2*S,pos[0]+S+img.width,pos[1]+2*S+img.height),img)
    canvas.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(1.6*S)))
    canvas.alpha_composite(img,pos)
    return canvas.resize((66,66),AA)

def strip(i):
    out=Image.new('RGBA',(66,4224))
    opts=spec(i)[2]
    for f in range(64):
        v=f/63
        if i==0 or len(opts)==3:
            part='toggle'
            value=('down','mid','up')[round(v*2)] if len(opts)==3 else ('down','up')[round(v)]
        elif len(opts)==2:
            part='orange' if i in (7,8,28,29,30,31,59) else 'ivory' if i in (44,45,71) else 'blue'
            value=round(v)
        elif len(opts)==6:
            part='pointer'
            value=round(v*5)/5-.5
        else:
            part='knob-big' if i in (12,15,32,41) else 'knob'
            steps={2:8,72:18}.get(i,63)
            value=round(v*steps)/steps-.5
        out.paste(frame(part,value),(0,f*66))
    return out

@lru_cache(None)
def background(side):
    face=Image.open(ASSETS/'face.png')
    face=ImageOps.colorize(face,'#141311','#6c6862')
    bg=face.crop((0,side*506,1024,side*506+506)).resize((480*S,237*S),AA)
    top=asset('walnut').crop((0,side*180,1400,side*180+112))
    bg.paste(top.resize((480*S,38*S),AA),(0,0))
    bg.paste(asset('walnut').crop((0,510,1400,555)).resize((480*S,15*S),AA),(0,222*S))
    d=ImageDraw.Draw(bg)
    for y,c in [(36,'#321f15'),(37,'#100c09'),(38,'#080706'),(220,'#080706'),(222,'#9b7958')]:
        line(d,[(0,y),(480,y)],c)
    for x in [0,476]:
        for dx,c in enumerate(['#645f54','#eee9dc','#bbb9b0','#68645c']):
            line(d,[(x+dx,39),(x+dx,220)],c)
    for x in [9,459]:stamp(bg,'screw',x,13,12,12)
    return bg

def render(pic,label):
    for page,(_,row) in enumerate(pages,1):
        key=f'model72p{page}'
        preview=Image.new('RGB',(960,237))
        for side in range(2):
            sideName=['Left','Right'][side]
            fn=key+'-'+sideName.lower()
            bg=background(side).copy()
            d=ImageDraw.Draw(bg)
            stamp(bg,'plate',29,4,125,28)
            text(d,91,17,'MODEL–72' if not side else f'PAGE   {page:02} / 08',17)
            stamp(bg,'plate',165,4,285,28)
            text(d,308,17,GROUPS[page-1][side],16,width=270)
            tiles=[]
            for c,i in enumerate(row[side*4:side*4+4]):
                x=60+c*120
                text(d,x,53,NAMES.get(i,params[i]['name'].upper()),15,width=107)
                scale(d,x,i)
                d.rounded_rectangle(((x-55)*S,188*S,(x+55)*S,218*S),radius=4*S,fill='#070706',outline='#574738',width=S)
                stamp(bg,'display-glass',x-52,191,104,24)
                tile=strip(i)
                filename='model72-'+params[i]['key']
                tile.save(pic/(filename+'.png'))
                label('Knob'+str(1+side*4+c),key,filename,True)
                val=norm(i,presets[0]['values'])
                f=round(63*val)
                lo,hi,opts=spec(i)
                v=lo+val*(hi-lo)
                value=opts[round(v)] if opts else str(round(v)) if i==2 else f'{v:.2f}'
                tiles.append((x,tile.crop((0,66*f,66,66*f+66)),value))
            if page==8 and side:
                stamp(bg,'plate',263,94,191,60)
                text(d,358,122,'MODEL–72',24,width=180)
            bg.resize((480,237),AA).save(pic/(fn+'.png'))
            label('Background'+sideName,key,fn)
            for x,t,value in tiles:
                text(d,x,203,value,15,AMBER,width=104)
            screen=bg.resize((480,237),AA)
            for x,t,_ in tiles:screen.paste(t,(x-33,91),t)
            preview.paste(screen,(side*480,0))
        preview.save(f'preview-{page}.png')
