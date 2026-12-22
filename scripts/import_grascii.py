"""Import grascii/gregg-anniversary-words (Hugging Face) into data/grascii/anniversary.jsonl.

  python scripts/import_grascii.py path/to/train-00000-of-00001.parquet [--images data/sources/grascii-words]

One row per dictionary form: id, word, grascii (normalized), tokens, units (our ids, '?TOKEN' where we have no unit yet),
disjoined (a ^ between tokens), above_line (a ^ at the end). Images are written only with --images (about 27 MB; keep them out of git).
"""
import sys,os,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import _miniparquet as P
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAP=json.load(open(f'{ROOT}/data/grascii/unit-map.json'))
T2U={k:v['unit'] for k,v in MAP['tokens'].items()}
NEW={k:v['proposed_unit'] for k,v in MAP['missing_units'].items()}
def units_of(tokens):
    out=[]
    for i,t in enumerate(tokens):
        if t=='^':continue
        if t=="'":out.append('h' if i==0 else 'ing')   # a dot first = h, a dot last = -ing/-thing
        elif t in T2U:out.append(T2U[t])
        elif t in NEW:out.append('?'+NEW[t])
        else:out.append('?'+t)
    return out
def main():
    src=sys.argv[1];img=sys.argv[sys.argv.index('--images')+1] if '--images' in sys.argv else None
    c=P.read(src);G=[x.decode() for x in c['grascii_normalized']];L=[x.decode() for x in c['longhand']];B=c['image.bytes']
    seen=set();n=0
    os.makedirs(f'{ROOT}/data/grascii',exist_ok=True)
    with open(f'{ROOT}/data/grascii/anniversary.jsonl','w',encoding='utf-8') as f:
        for i,(g,l) in enumerate(zip(G,L)):
            toks=g.split('-');wid=l.lower();k=wid;j=2
            while k in seen:k=f'{wid}~{j}';j+=1
            seen.add(k);n+=1
            f.write(json.dumps(dict(id=k,word=l,grascii=g,tokens=toks,units=units_of(toks),disjoined='^' in toks[:-1],above_line=toks[-1]=='^',row=i),ensure_ascii=False)+'\n')
            if img:
                os.makedirs(img,exist_ok=True);open(f'{img}/{k.replace("/","_")}.png','wb').write(B[i])
    print('wrote',n,'forms to data/grascii/anniversary.jsonl'+(f' and images to {img}' if img else ''))
if __name__=='__main__':main()
