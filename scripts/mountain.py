"""Build data/mountain/: the Anniversary manual (36 units) as lesson blocks, plus Grascii images for its words."""
import os,re,json,html,urllib.request,sys
import urllib.parse
from html.parser import HTMLParser
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));OUT=f'{ROOT}/data/mountain'
SITE='https://greggshorthand.github.io/'
PQ='https://huggingface.co/datasets/grascii/gregg-anniversary-words/resolve/main/data/train-00000-of-00001.parquet'
get=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'gregg-mountain'}),timeout=60).read()
class Page(HTMLParser):
    BLOCK={'p','div','br','li','h1','h2','h3','h4','center','table','tr','blockquote','ol','ul'}
    def __init__(s,n):super().__init__();s.n=n;s.on=s.done=False;s.buf='';s.out=[];s.skip=0
    def flush(s):
        t=' '.join(s.buf.split());s.buf=''
        if not t or s.done:return
        if re.match(r'(Brief Form Drill|Transcription Key|- Next)',t):s.done=True
        elif s.on:s.out.append({'t':t})
        elif re.fullmatch(rf'Unit {s.n}',t):s.on=True
    def handle_starttag(s,t,a):
        a=dict(a)
        if t in('script','style'):s.skip+=1
        if t in s.BLOCK:s.flush()
        if t=='img' and s.on and not s.done:
            s.flush();s.out.append({'img':urllib.parse.urljoin(SITE,a.get('src','')),'alt':a.get('alt','')})
    def handle_endtag(s,t):
        if t in('script','style'):s.skip-=1
        if t in s.BLOCK:s.flush()
    def handle_data(s,d):
        if not s.skip:s.buf+=d
def words(alt,D):
    if alt.strip().lower() in('practice','brief forms'):return[]
    parts=[w.strip(' .').lower() for w in alt.split(':')[-1].split(',')]
    return[D[w]['id'] for w in parts if w in D]
def parse(n,src,D):
    p=Page(n);p.feed(src);p.flush()
    for b in p.out:
        if 'img' in b:b['w']=words(b['alt'],D)
    return p.out
def main():
    try:
        if len(json.load(open(f'{OUT}/index.json'))['units'])==36:return
    except OSError:pass
    D={}
    for l in open(f'{ROOT}/data/grascii/anniversary.jsonl',encoding='utf-8'):
        r=json.loads(l);D[r['id']]=r
    os.makedirs(f'{OUT}/img',exist_ok=True);units={};need=set()
    for n in range(1,37):
        b=parse(n,get(f'{SITE}anunit{n:02d}.html').decode('utf-8','replace'),D)
        if not b:raise SystemExit(f'unit {n}: nothing parsed')
        w=list(dict.fromkeys(x for y in b for x in y.get('w',[])));need.update(w);units[n]=(b,w)
    sys.path.insert(0,f'{ROOT}/scripts');import _miniparquet
    local=f'{ROOT}/data/sources/words.parquet'
    if not os.path.exists(local):
        local='/tmp/words.parquet';open(local,'wb').write(get(PQ))
    img=_miniparquet.read(local)['image.bytes']
    for w in need:open(f'{OUT}/img/{D[w]["row"]}.png','wb').write(img[D[w]['row']])
    for n,(b,w) in units.items():
        json.dump(dict(blocks=b,words={x:dict(word=D[x]['word'],g=D[x]['grascii'],row=D[x]['row']) for x in w}),open(f'{OUT}/u{n}.json','w'),ensure_ascii=False)
    json.dump(dict(units={n:len(w) for n,(b,w) in units.items()}),open(f'{OUT}/index.json','w'))
    print('mountain built:',len(need),'words')
if __name__=='__main__':main()
