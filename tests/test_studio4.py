from pathlib import Path
import sys, re, json, pytest
from urllib.parse import unquote
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'core'),str(ROOT/'scripts')]
from studio4 import plan,rank,styles,read,slug,render
from style_pack import add
from retention import analyze
from quality_gate import check_html_rules
from snapshot import files

example=read(ROOT/'config/example.json')
@pytest.mark.parametrize('key',list(styles()))
def test_plans(key):
    p=plan(dict(example,style=key))
    assert p['id']==key and len(p['palette'])==3 and len(p['choices'])==3

@pytest.mark.parametrize('bad',['../data','NUL','con','file/1','lpt5','x:y',''])
def test_path(bad):
    with pytest.raises(ValueError):slug(bad)
@pytest.mark.parametrize('changes',[{'values':[0,1],'style':'orbit'},{'values':[]},{'values':[2,-1]},{'values':[10,float('nan')]},{'seconds':[1,0,2]},{'lines':['','a','b']},{'lines':['a b c d e f g h i','a','b']}])
def test_bad_data(changes):
    with pytest.raises(ValueError):plan({**example,**changes})
def test_picker():
    assert rank('a cartoon story')[0]=='puppet'
    assert rank('price comparison',[500,400])[0]=='ledger'
    assert rank('শতকরা ভাগ',[100,40])[0]=='orbit'
    assert 'orbit' not in rank('percentage %',[1,3])
def test_mixed():
    p=plan(dict(example,palette='switchboard'))
    assert p['graphic']=='bars' and p['palette']==styles()['switchboard'][3:6]
def test_presets():
    with pytest.raises(ValueError):add('custom-test','test','bars',['#ffffff']*3,'')
def test_analysis():
    curve=[dict(seconds=0,retention_percent=100),dict(seconds=2,retention_percent=90),dict(seconds=4,retention_percent=70)]
    r=analyze({'duration':5,'scenes':[dict(start=0,end=2),dict(start=2,end=5)]},curve)
    assert r[0]==dict(start=2,end=4,points=20,scene=2)
def test_guide_links():
    for href in re.findall(r'\]\(([^)]+)\)',(ROOT/'SKILL.md').read_text(encoding='utf8')):
        if '://' not in href:assert (ROOT/unquote(href.split('#')[0])).exists(),href
def test_template():
    info=check_html_rules(ROOT/'templates/studio4/index.html')
    assert info['html_ok'] and len(info['scenes'])==3
def test_snapshot():
    names={f.relative_to(ROOT).as_posix() for f in files()}
    assert {'SKILL.md','newstyles.md','frontend/studio4.html','templates/studio4/index.html'}<=names
    assert not any(k.startswith(('.env','.git','projects/','exports/','config/local','config/pronunciation')) for k in names)
def test_preview_guard(tmp_path,monkeypatch):
    import studio4
    (tmp_path/'projects').mkdir()
    (tmp_path/'config').mkdir()
    (tmp_path/'templates/studio4').mkdir(parents=True)
    for name in ['config/styles.json','templates/studio4/index.html']:
        (tmp_path/name).write_bytes((ROOT/name).read_bytes())
    monkeypatch.setattr(studio4,'ROOT',tmp_path)
    with pytest.raises(ValueError,match='preview'):render(example,True)


def test_artwork(tmp_path,monkeypatch):
    import studio4
    monkeypatch.setattr(studio4,'ROOT',tmp_path)
    (tmp_path/'assets/studio4').mkdir(parents=True)
    (tmp_path/'config').mkdir()
    (tmp_path/'config/styles.json').write_bytes((ROOT/'config/styles.json').read_bytes())
    (tmp_path/'assets/studio4/a.jpg').write_bytes(b'first')
    brief=dict(example,artwork=['a.jpg','',''])
    with pytest.raises(ValueError):plan(brief)
    brief.update(style='switchboard')
    old=plan(brief)
    (tmp_path/'assets/studio4/a.jpg').write_bytes(b'second')
    assert old!=plan(brief)
    with pytest.raises(ValueError):studio4.art_path('../a.jpg')
def test_recovery(tmp_path,monkeypatch):
    import snapshot
    r=tmp_path/'app';r.mkdir()
    monkeypatch.setattr(snapshot,'R',r)
    monkeypatch.setattr(snapshot,'Vault',tmp_path/'safe')
    (r/'SKILL.md').write_text('version one')
    (r/'.env').write_text('do not include')
    snapshot.backup()
    name=next(snapshot.Vault.glob('*.zip')).name
    (r/'SKILL.md').write_text('version two')
    snapshot.restore(name)
    assert (r/'SKILL.md').read_text()=='version one'
    assert (r/'.env').read_text()=='do not include'
    assert len(list(snapshot.Vault.glob('*.zip')))==2

