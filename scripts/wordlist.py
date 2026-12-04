"""OCR pages of 5,000 Most-Used Shorthand Forms into entries: (page, column, label box, frequency digit, paragraph)."""
import sys,re,json,pytesseract
from PIL import Image
STRIPS=[(150,420),(620,890),(1140,1410)]
def page_entries(png):
    im=Image.open(png).convert('L');ents=[];heads=[]
    # headings: full-width OCR for paragraph numbers
    d=pytesseract.image_to_data(im,output_type=pytesseract.Output.DICT,config='--psm 4')
    lines={}
    for i,t in enumerate(d['text']):
        if t.strip():lines.setdefault((d['block_num'][i],d['par_num'][i],d['line_num'][i]),[]).append(i)
    for k,ix in lines.items():
        txt=' '.join(d['text'][i] for i in ix);y=min(d['top'][i] for i in ix)
        m=re.match(r'^(\d{1,3})(?:-(\d{2,3}))?\.\s*[A-Z]',txt)
        if m and d['left'][ix[0]]<400:heads.append((y,int(m.group(1)),txt[:50]))
        elif re.match(r'^UNIT\s*\d',txt):heads.append((y,None,txt))
    for ci,(x0,x1) in enumerate(STRIPS):
        crop=im.crop((x0,0,x1,im.size[1]));t=pytesseract.image_to_data(crop,output_type=pytesseract.Output.DICT,config='--psm 11')
        T=[dict(txt=t['text'][i].strip(),x=x0+t['left'][i],y=t['top'][i],w=t['width'][i],h=t['height'][i],conf=int(t['conf'][i])) for i in range(len(t['text'])) if t['text'][i].strip()]
        digs=[k for k in T if re.fullmatch(r'[1-5]',k['txt'])]
        for k in T:
            if not re.fullmatch(r"[A-Za-z][A-Za-z'’.\-]*\.?",k['txt']) or k['conf']<35 or len(k['txt'])<1:continue
            dg=[d for d in digs if 5<k['x']-d['x']<75 and abs((d['y']+d['h']/2)-(k['y']+k['h']/2))<14]
            if dg:ents.append(dict(col=ci,freq=int(dg[0]['txt']),word=k['txt'].rstrip('.') if k['txt'].lower().rstrip('.') not in('mr','mrs') else k['txt'],x=k['x'],y=k['y'],w=k['w'],h=k['h'],conf=k['conf']))
    return ents,sorted(heads)
if __name__=='__main__':
    for pg in sys.argv[1:]:
        e,h=page_entries(f'/home/claude/pg/p-{pg}.png');print(pg,len(e),'entries; heads',[(y,p) for y,p,_ in h]);print('  ',[x['word'] for x in e][:60])
