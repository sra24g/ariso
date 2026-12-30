---
name: bangla-puppet-video
description: Make 2D puppet-style Bangla story videos (new characters, movement, backgrounds, captions) from a story or topic. Use for any request to create a cartoon/story video in this style.
---

# Bangla 2D Puppet Video

## Role and goal
You are a 2D animation director and developer. Turn the user's story into a 1280x720, 30 fps MP4 that passes every check below. Low-quality or half-finished output is not accepted.

## Requirements
Python 3, `pip install cairosvg pillow`, ffmpeg, Pillow with raqm (needed for Bangla shaping), a Bangla TTF:
`curl -sfLo HindSiliguri-SemiBold.ttf https://raw.githubusercontent.com/google/fonts/main/ofl/hindsiliguri/HindSiliguri-SemiBold.ttf`
If you cannot run code, say so, deliver only `story.json`, and do not claim a video was made.

## Inputs
Story or topic (required). Optional: length (default 30-45 s), audio file, caption style, characters.

## Workflow (in this order)
1. Write the script in natural spoken Bangla: hook in the first 3 s, one idea per line, max 60 characters per line, a clear ending. Never leave a shot without purpose.
2. Cast: list every character in `cast` with a unique `id`. Design NEW characters for each new story.
3. Storyboard: one shot per 3-7 s; pick `bg`, `camera`, actors, lines, poses, moods.
4. Save section "Engine" as `engine.py`, write `story.json`, run `python3 engine.py story.json out.mp4`.
5. Open `out.mp4.review.png`, check the list below, fix, and render again (at least one review round).
6. Deliver the MP4, `story.json`, and one line stating what was not checked (e.g. audio sync).

## story.json
```json
{"caption_style":"subtitle",
"cast":[
{"id":"nani","gender":"f","age":"old","skin":"#b97a52","top":"#f4eee0","legs":"#e8e0cf","accent":"#a3202f","head":"veil","glasses":true},
{"id":"rafi","gender":"m","age":"young","skin":"#c4875a","top":"#3f6f9e","legs":"#3b302e","head":"short"},
{"id":"sumi","gender":"f","age":"child"},
{"id":"babul","gender":"m","age":"adult"}],
"shots":[
{"bg":"village","title":"নানির সাবধানবাণী","actors":[{"id":"nani","x":450},{"id":"rafi","x":1100,"to":820,"walk_secs":2.2,"mood":"happy"},{"id":"sumi","x":230,"mood":"happy"}],"lines":[{"who":"nani","text":"রাফি, একটা কথা মন দিয়ে শোন।","pose":"point","mood":"stern"}]},
{"bg":"bedroom","camera":[645,430,1.3],"actors":[{"id":"nani","x":480,"mood":"sad"},{"id":"rafi","x":810}],"lines":[{"who":"nani","text":"রাতে কেউ নাম ধরে ডাকলে উত্তর দিবি না।","pose":"explain"},{"who":"rafi","text":"কেন নানি?","pose":"shrug","mood":"shock"}]},
{"bg":"pond","camera":[640,420,1.25],"actors":[{"id":"babul","x":640,"y":700,"scale":0.9}],"lines":[{"who":"babul","text":"এই ডোবার ধারে কেউ যায় না।","pose":"raise"}]},
{"bg":"hut","camera":[640,470,1.3],"actors":[{"id":"nani","x":420,"mood":"sad"},{"id":"rafi","x":860,"mood":"sad"}],"lines":[{"who":"nani","text":"আমার কথা ভুলিস না, বাপ।","pose":"plead"}]}]}
```
- Actor: `id, x (110-1170), y (feet, default 660), scale (default 0.8), pose, mood, flip, to + walk_secs (walk)`.
- Line: `who (actor id or "narrator"), text, pose, mood, dur (seconds; set it to the audio length)`.
- Shot: `bg, camera [center x, center y, zoom], actors, lines, title, dur`.
- Top level: `audio` (one mixed track), `font`, `caption_style` ("subtitle" or "bubble").

