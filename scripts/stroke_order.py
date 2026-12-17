"""Pen order for a word: write the sounds in the order they occur (Gregg, Q's and A's of Shorthand Theory, Q16).

A word is one continuous outline plus dots.  The outline is only ever lifted to place a dot, and the dot is
placed where its sound occurs:
  * h-dot before the first sound            -> dot, then the whole outline          (hat, hear, hill)
  * dot between two sounds                  -> outline up to there, dot, rest        (unhappy = un, h, appy)
  * ing-dot / thing-dot after the last sound -> outline, then dot                    (thing, handling)
The dot sits above the vowel circle that follows its sound, so a dot over a loop is placed where that loop
STARTS (the pen lifts before the vowel, not halfway round it).  Idempotent: already-split outlines are
re-joined first.  Words with more than one separate outline (genuine pen lifts) are left alone.
"""
import math
END_PX=22.0          # a dot this close (along the outline) to either end is first / last, not a split

def _cum(P):
    d=[0.0]
    for a,b in zip(P,P[1:]):d.append(d[-1]+math.hypot(b[0]-a[0],b[1]-a[1]))
    return d
def _join(lines,tol=1.5):
    """concatenate consecutive strokes that touch end-to-start; None if they don't form one outline"""
    P=list(lines[0]['pts'])
    for s in lines[1:]:
        a,b=P[-1],s['pts'][0]
        if math.hypot(a[0]-b[0],a[1]-b[1])>tol:return None
        P+=s['pts'][1:]
    return P
def _loops(P,s,min_len=14.0,close=2.4):
    """arclength intervals where the pen returns to a point it has already visited (circles, loops, joins)"""
    iv=[];n=len(P)
    for j in range(n):
        for i in range(j):
            if s[j]-s[i]<min_len:break
            if math.hypot(P[j][0]-P[i][0],P[j][1]-P[i][1])<close:iv.append((s[i],s[j]));break
    iv.sort();out=[]
    for a,b in iv:
        if out and a<=out[-1][1]+3:out[-1]=(out[-1][0],max(out[-1][1],b))
        else:out.append((a,b))
    return out
def order_strokes(strokes):
    lines=[s for s in strokes if not s.get('dot')];dots=[s for s in strokes if s.get('dot')]
    if not dots or not lines:return strokes
    P=_join(lines)
    if P is None or len(P)<3:return strokes
    s=_cum(P);L=s[-1];loops=_loops(P,s);place=[]
    for d in dots:
        x,y=d['pts'][0];k=min(range(len(P)),key=lambda i:(P[i][0]-x)**2+(P[i][1]-y)**2);at=s[k]
        if at<L-END_PX:
            for a,b in loops:
                if a-2<=at<=b+14:at=a;break      # dot above a vowel loop: placed where the loop starts
        place.append((0.0 if at<=END_PX else (L if at>=L-END_PX else at),d))
    place.sort(key=lambda t:t[0])
    out=[];i0=0;cuts=[a for a,_ in place if 0<a<L]
    for at,d in place:
        if at<=0:out.append(d);continue
        if at>=L:continue
    # build: first-dots, then outline pieces with dots between, then last-dots
    out=[d for at,d in place if at<=0];pos=0;idx=0
    mids=[(at,d) for at,d in place if 0<at<L]
    for at,d in mids:
        k=max(i for i in range(len(P)) if s[i]<=at);seg=P[idx:k+1]
        if len(seg)>=2:out.append(dict(pts=[list(p) for p in seg],dot=False))
        out.append(d);idx=k
    seg=P[idx:]
    if len(seg)>=2:out.append(dict(pts=[list(p) for p in seg],dot=False))
    out+=[d for at,d in place if at>=L]
    return out
