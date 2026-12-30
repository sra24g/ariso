"""Install a data-only visual preset. Never execute extension code."""
from pathlib import Path
import argparse,json,re,sys,math
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'core'))
from studio4 import styles,slug
def add(name,title,graphic,palette,keywords):
    slug(name)
    if name in styles():raise ValueError('Name already exists')
    if graphic not in {'steps','ring','bars','blocks','puppet','tiles'}:raise ValueError('Unknown motion')
    if not 1<=len(title)<=28 or len(keywords)>400:raise ValueError('Check title or keywords')
    if len(palette)!=3 or not all(re.fullmatch(r'#[0-9A-Fa-f]{6}',c) for c in palette):raise ValueError('Need 3 hex colors')
    def luminance(c):
        rgb=[int(c[i:i+2],16)/255 for i in (1,3,5)]
        return sum(w*(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v,w in zip(rgb,[.2126,.7152,.0722]))
    paper,ink,accent=[luminance(c)+.05 for c in palette]
    if any(max(paper,v)/min(paper,v)<4.5 for v in [ink,accent]):raise ValueError('Increase contrast against the background')
    with (ROOT/'plugins'/(name+'.json')).open('x',encoding='utf8') as f:json.dump([name,title,graphic,*palette,keywords],f,ensure_ascii=False)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for arg in ['id','title','motion','paper','ink','accent','keywords']:parser.add_argument(arg)
    a=parser.parse_args()
    add(a.id,a.title,a.motion,[a.paper,a.ink,a.accent],a.keywords)
