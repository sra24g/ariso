"""Version the application, not credentials, footage or private projects."""
import zipfile,time,sys,shutil
from pathlib import Path
R=Path(__file__).resolve().parents[1]
Vault=R.parent.parent/'backups'/'ar-iso'
def files():
    folders={'core','assets','backend','templates','styles','scripts','tests','engines','config','references','frontend','plugins','workflows','presets','docs','colab','cloud'}
    for p in R.rglob('*'):
        name=p.relative_to(R)
        if len(name.parts)>1 and name.parts[0] not in folders:continue
        if name.parts[:2]==('assets','studio4'):continue
        if name.parts[0]=='cloud' and p.name!='drive_sync_helper.py':continue
        if p.name in ('local.json','pronunciation.json') or '__pycache__' in name.parts or p.name.startswith('.env'):continue
        if p.is_file() and p.resolve().is_relative_to(R) and p.suffix in {'.md','.txt','.html','.py','.json','.js','.ttf','.cmd','.ipynb','.css','.svg'}:
            yield p
def backup():
    Vault.mkdir(parents=True,exist_ok=True)
    path=Vault/f'studio-{time.time_ns()}.zip'
    with zipfile.ZipFile(path,'x',zipfile.ZIP_DEFLATED) as z:
        for p in files():z.write(p,p.relative_to(R))
    with zipfile.ZipFile(path) as z:
        if z.testzip():raise IOError('Backup failed')
    print(path)
def restore(name):
    p=Vault/name
    if p.resolve().parent!=Vault.resolve() or p.suffix!='.zip':raise ValueError('Choose a local snapshot')
    with zipfile.ZipFile(p) as z:
        if z.testzip():raise IOError('Bad archive')
        for n in z.namelist():
            target=(R/n).resolve()
            if not target.is_relative_to(R) or target.name.startswith('.env'):raise ValueError('Invalid snapshot')
        backup()
        for n in z.namelist():
            dest=R/n
            dest.parent.mkdir(parents=True,exist_ok=True)
            tmp=dest.with_suffix(dest.suffix+'.restore')
            tmp.write_bytes(z.read(n));tmp.replace(dest)
if __name__=='__main__':
    if len(sys.argv)==1:backup()
    elif sys.argv[1]=='restore':restore(sys.argv[2])
    else:raise SystemExit('Usage: snapshot.py [restore filename.zip]')
