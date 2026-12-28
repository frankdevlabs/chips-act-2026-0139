#!/usr/bin/env python3
"""Consolidated Markdown from a Council compromise PDF (bold = added, strike = deleted).

Usage: council_extract.py PDF --number 'ST 14918/26' [--pages 8-101] [--out FILE] [--skill DIR]
Writes a JSON list of blocks: {kind: article|heading|recital|annex|para, ...} to --out,
and prints a Markdown rendering per article with a generated change note.
Reads structure from PDF geometry; run from the repo root with PYTHONPATH=/tmp/pylib.
"""
import argparse, json, os, re, sys
ap=argparse.ArgumentParser()
ap.add_argument('pdf'); ap.add_argument('--number',required=True); ap.add_argument('--pages')
ap.add_argument('--out'); ap.add_argument('--skill',default='.claude/skills/transcribe-council-extract')
a=ap.parse_args()
sys.path.insert(0,'/tmp/pylib'); sys.path.insert(0,os.path.abspath(a.skill))
import fitz, pdf_changes as pc

doc=fitz.open(a.pdf); n=doc.page_count
pages=pc.parse_pages(a.pages,n) if a.pages else range(1,n+1)

def rows_of(pg):
    lines=pc.horizontal_lines(pg); spans=[]
    # per character: a strike line can cover only part of a span
    for b in pg.get_text('rawdict')['blocks']:
        for l in b.get('lines',[]):
            for s in l['spans']:
                x0,y0,x1,y1=s['bbox']; h=(y1-y0) or 1
                bold=bool(s['flags']&16) or 'Bold' in s.get('font','')
                near=[(a,b_) for a,b_,ly in lines if .25<(ly-y0)/h<.72 and b_>x0 and a<x1]
                run=[]
                for c in s['chars']:
                    cx=(c['bbox'][0]+c['bbox'][2])/2
                    st=any(a-.3<=cx<=b_+.3 for a,b_ in near)
                    if run and run[-1][0]==st: run[-1][1].append(c)
                    else: run.append([st,[c]])
                for st,cs in run:
                    t=''.join(c['c'] for c in cs)
                    if not t.strip() and s['size']<5: continue
                    spans.append(({'text':t,'size':s['size'],'origin':cs[0]['origin'],'bbox':(cs[0]['bbox'][0],y0,cs[-1]['bbox'][2],y1)},(st,bold,False)))
    H=pg.rect.height
    rows=[]
    for s,(st,bo,un) in sorted(spans,key=lambda t:(round(t[0]['origin'][1]),t[0]['bbox'][0])):
        y=s['origin'][1]
        if y>H-62 or y<48: continue
        small=s['size']<8.6
        if rows and (abs(rows[-1]['y']-y)<4 or (small and 0<rows[-1]['y']-y<8) or (rows[-1]['small'] and 0<y-rows[-1]['y']<8)):
            r=rows[-1]; r['s'].append((s,st,bo,small)); 
            if not small: r['y']=y; r['small']=False
        else: rows.append({'y':y,'s':[(s,st,bo,small)],'small':small})
    for r in rows:
        r['s'].sort(key=lambda t:t[0]['bbox'][0])
        vis=[t for t in r['s'] if t[0]['text'].strip()]
        r['x']=vis[0][0]['bbox'][0] if vis else None
        r['x1']=vis[-1][0]['bbox'][2] if vis else None
        r['size']=max((t[0]['size'] for t in vis),default=0)
        r['w']=pg.rect.width
    return [r for r in rows if r['x'] is not None]

SUP='⁰¹²³⁴⁵⁶⁷⁸⁹'
def toks(r):
    out=[]
    for s,st,bo,small in r['s']:
        t=s['text']
        body=r['size']>10
        if body and s['size']<8.6 and t.strip().isdigit(): t='[^%s]'%t.strip()
        out.append((t,st,bo))
    return out
MARK=re.compile(r'^\s*(\(\d{1,3}[a-z]{0,2}\)|\d{1,2}[a-z]{0,2}\.|\([a-z]{1,3}\)|\([ivx]+[a-z]?\)|[–—•-])(?=\s|$)')
def raw(tk): return ''.join(t for t,_,_ in tk)
def join(tk):
    """kept text; a removed run that held or bordered whitespace leaves one space"""
    out=''; gap=False
    for t,st,_ in tk:
        if st:
            if re.search(r'\s',t): gap=True
            continue
        if gap and out and not out[-1].isspace() and t and not t[0].isspace(): out+=' '
        gap=False; out+=t
    out=re.sub(r'\s+',' ',out).strip()
    out=re.sub(r' ([,;:.\)])(?!\.)',r'\1',out); out=re.sub(r'\( ',r'(',out)
    return out