## Character design
- Fields: `gender m|f, age child|young|adult|old, skin, top, legs, accent, head (veil|bun|buns|short|spiky|cap), veil_color, beard, glasses, vest, scarf, dots, seed`. Missing fields are generated from `seed` or `id`.
- Set the fields yourself from the person's personality and job. Do not rely only on random values.
- Any two characters in a shot differ in at least 2 of: top colour (clearly different hue), head type, age, accessory.
- Skin from: #cf9468 #c4875a #b97a52 #a96c47 #9c623f. Top colour must contrast with the background.
- A character keeps the same definition in every shot.
- New head, clothing or prop: add it inside `figure()` using `P/E/R`, outline #2b1b14 3.5 px, flat fill, then render and inspect.

## Movement
- Poses: idle, talk, explain, point, raise, hold, plead, shrug. New pose: add `[(left upper, left forearm),(right upper, right forearm)]` to `POSES`; degrees from straight down, positive = away from body.
- Moods: calm, happy, sad, stern, shock.
- Automatic: blink 0.12 s every 3.4 s, mouth flap 0.14 s while speaking, breathing, head tilt, 0.4 s ease into and out of gestures, walk cycle, 4% slow push-in.
- Change pose or mood with the meaning of the line. The same gesture must not appear in 3 lines in a row. Walk speed 100-200 px/s.
- Not supported: sitting, turning to side view, picking up objects, lip-sync to real phonemes. Rewrite the action, or extend the rig and test it.

## Camera
Wide `[640,360,1.0]` to open a place; medium `[640,430,1.3]` for dialogue; close `[actor x,410,1.8]` for emotion. Never use the same framing 3 shots in a row. Heads and captions must not overlap or be cut.

## Backgrounds
- Built in: `village` (tin-roof houses, palms, straw stack, sandy yard), `dusk`, `pond` (water hyacinth with purple flowers), `bedroom` (night, window, curtains, clock, lamp, bed in front), `hut` (plank wall, bench, flickering lantern).
- New background: write `def name(t): return back_svg, front_svg` and add it to `BG`. Build 5 layers: sky/wall, far shapes, buildings or furniture, ground, small details (at least 8 objects). `front_svg` covers actors (bed, table). Use t for one subtle motion (cloud, water, flame).
- Day: pale blue sky, muted earth colours. Night: dark teal or brown plus ONE warm light source. Objects get outlines; characters stay the most contrasted thing on screen.
- The engine already adds the dark-brown vignette.

## Quality bar (all must pass)
- [ ] Bangla letters and vowel signs are correct, no empty boxes.
- [ ] Caption max 2 lines, 34 px, on screen long enough to read (min 2 s).
- [ ] No floating, cut-off or overlapping characters; at least 150 px between actors.
- [ ] Speaker is visible, moving mouth, and gesture fits the line.
- [ ] Every shot has a finished background; no blank areas.
- [ ] Characters are consistent and easy to tell apart.
- [ ] No watermark, no copied character or logo from any reference.
- [ ] Rendered file opens and its length matches the plan.
Reject: placeholder shapes, static slideshow, random colours, stretched figures, reusing the example story unchanged.

