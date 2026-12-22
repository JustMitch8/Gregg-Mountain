"""Tiny pure-python parquet reader (just enough for the Hugging Face grascii dataset: uncompressed/snappy, PLAIN and RLE_DICTIONARY, optional columns).
Exists because pyarrow is not always installable. Usage: cols = read(path) -> {column name: [bytes|None]}"""
import struct
class R:
    def __init__(s,b,p=0):s.b=b;s.p=p
    def byte(s):v=s.b[s.p];s.p+=1;return v
    def varint(s):
        r=0;sh=0
        while True:
            c=s.byte();r|=(c&0x7f)<<sh
            if not c&0x80:return r
            sh+=7
    def zz(s):n=s.varint();return (n>>1)^-(n&1)
    def binary(s):n=s.varint();v=s.b[s.p:s.p+n];s.p+=n;return v
    def value(s,t):
        if t in(1,2):return t==1
        if t==3:return s.byte()
        if t in(4,5,6):return s.zz()
        if t==7:v=struct.unpack('<d',s.b[s.p:s.p+8])[0];s.p+=8;return v
        if t==8:return s.binary()
        if t in(9,10):
            h=s.byte();n=h>>4;et=h&15
            if n==15:n=s.varint()
            return [s.value(et) if et not in(1,2) else bool(s.byte()==1) for _ in range(n)]
        if t==12:return s.struct()
        if t==11:
            n=s.varint()
            if n==0:return {}
            kv=s.byte();kt,vt=kv>>4,kv&15
            return {s.value(kt):s.value(vt) for _ in range(n)}
        raise ValueError(t)
    def struct(s):
        d={};last=0
        while True:
            h=s.byte()
            if h==0:return d
            delta=h>>4;t=h&15
            fid=last+delta if delta else s.zz()
            last=fid
            d[fid]=s.value(t)

"""Minimal pure-python reader for the HF 'train-*.parquet' layout (uncompressed or snappy, PLAIN / RLE_DICTIONARY, optional fields)."""
def snappy_decompress(b):
    p=0;n=0;sh=0
    while True:
        c=b[p];p+=1;n|=(c&0x7f)<<sh
        if not c&0x80:break
        sh+=7
    out=bytearray()
    while p<len(b):
        t=b[p];p+=1;k=t&3
        if k==0:
            ln=t>>2
            if ln>=60:
                nb=ln-59;ln=int.from_bytes(b[p:p+nb],'little');p+=nb
            ln+=1;out+=b[p:p+ln];p+=ln
        else:
            if k==1:ln=((t>>2)&7)+4;off=((t>>5)<<8)|b[p];p+=1
            elif k==2:ln=(t>>2)+1;off=int.from_bytes(b[p:p+2],'little');p+=2
            else:ln=(t>>2)+1;off=int.from_bytes(b[p:p+4],'little');p+=4
            s=len(out)-off
            if off>=ln:out+=out[s:s+ln]
            else:
                for i in range(ln):out.append(out[s+i])
    assert len(out)==n,(len(out),n)
    return bytes(out)
def rle_hybrid(b,p,width,count,end=None):
    out=[];
    while len(out)<count:
        h=0;sh=0
        while True:
            c=b[p];p+=1;h|=(c&0x7f)<<sh
            if not c&0x80:break
            sh+=7
        if h&1:
            groups=h>>1;nb=groups*width;chunk=int.from_bytes(b[p:p+nb],'little');p+=nb
            mask=(1<<width)-1
            for i in range(groups*8):out.append((chunk>>(i*width))&mask)
        else:
            run=h>>1;v=int.from_bytes(b[p:p+(width+7)//8],'little') if width else 0;p+=(width+7)//8;out+= [v]*run
    return out[:count],p
def read_column(b,chunk,maxdef):
    m=chunk[3];codec=m[4];nvals=m[5];off=m.get(11) or m[9];vals=[];dic=None;got=0
    while got<nvals:
        r=R(b,off);ph=r.struct();hl=r.p-off;csz=ph[3];usz=ph[2];raw=b[r.p:r.p+csz];off=r.p+csz
        data=snappy_decompress(raw) if codec==1 else raw
        t=ph[1]
        if t==2:
            n=ph[7][1];dic=[];q=0
            for _ in range(n):
                l=struct.unpack('<I',data[q:q+4])[0];q+=4;dic.append(data[q:q+l]);q+=l
            continue
        assert t==0,'only data page v1 supported (got %d)'%t
        dh=ph[5];n=dh[1];enc=dh[2];q=0
        if maxdef:
            L=struct.unpack('<I',data[q:q+4])[0];q+=4
            bw=maxdef.bit_length();defs,_=rle_hybrid(data,q,bw,n);q+=L
        else:defs=[maxdef]*n
        nn=sum(1 for d in defs if d==maxdef);page=[]
        if enc==0:
            for _ in range(nn):
                l=struct.unpack('<I',data[q:q+4])[0];q+=4;page.append(data[q:q+l]);q+=l
        elif enc in(2,8):
            bw=data[q];q+=1;idx,_=rle_hybrid(data,q,bw,nn);page=[dic[i] for i in idx]
        else:raise ValueError('encoding %d'%enc)
        it=iter(page);vals+=[next(it) if d==maxdef else None for d in defs];got+=n
    return vals
def read(path):
    b=open(path,'rb').read();n=struct.unpack('<I',b[-8:-4])[0];meta=R(b[-8-n:-8]).struct()
    cols={};
    for rg in meta[4]:
        for c in rg[1]:
            name='.'.join(x.decode() for x in c[3][3]);maxdef=2 if name.startswith('image.') else 1
            cols.setdefault(name,[]).extend(read_column(b,c,maxdef))
    return cols