paras=[]; foot=[]
for p in pages:
    R=rows_of(doc[p-1]); prev=None; infoot=False
    for r in R:
        fv=next(t for t in r['s'] if t[0]['text'].strip())
        if fv[3] and fv[0]['text'].strip()[:1].isdigit() and r['x']<64 and prev and r['y']-prev['y']>16 and prev['x']>0:
            infoot=True; foot.append({'p':p,'t':[(s0['text'],st0,b0) for s0,st0,b0,_ in r['s']]}); continue
        if infoot and r['size']>=10.6:
            foot[-1]['t']+=[(' ',False,False)]+[(s0['text'],st0,b0) for s0,st0,b0,_ in r['s']]; continue
        if r['size']<10.6 and (infoot or r['y']>300) and not any(q['size']>10.6 and q['y']>r['y'] for q in R):
            infoot=True; t=toks(r)
            if re.match(r'^\s*\d+\s',raw(t)) and r['s'][0][0]['size']<8.6 or not foot: foot.append({'p':p,'t':t})
            else: foot[-1]['t']+=[(' ',False,False)]+t
            continue
        t=toks(r); txt=raw(t); cx=(r['x']+r['x1'])/2
        centred=abs(cx-r['w']/2)<8 and r['x']>120 and r['x1']<r['w']-120 or bool(re.match(r'\s*(Article \d+[a-z]*|SECTION \d+|CHAPTER [IVX]+|TITLE [IVX]+|ANNEX [IVX]+)\s*$',txt,re.I)) and r['x']>150
        HEAD=re.match(r'\s*(~*)(Article \d+[a-z]*|SECTION \d+|CHAPTER [IVX]+|TITLE [IVX]+|ANNEX [IVX]+)\b',txt,re.I)
        if centred and not HEAD and r['size']<13.5 and not (paras and paras[-1]['c']): centred=False
        gap=(r['y']-prev['y']) if prev else None
        if paras and paras[-1]['c'] and re.match(r'\s*Article \d+[a-z]*\s*$',raw(paras[-1]['t'])) and gap and gap<27: centred=True
        m=MARK.match(txt) and r['x']<175 and not centred
        new=not paras or m or centred!=paras[-1]['c'] or (centred and (gap is None or gap>26 or re.match(r'\s*Article \d',txt)))
        if not new and gap is not None and gap>26.5: new=True
        if not new and prev is None:   # page turn: same paragraph unless the last one ended
            last=raw(paras[-1]['t']).rstrip(); new=bool(re.search(r'[.;:]$',last)) or abs(r['x']-paras[-1]['xl'])>12
        if not new and prev is not None and r['x']<paras[-1]['xl']-8 and paras[-1]['n']>1: new=True
        if new: paras.append({'p':p,'x':r['x'],'xl':r['x'],'c':centred,'t':t,'n':1,'size':r['size']})
        else:
            q=paras[-1]; q['t']+=([] if re.search(r'\w-\s*$',raw(q['t'])) and not re.match(r'\s*(and|or)\b',raw(t)) else [(' ',False,False)])+t; q['n']+=1; q['xl']=r['x'] if q['n']==2 or r['x']<q['xl'] else q['xl']
        prev=r
def stat(tk):
    s=sum(len(t.strip()) for t,x,b in tk if x); b=sum(len(t.strip()) for t,x,bo in tk if bo and not x)
    pl=sum(len(t.strip()) for t,x,bo in tk if not bo and not x)
    tol=max(4,int(.02*(s+b+pl)))
    if s and b+pl<=tol: return 'deleted'
    if b and s+pl<=tol: return 'new'
    return 'same' if s==0 and b==0 else 'amended'
out=[]
for q in paras:
    k=join(q['t']); rw=re.sub(r'\s+',' ',raw(q['t'])).strip()
    out.append({'p':q['p'],'x':round(q['x']),'c':q['c'],'size':round(q['size'],1),'text':k,'raw':rw,'status':stat(q['t']),
      'marked':re.sub(r'\s+',' ',''.join(('~~%s~~'%t if s else '**%s**'%t if b else t) if t.strip() else t for t,s,b in q['t']))})
fn=[{'p':f['p'],'text':join(f['t']),'raw':re.sub(r'\s+',' ',raw(f['t'])).strip(),'status':stat(f['t'])} for f in foot]
json.dump({'number':a.number,'paras':out,'foot':fn},open(a.out,'w') if a.out else sys.stdout,ensure_ascii=False,indent=0)