## Engine
```python
#!/usr/bin/env python3
"""2D puppet video engine. Usage: python3 engine.py story.json out.mp4
Needs: pip install cairosvg pillow ; ffmpeg ; a Bangla TTF font; Pillow with raqm."""
import json, math, os, random, subprocess, sys, shutil, tempfile, glob, io
import cairosvg
from PIL import Image, ImageDraw, ImageFont, features
from multiprocessing import Pool
W,H,FPS,O=1280,720,30,'#2b1b14'
def P(d,f='none',w=3.5,s=O): return f'<path d="{d}" fill="{f}" stroke="{s}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>'
def E(x,y,rx,ry,f,w=3.5,op=1): return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{f}" opacity="{op}" stroke="{O if w else "none"}" stroke-width="{w}"/>'
def R(x,y,w,h,f,sw=3,rx=0,op=1): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{f}" opacity="{op}" stroke="{O if sw else "none"}" stroke-width="{sw}"/>'
def limb(d,w,f): return P(d,w=w+7)+P(d,w=w,s=f)
def dark(c,k=.83): return '#'+''.join(f'{int(int(c[i:i+2],16)*k):02x}' for i in (1,3,5))

# ---------- characters ----------
SKIN=['#cf9468','#c4875a','#b97a52','#a96c47','#9c623f']
TOPS=['#3f6f9e','#1f7a70','#d99a2b','#d94f70','#6b4f8f','#b5533c','#4f7a45','#f1ead9']
# arm poses: (upper angle, forearm angle) in degrees from straight down, + = away from body. [left arm, right arm]
POSES={'idle':[(18,-7),(18,-7)],'talk':[(18,-7),(35,100)],'explain':[(40,85),(40,85)],
 'point':[(18,-7),(80,92)],'raise':[(18,-7),(115,170)],'hold':[(12,-75),(12,-75)],
 'plead':[(10,-115),(10,-115)],'shrug':[(35,110),(35,110)]}
def make(spec):
    """Fill missing fields from a seed, so every new id gives a new, stable character."""
    r=random.Random(spec.get('seed',spec['id']))
    g=spec.get('gender') or r.choice(['m','f']); a=spec.get('age') or r.choice(['child','young','adult','old'])
    c=dict(gender=g,age=a,skin=r.choice(SKIN),top=r.choice(TOPS),legs=r.choice(['#3b302e','#155049','#325a82','#7a2f55','#e8e0cf']),
      accent=r.choice(['#a3202f','#f0c14b','#2c4f73','#c2362f']),
      head=r.choice({'f':['veil','buns'] if a=='child' else ['veil','bun'],'m':['short','spiky','cap'] if a!='child' else ['short','spiky']}[g]),
      beard=g=='m' and a=='old',glasses=a=='old' and r.random()<.5,vest=g=='m' and a in('adult','old') and r.random()<.4,
      scarf=g=='m' and a=='adult' and r.random()<.3,dots=g=='f' and a=='child')
    c.update(spec); return c
def figure(c,pose,mood,blink,mouth,walk):
    f,old,kid=c['gender']=='f',c['age']=='old',c['age']=='child'
    skin,top,acc=c['skin'],c['top'],c['accent']; veil=c['head']=='veil'
    hair='#d8d3cb' if old else '#24130d'; cloth=c.get('veil_color','#f4eee0' if old else dark(top,1.0))
    hem=458 if f and not kid else 398 if kid else 410 if old or c['vest'] else 368
    s=E(150,518,82,11,'#000000',0,.15)
    if veil: s+=P('M96 190C80 40 220 40 204 190L188 232L112 232Z',cloth)
    for i,x in enumerate((128,172)):
        sw=math.sin(walk+i*math.pi)*16 if walk is not None else 0
        fx=x+sw; fy=494-max(0,math.cos(walk+i*math.pi))*10 if walk is not None else 494
        s+=limb(f'M{x} 340L{fx:.1f} {fy:.1f}',28,c['legs'])+P(f'M{fx-19:.1f} {fy+20:.1f}q1-19 19-19t23 19z','#4a2c1d')
    h=56 if hem>370 else 46
    s+=P(f'M132 176Q102 180 100 210L{150-h} {hem}Q150 {hem+12} {150+h} {hem}L200 210Q198 180 168 176Q150 188 132 176Z',top)
    s+=P(f'M172 186L196 210L{146+h} {hem-1}L170 {hem+3}Z',dark(top),0,'none')+P('M137 140h26v40q-13 12-26 0z',skin)
    if not f: s+=P('M134 179L150 204L166 179')+''.join(E(150,y,3,3,O,0) for y in(224,250,276))
    if f and not kid: s+=P('M108 196L196 332',w=12,s=acc)
    if c['vest']: s+=P('M104 196L134 182L144 336L101 340Z',dark(acc,.7))+P('M196 196L166 182L156 336L199 340Z',dark(acc,.7))
    if c['dots']: s+=''.join(E(x,y,6,6,'#ffe08a',0) for x,y in((132,232),(168,262),(138,298),(178,330),(118,340)))
    for side,(ua,fa) in zip((-1,1),pose):
        sx=150+side*40; ex=sx+side*71.5*math.sin(math.radians(ua)); ey=204+71.5*math.cos(math.radians(ua))
        dx,dy=side*math.sin(math.radians(fa)),math.cos(math.radians(fa)); wx,wy=ex+62.5*dx,ey+62.5*dy
        s+=limb(f'M{ex:.1f} {ey:.1f}L{wx:.1f} {wy:.1f}',19,skin)+limb(f'M{sx} 204L{ex:.1f} {ey:.1f}',29,top)
        s+=E(round(ex,1),round(ey,1),10.5,10.5,skin,3)+E(round(wx+7*dx,1),round(wy+7*dy,1),12.5,13,skin)
    if c['scarf']: s+=P('M126 180Q150 214 174 180L188 188Q170 214 172 296L148 292Q148 232 114 196Z',acc)
    g=E(100,116,10,15,skin)+E(200,116,10,15,skin)+P('M100 98C100 40 200 40 200 98C200 150 178 174 150 174S100 150 100 98Z',skin)
    k=c['head']
    if f and k!='buns': g+=P('M101 108Q99 56 150 60Q201 56 199 108Q184 76 150 74T101 108Z',hair,3)
    if veil: g+=P('M93 128Q84 34 150 36T207 128Q196 58 150 58T93 128Z',cloth)+P('M97 112Q93 47 150 47T203 112',w=7,s=acc)
    elif k=='bun': g+=E(150,44,28,20,hair)+P('M98 110Q92 46 150 46T202 110Q176 70 150 74T98 110Z',hair)
    elif k=='buns':
        for x in(92,208): g+=E(x,104,18,25,hair)+E(x,82,9,9,acc)
        g+=P('M99 104Q92 44 150 46T201 104Q170 88 158 66Q140 96 99 104Z',hair)
    elif k=='cap': g+=P('M104 84Q106 36 150 36T196 84Q150 68 104 84Z','#f7f4ea')
    elif k=='spiky': g+=P('M99 102L94 62L116 66L122 36L142 54L162 32L174 56L200 44L196 70L210 74L200 102Q188 70 150 76T99 102Z',hair)
    else: g+=P('M99 102Q88 42 144 45Q168 30 190 53Q211 68 200 102Q192 76 176 72Q140 88 112 76Z',hair)
    if c['beard']: g+=P('M102 120Q104 210 150 210T198 120Q188 148 166 145Q150 139 134 145Q112 148 102 120Z',hair)
    for x in(128,172):
        g+=P(f'M{x-12} 113q12 7 24 0',w=4) if blink else E(x,112,12.5,12,'#fff',3)+E(x+1,113,6.5,6.5,'#3a2014',0)+E(x+3,110,2,2,'#fff',0)
    brow,lip={'calm':('M115 93q13-6 26 1M159 94q13-7 26-1','M139 151q11 7 22 0'),'stern':('M115 90l26 8M185 90l-26 8','M136 157q14-7 28 0'),
      'sad':('M115 98l26-9M185 98l-26-9','M139 157q11-8 22 0'),'happy':('M115 92q13-10 26-2M159 90q13-8 26 2','M135 147q15 22 30 0z'),
      'shock':('M115 86q13-12 26-2M159 84q13-10 26 2','M140 154a10 12 0 1 0 20 0a10 12 0 1 0-20 0z')}[mood]
    g+=P(brow,w=5,s='#6f675e' if old else O)+P('M151 118q-3 15-9 19q6 5 13 2',w=3)
    g+=E(150,154,11,9,'#7a2430') if mouth else P(lip,'#7a2430' if mood in('happy','shock') else 'none')
    g+=E(117,137,9,5,'#d9604a',0,.35)+E(183,137,9,5,'#d9604a',0,.35)
    if c['glasses']: g+=E(128,112,19,18,'none',3)+E(172,112,19,18,'none',3)+P('M147 110h6',w=3)
    return s+f'<g transform="translate(150 100) scale(.86) translate(-150 -112)">{g}</g>'

# ---------- backgrounds: return (back, front) ----------
def house(x,y,wall,roof,k=1):
    s=R(0,0,210,130,wall)+''.join(P(f'M{i} 4V126',w=1.5,s=dark(wall)) for i in range(16,210,18))
    s+=P('M-22 6L34-58H176L232 6Z',roof)+R(40,40,42,90,'#4a2c24')+R(128,42,50,38,'#4a2c24')+''.join(P(f'M{i} 42V80',w=3,s=wall) for i in(141,153,165))
    return f'<g transform="translate({x} {y}) scale({k})">{s}{R(-8,130,226,14,"#a98257")}</g>'
def palm(x,y,h):
    s=limb(f'M{x} {y}q-14-{h//2} 6-{h}',13,'#8a6038'); tx,ty=x+6,y-h
    for dx,dy in((-92,8),(-70,-40),(-18,-62),(46,-50),(90,-8),(66,36)):
        s+=P(f'M{tx} {ty}Q{tx+dx*.5} {ty+dy-26} {tx+dx} {ty+dy}Q{tx+dx*.45} {ty+dy*.4} {tx} {ty}Z','#4f7a35',2.5)
    return s
def sky(a,b): return f'<defs><linearGradient id="sk" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient></defs>'+R(0,0,W,H,'url(#sk)',0)
def trees(y): 
    r=random.Random(7); return ''.join(E(x,y+r.randint(-25,25),r.randint(50,80),r.randint(48,75),r.choice(['#4c7a3a','#5d8c43','#3f6a33']),0) for x in range(-20,1320,70))
def cloud(x,y): return ''.join(E(x+a,y+b,c,d,'#f4f4ee',0) for a,b,c,d in((0,0,58,18),(34,-12,34,24),(-30,-7,28,17)))
def village(t,dusk=False):
    s=sky('#e9a96b','#f6d9a6') if dusk else sky('#a9cfd6','#dcebe4')
    s+=''.join(cloud((x+t*6)%1500-100,y) for x,y in((140,80),(620,52),(1080,110)))+trees(330)
    s+=R(0,375,W,345,'#d9bb85',0)+house(100,252,'#9fb8ae','#a9543b')+house(940,252,'#c99aa0','#7b7f84')
    s+=palm(380,400,190)+palm(900,398,235)+palm(1230,410,200)
    s+=P('M40 400Q22 300 62 270Q104 300 92 400Z','#c9a24a')+P('M0 640Q640 610 1280 648',w=6,s='#f2ead8')
    r=random.Random(3); s+=''.join(E(r.randint(0,W),r.randint(420,715),r.randint(2,5),2,'#b9955f',0) for _ in range(120))
    return s,''
def pond(t):
    s=sky('#a9cfd6','#dcebe4')+trees(245)+R(0,285,W,90,'#8aa84a',0)+house(90,200,'#b98a52','#8d8f90',.75)+R(0,370,W,350,'#5f6f45',0)
    r=random.Random(11); leaves=''
    for y in range(392,720,26):
        for x in range(-20,1320,44):
            xx=x+r.randint(-14,14)+math.sin(t*1.3+y)*3
            leaves+=E(round(xx,1),y+r.randint(-8,8),r.randint(17,27),r.randint(11,17),r.choice(['#4f7f3a','#6b9a46','#5b8c40']),2)
            if r.random()<.14: leaves+=''.join(E(round(xx+a,1),y-14+b,6,7,'#9b7bc4',1.5) for a,b in((0,-6),(-7,2),(7,2)))
    return s+leaves,''
def bedroom(t):
    s=R(0,0,W,H,'#27423f',0)+R(0,560,W,160,'#2a1812',0)+R(110,40,230,340,'#101a2a')
    r=random.Random(5); s+=''.join(R(r.randint(125,315),r.randint(60,350),9,13,'#e8c46a',0,0,.6) for _ in range(14))
    s+=''.join(P(f'M{x} 40V380',w=7,s='#3a231a') for x in(186,263))+P('M110 190H340',w=7,s='#3a231a')+R(330,20,90,520,'#6e2a2c')+R(60,20,60,520,'#6e2a2c')
    s+=E(640,70,48,48,'#f3ecd9',6)+P('M640 70V40M640 70L660 82',w=4)+R(890,120,120,96,'#c99a58',8)+R(1100,70,180,490,'#6a4228')+P('M1190 70V560')
    s+=R(400,360,620,200,'#5c3220')+R(1035,440,120,120,'#7a4c2a')+P('M1094 440V372',w=8)+P('M1052 380L1068 314H1122L1138 380Z','#f4dc9a')
    s+=f'<radialGradient id="lm"><stop stop-color="#ffcf73" stop-opacity="{.42+.03*math.sin(t*2)}"/><stop offset="1" stop-color="#ffcf73" stop-opacity="0"/></radialGradient>'+E(1095,370,440,340,'url(#lm)',0)
    front=R(340,570,620,120,'#d9cfbd')+P('M300 720L330 585Q560 540 790 590L830 720Z','#8a3b3c')+''.join(P(f'M{x} 578L{x-14} 715',w=3,s='#a95a55') for x in range(380,780,70))
    return s,front
def hut(t):
    s=R(0,0,W,H,'#5a3b28',0)+''.join(P(f'M{x} 0V520',w=3,s='#3f281b') for x in range(20,W,46))+R(0,520,W,200,'#3a261a',0)+P('M0 130H1280M0 470H1280',w=10,s='#3f281b')
    s+=R(920,170,190,150,'#1b2236')+''.join(P(f'M{x} 170V320',w=8,s='#3f281b') for x in range(950,1100,38))+R(150,505,420,26,'#8a5c36')+P('M180 531V620M540 531V620',w=14,s='#6b4528')
    fl=1+.06*math.sin(t*11)+.04*math.sin(t*17)
    s+=R(632,560,34,54,'#7b7f84',3,8)+E(649,578,9,round(15*fl,1),'#ffd36a',0)
    s+=f'<radialGradient id="ln"><stop stop-color="#ffbe55" stop-opacity="{round(.5*fl,3)}"/><stop offset="1" stop-color="#ffbe55" stop-opacity="0"/></radialGradient>'+E(649,575,round(430*fl),round(330*fl),'url(#ln)',0)
    return s,''
BG={'village':village,'dusk':lambda t:village(t,True),'pond':pond,'bedroom':bedroom,'hut':hut}

# ---------- animation ----------
def ease(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def mix(a,b,k): return [tuple(p+(q-p)*k for p,q in zip(A,B)) for A,B in zip(a,b)]
def secs(line): return line.get('dur') or max(2.0,len(line['text'])*.075+.6)
def frame(job):
    story,cast,si,t,path,fontfile=job; sh=story['shots'][si]
    lines=sh.get('lines',[]); cur=None; start=0.3
    for ln in lines:
        if start<=t<start+secs(ln): cur=ln; lt=t-start; break
        start+=secs(ln)
    dur=shot_len(sh); back,front=BG[sh['bg']](t); actors=''
    for a in sorted(sh.get('actors',[]),key=lambda a:a.get('y',660)):
        c=cast[a['id']]; talking=cur is not None and cur['who']==a['id']
        x=a['x']; walk=None
        if 'to' in a:
            k=(t/a.get('walk_secs',dur)); x+=(a['to']-x)*max(0,min(1,k))
            if k<1: walk=t*7
        base=POSES[a.get('pose','idle')]; pose=base; mood=a.get('mood','calm')
        if talking:
            pose=mix(base,POSES[cur.get('pose','talk')],ease(lt/.4)*ease((secs(cur)-lt)/.4)); mood=cur.get('mood',mood)
        ph=random.Random(a['id']).random()*3
        k=a.get('scale',.8)*(.8 if c['age']=='child' else 1)
        breathe=math.sin((t+ph)*2.2)*1.6; bob=abs(math.sin(walk))*-5 if walk is not None else 0
        tilt=math.sin((t+ph)*5)*1.2 if talking else 0
        g=figure(c,pose,mood,(t+ph)%3.4<.12,talking and int(lt/.14)%2==0,walk)
        flip=-1 if a.get('flip') else 1
        actors+=f'<g transform="translate({x:.1f} {a.get("y",660)+bob:.1f}) scale({k*flip:.3f} {k*(1+breathe/500):.4f}) rotate({tilt:.2f} 150 180) translate(-150 -516)">{g}</g>'
    cx,cy,z=sh.get('camera',[640,360,1.0]); z*=1+.04*ease(t/dur)
    vw,vh=W/z,H/z; vx=max(0,min(W-vw,cx-vw/2)); vy=max(0,min(H-vh,cy-vh/2))
    vig='<radialGradient id="vg" cx=".5" cy=".45" r=".72"><stop offset=".55" stop-color="#1a0d06" stop-opacity="0"/><stop offset="1" stop-color="#1a0d06" stop-opacity=".62"/></radialGradient>'
    svg=(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
      f'<svg width="{W}" height="{H}" viewBox="{vx:.2f} {vy:.2f} {vw:.2f} {vh:.2f}">{back}{actors}{front}</svg>{vig}{R(0,0,W,H,"url(#vg)",0)}</svg>')
    im=Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode()))).convert('RGBA')
    ov=Image.new('RGBA',im.size); d=ImageDraw.Draw(ov); F=lambda n:ImageFont.truetype(fontfile,n)
    if cur:
        font=F(34); rows=wrap(cur['text'],font,860); tw=max(font.getlength(r) for r in rows); bh=len(rows)*48+22
        bubble=story.get('caption_style')=='bubble'; y=28 if bubble else H-bh-24
        d.rounded_rectangle([640-tw/2-26,y,640+tw/2+26,y+bh],14,fill=(243,236,217,245) if bubble else (0,0,0,160),outline=(43,27,20,255) if bubble else None,width=3)
        for i,r in enumerate(rows): d.text((640,y+11+i*48+24),r,font=font,anchor='mm',fill=(43,27,20,255) if bubble else (255,226,120,255))
    if sh.get('title') and t<2.2:
        font=F(44); tw=font.getlength(sh['title']); y=100
        d.rounded_rectangle([640-tw/2-30,y,640+tw/2+30,y+76],12,fill=(163,32,47,int(255*ease(t/.3))))
        d.text((640,y+38),sh['title'],font=font,anchor='mm',fill=(255,255,255,int(255*ease(t/.3))))
    Image.alpha_composite(im,ov).convert('RGB').save(path)
def wrap(text,font,maxw):
    rows=['']
    for w in text.split():
        n=(rows[-1]+' '+w).strip()
        if font.getlength(n)<=maxw or not rows[-1]: rows[-1]=n
        else: rows.append(w)
    return rows
def shot_len(sh): return max(sh.get('dur',3),sum(secs(l) for l in sh.get('lines',[]))+.8)
def validate(story,cast,font):
    err=[]; f=ImageFont.truetype(font,34)
    for i,s in enumerate(story['shots']):
        if s['bg'] not in BG: err.append(f'shot {i}: unknown bg')
        ids=[a['id'] for a in s.get('actors',[])]; xs=sorted(a.get('to',a['x']) for a in s.get('actors',[]))
        if len(ids)>5: err.append(f'shot {i}: more than 5 actors')
        if any(b-a<150 for a,b in zip(xs,xs[1:])): err.append(f'shot {i}: actors closer than 150 px')
        if any(not 110<=x<=1170 for x in xs): err.append(f'shot {i}: actor x outside 110-1170')
        for l in s.get('lines',[]):
            if l['who'] not in ids and l['who']!='narrator': err.append(f'shot {i}: speaker {l["who"]} not on screen')
            if len(wrap(l['text'],f,860))>2: err.append(f'shot {i}: caption over 2 lines: {l["text"][:20]}')
    return err
def main():
    if not features.check('raqm'): sys.exit('Pillow lacks raqm: Bangla text would break. Install libraqm.')
    story=json.load(open(sys.argv[1],encoding='utf-8')); out=sys.argv[2]
    fonts=[story.get('font','')]+glob.glob('/usr/share/fonts/**/*Bengali*.[to]tf',recursive=True)+glob.glob('*.ttf')
    font=next((p for p in fonts if os.path.isfile(p)),None) or sys.exit('No Bangla font: set "font" in story.json')
    cast={c['id']:make(c) for c in story['cast']}
    err=validate(story,cast,font)
    if err: sys.exit('\n'.join(err))
    tmp=tempfile.mkdtemp(); jobs=[]
    for si,sh in enumerate(story['shots']):
        for n in range(int(shot_len(sh)*FPS)):
            jobs.append((story,cast,si,n/FPS,f'{tmp}/{len(jobs):06d}.png',font))
    with Pool() as p: p.map(frame,jobs,chunksize=8)
    audio=['-i',story['audio']] if story.get('audio') else []
    subprocess.run(['ffmpeg','-v','error','-y','-framerate',str(FPS),'-i',f'{tmp}/%06d.png',*audio,'-c:v','libx264','-pix_fmt','yuv420p','-crf','18',*(['-c:a','aac','-shortest'] if audio else []),out],check=True)
    pick=[Image.open(jobs[int(i*(len(jobs)-1)/11)][4]).resize((426,240)) for i in range(12)]
    sheet=Image.new('RGB',(1278,960))
    for i,p in enumerate(pick): sheet.paste(p,(i%3*426,i//3*240))
    sheet.save(out+'.review.png'); shutil.rmtree(tmp); print('OK',out,f'{len(jobs)/FPS:.1f}s')
if __name__=='__main__': main()
```
