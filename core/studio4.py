"""Studio 4. Local three-beat editor, planner and batch renderer."""
from pathlib import Path
import sys, os, json, re, math, hashlib, subprocess as sp, time, shutil, argparse
import psutil
from filelock import FileLock
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'core'))
def read(p): return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,obj):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    tmp=p.with_suffix(p.suffix+'.tmp')
    tmp.write_text(obj if isinstance(obj,str) else json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf8')
    tmp.replace(p)
def slug(t):
    if not re.fullmatch(r'[a-z0-9][a-z0-9_-]{0,45}',t) or re.fullmatch(r'con|prn|aux|nul|com\d|lpt\d',t): raise ValueError('Use a short, lowercase project ID')
    return t
def styles():
    data=read(ROOT/'config/styles.json')
    for p in sorted((ROOT/'plugins').glob('*.json')):
        row=read(p)
        if not isinstance(row,list) or len(row)!=7 or not all(isinstance(v,str) for v in row):raise ValueError(p.name)
        if slug(row[0]) in [x[0] for x in data] or row[2] not in ('bars','ring','steps','tiles','puppet','blocks') or not all(re.fullmatch(r'#[0-9a-fA-F]{6}',v) for v in row[3:6]):raise ValueError(p.name)
        data.append(row)
    return {row[0]:row for row in data}
def hardware():
    free=psutil.virtual_memory().available/2**30
    gpu=shutil.which('nvidia-smi')
    try: gpu=sp.check_output([gpu,'--query-gpu=name','--format=csv,noheader'],timeout=5,text=True).strip() if gpu else None
    except Exception: gpu=None
    return dict(freeGB=round(free,2),cpu=os.cpu_count(),nvidia=gpu,low=free<4 or (os.cpu_count() or 1)<=4)
def rank(prompt,values=None):
    def score(r):
        hits=sum(w in prompt.lower() if not w.isascii() or w=='%' else bool(re.search(r'\b'+re.escape(w)+r'\b',prompt.lower())) for w in set(r[-1].split()))
        return hits*5+int(r[0]=='ar-v1.0')+2*int(bool(values) and r[0]=='ledger')
    return [r[0] for r in sorted(styles().values(),key=score,reverse=True)
            if (r[2] not in ('bars','ring') or values and (r[2]!='ring' or 0<=values[1]<=values[0] and values[0]>0))][:3]
def validate_lines(lines,n):
    if not isinstance(lines,list) or len(lines)!=3 or any(not isinstance(t,str) or not 0<len(t.strip())<=n for t in lines):raise ValueError('Enter three nonempty lines of at most %d characters'%n)
    return [' '.join(t.split()) for t in lines]
def art_path(name):
    if not re.fullmatch(r'[a-zA-Z0-9_-]+\.(?:png|jpg|jpeg|webp)',name):raise ValueError("Use a PNG, JPEG or WebP filename with letters, digits, underscores or hyphens")
    folder=ROOT/'assets/studio4'
    path=folder/name
    if not path.is_file() or path.resolve().parent!=folder or path.stat().st_size>12*1024*1024:raise ValueError("Missing or oversized artwork")
    return path
def plan(job):
    topic=job['topic'].strip()
    if not 1<=len(topic)<=55:raise ValueError('Topic must be 1–55 characters')
    lines=validate_lines(job['lines'],72)
    if any(len(t.split())>8 for t in lines):raise ValueError('Shorten each headline to eight words or fewer')
    vals=job.get('values') or None
    if vals is not None:
        if len(vals)!=2:raise ValueError('Provide two chart values')
        vals=[float(v) for v in vals]
        if not all(math.isfinite(v) and 0<=v<=1e10 and round(v,2)==v for v in vals):raise ValueError('Enter nonnegative numbers with at most two decimals')
    choices=rank(' '.join([topic]+lines),vals)
    data=styles()
    row=data[choices[0] if job.get('style','auto')=='auto' else job['style']]
    if row[2] in ('bars','ring') and not vals:raise ValueError('This chart needs two values')
    if row[2]=='ring' and not (vals[0]>0 and vals[1]<=vals[0]):raise ValueError('Orbit requires a positive whole and a part no larger than the whole')
    lang=job.get('language') or ('bn' if re.search('[ঀ-৿]',topic+''.join(lines)) else 'en')
    if job.get("voice")=="none" and len(set(lines))<2:
        raise ValueError("Three identical headlines need review")
    if lang not in ('en','bn'):raise ValueError('Use bn or en')
    lengths=list(map(float,job.get('seconds',[3,3.8,3.2])))
    if len(lengths)!=3 or not all(1<=v<=30 for v in lengths):raise ValueError('Use 1–30 seconds per scene')
    labels=job.get('labels') or (['আগে','পরে'] if lang=='bn' else ['Before','After'])
    if len(labels)!=2 or not all(0<len(l)<=15 for l in labels) or len(job.get('unit',''))>12:raise ValueError('Shorten chart labels')
    artwork=job.get('artwork') or ['','','']
    if len(artwork)!=3:raise ValueError("Choose artwork per scene")
    if any(artwork) and row[2] in ('bars','ring'):raise ValueError("Use a non-chart style for custom artwork")
    palette=data[job.get('palette') or row[0]][3:6]
    return dict(artwork=artwork,art_hash=[hashlib.sha256(art_path(f).read_bytes()).hexdigest() if f else '' for f in artwork],topic=topic,lines=lines,id=row[0],graphic=row[2],palette=palette,values=vals,unit=job.get('unit',''),labels=labels,seconds=lengths,language=lang,choices=choices)

def prepare(job,p,folder):
    bn=p['language']=='bn'
    topic=p['topic'];a,b,c=p['lines']
    spoken=validate_lines(job.get('speech') or p['lines'],350)
    voice=job.get('voice','none')
    hooks=[a,topic+' কীভাবে কাজ করে?',topic+' নিয়ে এই প্রশ্নটা ভেবেছ?',c+' কীভাবে?',topic+' বুঝতে প্রথমে দেখো '+b] if bn else [a,'How does '+topic+' work?', 'What changes when '+b.rstrip('.?')+'?', 'Can you predict the result?', 'Why does '+topic+' matter?']
    text='\n'.join(spoken if voice!='none' else p['lines'])
    key=hashlib.sha256(' '.join(text.lower().split()).encode()).hexdigest()
    dup=[f.parent.name for f in (ROOT/'projects').glob('v4-*/script.txt') if f.parent!=folder and hashlib.sha256(' '.join(f.read_text(encoding='utf8').lower().split()).encode()).hexdigest()==key]
    title=job.get('title') or (topic+' • '+a if topic!=a else topic)
    desc=job.get('description') or (b+' '+c+'\n'+('#শিক্ষা #Shorts' if bn else '#Explainer #Shorts'))
    tags=job.get('tags') or topic+', '+('বাংলা, শিক্ষা' if bn else 'explainer, education')
    write(folder/'script.txt',text)
    write(folder/'description.txt',desc)
    write(folder/'seo.md','# '+title+'\n\n'+desc+'\n\n## Alternatives\n\n- '+hooks[1]+'\n- '+hooks[4]+'\n\n## Tags\n\n'+tags+'\n\n## Thumbnail\n\n'+c)
    write(folder/'storyboard.json',dict(plan=p,hooks=hooks,duplicates=dup,sources=job.get('sources',[]),review='Check claims and units against sources before publishing.'))
    cmd=[sys.executable,'-X','utf8',str(ROOT/'dependencies/youtube-seo-writer/scripts/validate.py'),'--title',title,'--description-file',str(folder/'description.txt'),'--tags',tags]
    if voice!='none':cmd+=['--script-file',str(folder/'script.txt')]
    report=sp.run(cmd,capture_output=True,encoding='utf8',cwd=ROOT/'dependencies/youtube-seo-writer')
    write(folder/'seo-review.txt',report.stdout+report.stderr)
    if report.returncode:raise ValueError((report.stdout+report.stderr)[:800])
    return spoken,dup,report.stdout.strip()
def speech(job,p,folder,spoken):
    from voiceover import synthesize
    from subtitle_sync import get_audio_duration
    
    voice=job.get('voice','none')
    if voice=='none':return {}
    cfg=(read(ROOT/'config/pronunciation.json') if (ROOT/'config/pronunciation.json').is_file() else {})
    allwords=[];pos=0;spans=[];speakers=[];parts=[]
    out=folder/'narration';out.mkdir(exist_ok=True)
    for j,line in enumerate(spoken):
        for src,dst in cfg.items():line=line.replace(src,dst)
        tone=(job.get('tones') or ['natural']*3)[j]
        rate,pitch={'natural':(153,50),'bright':(169,67),'calm':(134,40)}[tone]
        directory=out/str(j)
        speaker=(job.get('voices') or [voice]*3)[j]
        if speaker not in ('local','auto','elevenlabs','gemini'):raise ValueError('Unknown voice')
        opts={'AR_RATE':rate,'AR_PITCH':pitch,'AR_TRIM':'yes'}
        if job.get('speaker_ids'):
            who=job['speaker_ids'][j]
            if who:opts.update(ELEVENLABS_VOICE_ID=who,GEMINI_TTS_VOICE=who)
        cache=hashlib.sha256(json.dumps([line,speaker,p['language'],opts],sort_keys=True).encode()).hexdigest()
        marker=directory/'key.txt'
        if (speaker=='local' or job.get('_reuse_preview')) and marker.exists() and marker.read_text()==cache and (directory/'vo.mp3').exists() and (directory/'vo.words.json').exists():
            info=read(directory/'vo.words.json')
        else:
            info=synthesize(line,directory,p['language'],speaker,opts)
            write(marker,cache)
        speakers.append([info['engine'],info['voice'],info['timing']])
        for word in info['words']:allwords.append(dict(word=word['word'],start=round(pos+word['start'],3),end=round(pos+word['end'],3)))
        span=max(1,info['duration']+.24);spans.append(span);pos+=span
        parts+=['-i',str(directory/'vo.mp3')]
    wav=out/'mix.wav';timing=out/'mix.words.json'
    filters=''.join(f'[{n}:a]apad,atrim=duration={length}[a{n}];' for n,length in enumerate(spans))
    sp.run(['ffmpeg','-nostdin','-loglevel','error','-y',*parts,'-filter_complex',filters+'[a0][a1][a2]concat=n=3:v=0:a=1[out]','-map','[out]',str(wav)],check=True)
    spans[-1]+=max(0,4-pos,allwords[-1]['end']+.6-pos)
    write(timing,dict(language=p['language'],words=allwords,speakers=speakers))
    p.update(seconds=spans,aligned=True)
    return dict(audio_file=str(wav),transcript_file=str(timing))

def render(job,final=False,draft=False):
    from motion_pipeline import run_mode
    os.chdir(ROOT)
    p=plan(job)
    pid='v4-'+slug(job['id'])
    folder=ROOT/'projects'/pid
    folder.mkdir(exist_ok=True,parents=True)
    if folder.is_symlink() or folder.is_junction() or not folder.resolve().is_relative_to(ROOT/'projects'):raise ValueError('Invalid project folder')
    with FileLock(str(folder/'studio.lock'),timeout=0):
        key=hashlib.sha256(json.dumps([job,p,(read(ROOT/'config/pronunciation.json') if (ROOT/'config/pronunciation.json').is_file() else {}),(ROOT/'templates/studio4/index.html').read_text(encoding='utf8')],sort_keys=True).encode()).hexdigest()
        approved=folder/'preview.sha'
        if final and (not approved.exists() or approved.read_text()!=key or not (ROOT/'previews'/(pid+'.mp4')).exists()):raise ValueError('Render a matching preview first')
        if (folder/'brief.json').exists() and read(folder/'brief.json')!=job:
            backup=folder/'versions'/str(time.time_ns());backup.mkdir(parents=True)
            for name in ['brief.json','script.txt','seo.md','storyboard.json','description.txt']:
                if (folder/name).exists():shutil.copy2(folder/name,backup/name)
        if final:
            for current in (ROOT/'exports'/(pid+'.mp4'),ROOT/'cloud/drive_mirror/final_ads'/(pid+'.mp4')):
                if current.exists():
                    archive=folder/'versions'/str(time.time_ns())
                    archive.mkdir(parents=True)
                    shutil.copy2(current,archive/current.name)
        write(folder/'brief.json',job)
        lines,dup,seo=prepare(job,p,folder)
        if draft:return dict(plan=p,hooks=read(folder/'storyboard.json')['hooks'],duplicates=dup,seo=seo)
        if not final:approved.unlink(missing_ok=True)
        speech_args=speech(dict(job,_reuse_preview=final),p,folder,lines)
        if speech_args:
            write(folder/'voice-review.json',read(speech_args['transcript_file'])['speakers'])
        fmt=job.get('format','9:16')
        if fmt not in ('9:16','16:9'):raise ValueError('Choose 9:16 or 16:9')
        low=hardware()['low'] or job.get('low')
        if not final:fmt+='-360p' if low else '-540p'
        if final and job.get('hd'):fmt+='-720p'
        for attempt in range(2):
            report=run_mode('bangla-explainer' if p['language']=='bn' else 'saas-ui',pid,fmt=fmt,
                fps=30 if final else 15,duration=sum(p['seconds']),studio=p,preview=not final,resume=True,**speech_args)
            if report['qa_passed']:break
            if not report['overflow_warnings'] or attempt:raise RuntimeError(str(report['issues']))
            p['compact']=True
        if not final:write(approved,key)
        out=ROOT/report['output']
        sp.run(['ffmpeg','-v','error','-y','-ss',str(report['duration_s']*.76),'-i',str(out),'-frames:v','1',str(folder/'thumbnail.jpg')],check=True)
        return dict(output=report['output'],seconds=report['duration_s'],style=p['id'],duplicates=dup,seo=seo,qa=report['qa_passed'])
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('brief',type=Path);cli.add_argument('--final',action='store_true');cli.add_argument('--draft',action='store_true')
    args=cli.parse_args()
    tasks=read(args.brief)
    for j in (tasks if isinstance(tasks,list) else [tasks]):
        print(json.dumps(render(j,args.final,args.draft),ensure_ascii=False))
