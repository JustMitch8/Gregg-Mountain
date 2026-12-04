"""Row-based OCR of the entry labels (digit + word) for pages of 5,000 Most-Used Shorthand Forms."""
import sys,re,json,numpy as np,pytesseract
from PIL import Image
from collections import Counter
def digit_cols(im):
    anchors=[]
    for x0 in(100,560,1080):
        crop=im.crop((x0,150,x0+330,im.size[1]-100));t=pytesseract.image_to_data(crop,output_type=pytesseract.Output.DICT,config='--psm 11')
        xs=[x0+t['left'][i] for i in range(len(t['text'])) if re.fullmatch(r'[1-5]',t['text'][i].strip()) and int(t['conf'][i])>40]
        if len(xs)>=2:anchors.append(int(np.median([x for x in xs if abs(x-np.median(xs))<25])))
    return anchors
def rows(im,dx):
    a=np.array(im.crop((dx-8,0,dx+175,im.size[1])))<150;prof=a.sum(1)>0;out=[];s=None;gap=0
    for y,v in enumerate(prof):
        if v:
            if s is None:s=y
            gap=0;e=y
        elif s is not None:
            gap+=1
            if gap>5:
                if e-s>=8:out.append((s,e));
                s=None
    return [r for r in out if r[1]-r[0]<70]
def page_entries(png):
    im=Image.open(png).convert('L');cols=digit_cols(im);ents=[]
    for ci,dx in enumerate(cols):
        for y0,y1 in rows(im,dx):
            crop=im.crop((dx-8,max(y0-4,0),dx+175,y1+4));c3=crop.resize((crop.size[0]*3,crop.size[1]*3),Image.LANCZOS)
            t=pytesseract.image_to_data(c3,output_type=pytesseract.Output.DICT,config='--psm 7')
            toks=[(t['text'][i].strip(),t['left'][i]//3,t['top'][i]//3,t['width'][i]//3,t['height'][i]//3,int(t['conf'][i])) for i in range(len(t['text'])) if t['text'][i].strip()]
            if len(toks)>=2 and re.fullmatch(r'[1-5]',toks[0][0]) and re.fullmatch(r"[A-Za-z][A-Za-z'’.\-]*\.?",toks[1][0]):
                tx=toks[1];ents.append(dict(col=ci,freq=int(toks[0][0]),word=tx[0].rstrip('.') if tx[0].lower().rstrip('.') not in('mr','mrs') else tx[0],
                  x=dx-8+tx[1],y=max(y0-4,0)+tx[2],w=tx[3],h=tx[4],conf=tx[5]))
    return ents,cols
if __name__=='__main__':
    for pg in sys.argv[1:]:
        e,c=page_entries(f'/home/claude/pg/p-{pg}.png');print(pg,'cols',c,len(e),'entries');print('  ',' '.join(x['word'] for x in e))
