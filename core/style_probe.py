"""Measure local footage. No uploads, guessed fonts or remote downloads."""
import cv2, numpy as np, json, sys
from pathlib import Path

def probe(source):
    cap=cv2.VideoCapture(str(source))
    fps=cap.get(5)
    if not cap.isOpened() or fps<=0: raise ValueError("Unreadable footage")
    size=[int(cap.get(i)) for i in (3,4)]
    prev=None
    diffs=[]; colors=[]; borders=[]; frames=[]; n=0
    while True:
        ok=cap.grab()
        if not ok: break
        if n%max(1,round(fps/10))==0:
            ok,img=cap.retrieve()
            if not ok:raise ValueError("Frame decode failed")
            small=cv2.resize(img,(90,160),interpolation=cv2.INTER_AREA)
            if prev is not None: diffs.append((n/fps,cv2.absdiff(small,prev).mean()))
            prev=small
            if len(colors)>=600: colors.pop(0);borders.pop(0)
            colors.append(small[::4,::4,::-1].reshape(-1,3))
            borders.append(small[:10,:,::-1].reshape(-1,3))
            if n%max(1,round(fps))==0 and len(frames)<30: frames.append(cv2.resize(img,(162,288)))
        n+=1
    cap.release()
    if not colors: raise ValueError("No decoded frames")
    def hx(rgb): return '#%02X%02X%02X'%tuple(map(int,rgb))
    pixels=np.concatenate(colors)
    groups,counts=np.unique(pixels//32,axis=0,return_counts=True)
    palette=[hx(np.median(pixels[np.all(pixels//32==groups[j],axis=1)],axis=0)) for j in counts.argsort()[::-1][:6]]
    changes=[]
    for t,delta in sorted(diffs,key=lambda x:-x[1]):
        if all(abs(t-v)>.75 for v in changes) and delta>1: changes.append(round(t,2))
        if len(changes)==3:break
    return dict(size=size,fps=fps,seconds=round(n/fps,2),top=hx(np.median(np.concatenate(borders),axis=0)),palette=palette,change_peaks=sorted(changes)),frames

if __name__=='__main__':
    p=Path(sys.argv[1])
    for f in (sorted(p.glob('0*.mp4')) if p.is_dir() else [p]):
        m,frames=probe(f)
        print(f.name,json.dumps(m),flush=True)
        if len(sys.argv)>2:
            d=Path(sys.argv[2]);d.mkdir(exist_ok=True,parents=True)
            (d/(f.stem+'.json')).write_text(json.dumps(m,indent=2))
            cv2.imwrite(str(d/(f.stem+'.jpg')),np.hstack(frames))
            (d/(f.stem+'.md')).write_text(f"# {f.stem}\n\nMeasured at about 10 samples per second.\n\n- Upper band median {m['top']}\n- Palette {', '.join(m['palette'])}\n- Visual change peaks in seconds {m['change_peaks']}\n\nReview the frame strip for type, motion and subject placement before adapting. Peaks need not be scene cuts.\n",encoding='utf8')
