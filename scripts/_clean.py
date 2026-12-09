"""Normalise a human trace event: drop repeated points (same or older timestamp, or <0.2 image px from the last kept point)."""
def clean(e):
    tot0=tot1=0
    for st in e['trace']['strokes']:
        if st.get('dot') or len(st['pts'])<3:continue
        P=st['pts'];T=st.get('t');Q=st.get('p');keep=[0];tot0+=len(P)
        for i in range(1,len(P)):
            j=keep[-1]
            if T and T[i]<=T[j]:continue
            if ((P[i][0]-P[j][0])**2+(P[i][1]-P[j][1])**2)**.5<0.2 and i!=len(P)-1:continue
            keep.append(i)
        st['pts']=[P[i] for i in keep]
        if T:st['t']=[T[i] for i in keep]
        if Q:st['p']=[Q[i] for i in keep]
        tot1+=len(keep)
    if tot0 and 'cleaned' not in e['trace']:e['trace']['cleaned']=dict(points_before=tot0,points_after=tot1)
    return e
