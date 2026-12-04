"""Write data/rules.jsonl: rules from the Anniversary manual, paraphrased, with citations. Units/variants refer to rule ids."""
import json,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A='anniversary'
def r(id,kind,unit,para,text,units=(),selects=None,verified='manual-text'):
    d=dict(schema=1,id=id,kind=kind,src=dict(book=A,unit=unit,para=para,verified=verified),text=text,units=list(units))
    if selects:d['selects']=selects
    return d
R=[
r('written-by-sound','general',1,1,'Shorthand is written by sound, not spelling. Silent letters are ignored.'),
r('dir-forward','direction',1,3,'k, g, r, l, n, m, t, d and th are written forward, left to right. t, d and th are struck upward from the writing line.',['k','g','r','l','n','m','t','d','th']),
r('dir-down','direction',4,35,'p, b, f, v, ch, j, s and sh are written downward.',['p','b','f','v','ch','j','s','sh']),
r('motion-defined','direction',1,10,'Right motion is clockwise rotation; left motion is counterclockwise. The terms describe rotation, not the direction of travel.'),
r('circle-standalone','direction',1,3,'A circle standing alone (I, he) is written counterclockwise, which is left motion.',['a','e']),
r('curve-depth','shape',1,3,'k and g rest on the line at both ends, with the deep part of the curve at the end. r and l rest on the line like a saucer, with the deep part at the start. k and r are the same size; g and l are the same size. Turned upside down, r and l look like k and g.',['k','g','r','l']),
r('line-length','shape',1,3,'d is about twice the length of t, but rises only about two thirds of the way up the line space.',['t','d']),
r('vowel-groups','general',1,7,'There are twelve vowel sounds in four groups of three. The first two groups are the A group (large circle) and the E group (small circle).',['a','e']),
r('vowel-marking','shape',1,8,'Within a group, the short sound is unmarked, the medium sound takes a dot, the long sound takes a short dash. The same system applies to every vowel group. Marks are seldom needed in practice.',['mark-dot','mark-dash']),
r('circle-single-curve','joining',1,11,'At the start or end of a single curve the circle goes inside the curve and joins at a right angle (a-k, a-g, r-a, l-a).',['a','e']),
r('circle-single-straight','joining',1,12,'At the start or end of a single straight stroke the circle is written with right motion (clockwise): a-d, d-a, a-m, m-a. Keep straight lines straight.',['a','e']),
r('circle-between-angle','joining',2,14,'Where two strokes meet at an angle or point, the circle goes outside the angle (r-a-n, k-a-n). n and m are written slightly longer to make room (n-a-l, m-e-l).',['a','e']),
r('circle-no-angle','joining',2,15,'Where a straight stroke and a curve, or two similar-motion curves, join without an angle, the circle goes inside the curve (r-a-t, t-a-k). The join should be smooth enough that the circle looks inserted afterwards.',['a','e']),
r('circle-same-straights','joining',2,17,'Between straight strokes in the same direction the circle is written with right motion (m-a-m, d-e-d). If the circle were removed, the two lines would blend into one stroke.',['a','e']),
r('circle-opposite-curves','joining',2,18,'Between opposite curves the circle is turned back on the first curve (g-a-l, l-a-g). Without the circle the curves should blend into one continuous stroke.',['a','e']),
r('circle-acute-loop','joining',4,35,'Between very acute angles the circle becomes a loop and both strokes are slightly extended (d-a-sh, sh-a-d).',['a','e']),
r('kr-gl-combinations','shape',2,19,'k+r and g+l are equal curves written flatter and wave-like; kr (or rk) is a little shorter than r and k written separately. For unequal curves (gr, kl) the length difference is kept visible.',['k','g','r','l']),
r('th-shape','shape',2,22,'th is a curved t, only about a third of the line space. The left-hand form is deep at the beginning and flattens toward the end. The right-hand form starts on the right and swings upward. No hook at either end.',['th'],verified='manual-text'),
r('th-select','selection',9,78,'The left-motion th is used before and after o, r and l. In all other cases the right-motion th is used.',['th'],selects={'th.1':'left motion: before or after o, r, l','th.2':'right motion: all other cases'},verified='5000-forms-plate'),
r('downward-proportions','shape',4,35,'b and v span most of the line space but not all of it; p and f about half; both s signs about a quarter. Left s, p and b are deep at the end; right s, f and v are deep at the beginning.',['b','v','p','f','s'],verified='manual-text'),
r('s-select','selection',5,49,'The left s is used before and after p, b, r and l, and after t, d, n, m and o. In all other cases the right s is used.',['s'],selects={'s.left':'before/after p, b, r, l; after t, d, n, m, o','s.right':'all other cases'},verified='5000-forms-plate'),
r('pr-pl-br-bl','shape',4,37,'pr and pl are written in one sweep starting to the left. br and bl are one sweep starting straight down.',['p','b','r','l']),
r('o-hook','shape',7,65,'The o-hook is the lower half of the small elliptical figure. It expresses short o, aw and long o. Its slant is modified before n, m, r and l; it joins downstrokes without an angle.',['o']),
r('oo-hook','shape',10,91,'The oo-hook is the upper part of the small elliptical figure. It expresses short u, short oo and long oo. It is turned under after n and m, and after k or g before r or l.',['oo']),
r('diphthongs','shape',13,112,'Diphthongs are written by joining the signs of their component vowels in sounded order: u = e + oo, ow = ä + oo, oi = aw + e. The diphthong i is the broken circle (a large circle with an indentation), which is treated as a circle for joining.',['diph-u','diph-ow','diph-oi','diph-i']),
r('r-after-vowel','joining',8,71,'After a vowel, r is written as the circle itself with left motion (before straight strokes).',['a','e'],verified='5000-forms-plate'),
r('blend-ted-ded-det','shape',3,26,'Blending d and t into one long stroke expresses the syllables ted, ded and det.',['d','t'],verified='5000-forms-plate'),
r('blend-men-mem','shape',3,27,'Blending m and n into one long stroke expresses men and mem, and similar sounds such as min in minute and mun in money.',['m','n'],verified='5000-forms-plate'),
r('omit-obscure-vowel','general',2,16,'Obscure or neutral vowels are omitted when they add nothing to speed or legibility (taken, maker).'),
r('brief-forms','general',1,3,'Frequent words are written with simple alphabetic characters (brief forms); r stands for are/our/hour, a dot on the line for a/an, a dot at the end of a word for -ing, a large circle for I, a small circle for he.',['mark-dot']),
]
with open(f'{ROOT}/data/rules.jsonl','w') as f:
    for x in R:f.write(json.dumps(x,ensure_ascii=False)+'\n')
print(len(R),'rules')
