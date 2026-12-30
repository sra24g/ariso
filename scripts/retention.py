"""Join a supplied percentage curve to the rendered scene clock."""
import csv,sys,json,math
from pathlib import Path
def analyze(sync,rows):
    data=sorted((float(r['seconds']),float(r['retention_percent'])) for r in rows)
    if len(data)<2 or any(not math.isfinite(t+v) or t<0 or v<0 or t>sync['duration'] for t,v in data):raise ValueError('Check retention timestamps and percentages')
    if any(a[0]==b[0] for a,b in zip(data,data[1:])):raise ValueError('Duplicate timestamp')
    drops=[dict(start=a[0],end=b[0],points=round(a[1]-b[1],2),scene=next((i+1 for i,s in enumerate(sync['scenes']) if s['start']<=a[0]<s['end']),None)) for a,b in zip(data,data[1:]) if a[1]>b[1]]
    return sorted(drops,key=lambda d:-d['points'])[:5]
if __name__=='__main__':
    with Path(sys.argv[2]).open(encoding='utf-8-sig') as f:print(json.dumps(analyze(json.loads(Path(sys.argv[1]).read_text(encoding='utf8')),csv.DictReader(f)),indent=2))
