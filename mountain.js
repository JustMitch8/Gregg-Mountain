/* The Mountain: 12 peaks (chapters) x 3 camps (units). Unlocked words live in P.m, so backups carry them. */
(()=>{P.m=P.m||{};P.mc=P.mc||{};
const get=f=>fetch('data/mountain/'+f).then(r=>{if(!r.ok)throw 0;return r.json()});
const esc=s=>s.replace(/[&<>"]/g,c=>'&#'+c.charCodeAt(0)+';');
const md=s=>esc(s);let U,n,back;
const css=document.createElement('style');css.textContent='.mt img{max-width:100%;background:#fff;border-radius:6px}.mt .w{margin:3px}.mt .w.ok{border-color:var(--ok)}.mt .w.right{border:2px solid var(--ok);animation:pop .4s}.mt .w.wrong{border:2px solid #c33;animation:shake .3s}@keyframes pop{50%{transform:scale(1.12)}}@keyframes shake{25%{transform:translateX(-5px)}75%{transform:translateX(5px)}}#tr{position:fixed;inset:0;z-index:50;background:#fff;color:#111;display:flex;flex-direction:column;padding:env(safe-area-inset-top) 8px env(safe-area-inset-bottom)}#tr .bx{position:relative;margin:auto;width:min(100%,600px);height:min(65vh,400px)}#tr .bx img,#tr .bx canvas{position:absolute;inset:0;width:100%;height:100%}#tr .bx img{object-fit:contain;padding:12%;box-sizing:border-box;opacity:.28}#tr .bx canvas{touch-action:none}#tr button{margin:8px 4px;padding:10px 16px}';document.head.append(css);
/* Hand-made components per unit. "before" = the paragraph the component sits in front of. */
const SIGNS=[['k','K','can'],['g','G','go,good'],['r','R','are,our,hour'],['l','L','will,well'],['n','N','in,not'],['m','M','am,more'],['t','T','it,at'],['d','D','would'],['h','H (dot)','a,an'],['th','Th (left)','the'],['th2','Th (right)','there,their'],['a','Large circle','I'],['e','Small circle','he']].map(([id,l,w])=>({id,l,w:w.split(',')}));
const GW={"ray": 12267, "law": 8231, "day": 3219, "there": 15674, "go": 5891, "hear": 6290, "head": 6261, "hay": 6248, "here": 6383, "gay": 5753, "hill": 6454, "eke": "u1-eke", "egg": "u1-egg", "ache": "u1-ache", "key": "u1-key", "ear": 4252, "ill": "u1-ill", "air": "u1-air", "ail": "u1-ail", "array": "u1-array", "airy": "u1-airy", "alley": "u1-alley", "hack": "u1-hack", "hag": "u1-hag", "deed": 3340, "market": 8898, "data": 3208, "rattle": 12252, "train": 15997, "main": 8761, "gate": 5739, "linen": 8461, "great": 6002, "take": 15358, "lead": 8246, "of": 10103, "writ": 17688, "maker": 8780, "that": 15640, "dark": 3205, "late": 8191, "ready": 12282, "eager": 4249, "limit": 8445, "need": 9718, "truly": 16217, "green": 6012, "team": 15460, "dear": 3239, "rate": 12236, "two": 16295, "end": 4532, "but": 1631, "you": 17731, "raid": 12173, "grain": 5955, "without": 17574, "were": 17423, "greed": 6007, "read": 12272, "mark": 8894, "with": 17566, "was": 17346, "delay": 3415, "red": 12444, "wreck": 17673, "by": 1651, "sir": 14014, "mean": 8982, "taken": 15360, "milk": 9175, "minute": 9212, "his": 6471, "again": 394, "rail": 12174, "men": 9055, "needed": 9719, "into": 7724, "eliminate": 4399, "debt": 3264, "like": 8429, "desire": 3595, "metal": 9111, "any": 689, "limited": 8448, "than": 15632, "league": 8251, "error": 4748, "when": 17447, "country": 2962, "enemy": 4549, "gain": 5691, "month": 9408, "remain": 12636, "man": 8818, "minimum": 9201, "where": 17451, "what": 17439, "then": 15653, "many": 8873, "rain": 12180, "today": 15870, "make": 8779, "other": 10325, "time": 15821, "dream": 4183, "money": 9375, "they": 15702, "memory": 9054, "little": 8518, "hand": 6146, "have": 6242, "come": 2308, "lesson": 8340, "plate": 11175, "put": 12022, "paper": 10524, "player": 11193, "over": 10365, "neighbor": 9737, "after": 388, "brief": 1533, "able": 35, "helper": 6354, "for": 5466, "play": 11192, "every": 4839, "base": 1225, "under": 16476, "self": 13633, "trace": 15967, "less": 8335, "space": 14295, "sale": 13291, "phrase": 11039, "spell": 14341, "pass": 10611, "salary": 13290, "spare": 14300, "I will": "ph-i-will", "he can": "ph-he-can", "it will": "ph-it-will", "in the": "ph-in-the"};
const KEYS={"gregg005": "He can go there in an hour. I will not go. It would not go well in there. He will not go there will he? At the hour I am going. Good, I will go there. Will he not go? Are there more in there?", "sd004": "He lay there in the air. I cannot go. I will not go. Ray is ill. He cannot hear Lee.", "sd005": "I am aiming at him. I hit him in the knee. Eddy is aiming at me. He hit me in the head.", "gregg013": "A day here in the good air will aid her. I can not hear him well, can he hear me? The hat lay there an hour. Her gay air will not go well here. I am willing; Ema may go in an hour. Amy hid her hat in the tree. I can go there in a day. Ray will aid her at the hill. I am ill; I cannot go. Are there more going in the dray? I hear Eddy will aid me in Erie in May. Ella will not heat the tea. He can go there in an hour. He lay there an hour. A good aim will aid him, will it not? In an hour he will go. I will go in an hour. The tea tray lay there an hour.", "sd007": "Take the lad to the deck. He is late. The red tag and ticket were at the gate.", "gregg026": "Henry Hale led our team in the great game. It was a dreary gray day but Len Allen made ready to take the trail without delay. He will lead the attack in the grain market. He and I will meet you at the end of the lake at two. Dear Sir; I hear that you are going to the meeting at Helena. I am going too. Would you be willing to meet me at the train at two and take me to the meeting with you? Yours truly. Dear Sir; I am ready to add you to the limit in getting the linen you will need. I can meet you in Erie by the middle of May with the main data. That will not be too late, will it? Yours truly.", "gregg032": "Our country will like you to be great in aim and in deed. He added that the money would be needed today. They meant that the man would remain here a month, did they not? What time of day was it that he met you? Mr Earl: Mary Keller would like to take a little time to go to the meeting of the Marketing League at Reading. I hear that it is to be a great meeting. Mary will gain by it. You and I will too. Are you willing? Yours truly. Dear Sir: the grain market is lagging today. I am not taking any more grain but I will get into the market again when money is at the minimum rate. Would you be willing to go in with me then? Yours truly.", "trans03": "You will need a keen memory when you go to the market today. When you take the grain to the mill you can get your money. Many of our men will go to the train in the rain to greet the team. I am not any more eager to be in debt to you than you are. I am ready to go the limit in getting you the money you need. He had a great desire to read, but he had little time and his reading was limited. I am not willing to go by train, but you can make me a minimum rate by air and rail. The data you need will be ready by the middle of the month. The mill was then making a good metal tag at the rate of eighty a minute. In his dream he was being attacked in the dark by an enemy. Dear Sir: I am eager to eliminate without any more delay the error made in the minimum drain rate to Erie. I can meet you at Erie any day you desire. My time is limited and I cannot be there more than a day. It would be well to get all the data in hand by the time you are ready to do. I will meet you any day you can be there. Yours truly.", "sd018": "He put his key by his hat. Will you have Ray get it for Lee? It is getting late.", "sd017": "His helper placed the wrapper in the paper plate. The player will come by plane.", "sd019": "His neighbor teaches members to play bridge. His bridge lesson was brief. He is not able to play well."};
const SP={"aid": ["a", "d"], "aim": ["a", "m"], "aiming": ["a", "m", "ing"], "air": ["a", "r"], "amy": ["a", "m", "e"], "cannot": ["k", "n"], "dray": ["d", "r", "a"], "eddy": ["e", "d", "e"], "ella": ["e", "l", "a"], "ema": ["e", "m", "a"], "erie": ["e", "r", "e"], "going": ["g", "ing"], "hat": ["h", "a", "t"], "heat": ["h", "e", "t"], "her": ["h", "e", "r"], "hid": ["h", "e", "d"], "him": ["h", "e", "m"], "hit": ["h", "e", "t"], "ill": ["e", "l"], "knee": ["n", "e"], "lay": ["l", "a"], "lee": ["l", "e"], "may": ["m", "a"], "me": ["m", "e"], "tea": ["t", "e"], "tray": ["t", "r", "a"], "tree": ["t", "r", "e"], "willing": ["l", "ing"], "is": ["s"], "dig": ["d", "e", "g"], "rid": ["r", "e", "d"], "ticket": ["t", "e", "k", "e", "t"], "tag": ["t", "a", "g"], "tack": ["t", "a", "k"], "deck": ["d", "e", "k"], "riddle": ["r", "e", "d", "l"], "dad": ["d", "a", "d"], "rag": ["r", "a", "g"], "lake": ["l", "a", "k"], "kill": ["k", "e", "l"], "cream": ["k", "r", "e", "m"], "eagle": ["e", "g", "l"], "glen": ["g", "l", "e", "n"], "crane": ["k", "r", "a", "n"], "glee": ["g", "l", "e"], "glare": ["g", "l", "a", "r"], "creed": ["k", "r", "e", "d"], "glean": ["g", "l", "e", "n"], "acre": ["a", "k", "r"], "crate": ["k", "r", "a", "t"], "gleam": ["g", "l", "e", "m"], "gray": ["g", "r", "a"], "greet": ["g", "r", "e", "t"], "clay": ["k", "l", "a"], "grim": ["g", "r", "e", "m"], "clan": ["k", "l", "a", "n"], "ark": ["a", "r", "k"]};
const BRIEF=["can", "go", "good", "are", "our", "hour", "will", "well", "in", "not", "am", "more", "it", "at", "would", "a", "an", "the", "there", "their", "i", "he"];
const words=t=>[...new Set(t.toLowerCase().match(/[a-z]+/g))].map(w=>BRIEF.includes(w)?"word:"+(w=="i"?"I":w):GW[w]?"gw:"+w:"sp:"+w);
const rv=(t,l)=>l.map(x=>'rev:'+x+'@'+t),wd=l=>l.split(' ').map(x=>'word:'+x),gw=l=>l.split(' ').map(x=>'gw:'+x),cp=f=>['copy:'+f];
/* at = the card follows these words in the text; img = the card follows that plate */
const LESSON={1:[
 {img:'gregg002',title:'Learn the signs',note:'Trace each sign, then write it freehand. Passing it unlocks its brief-form words.',items:SIGNS.map(x=>'sign:'+x.id),words:1},
 {at:'from the line of writing.',title:'Upward strokes: th, t, d',note:'These are struck upwards from the line.',items:rv('up',['th','th2','t','d'])},
 {at:'gem, magic.',title:'Hard g',note:'Write g (“gay”).',items:rv('gay',['g']),quiz:['Which word has this g?',['game','gem','magic'],'game']},
 {at:'placed over the vowel.',title:'Aspirate h',note:'A dot over the vowel.',items:[...rv('asp',['h']),...gw('hay')]},
 {at:'by a small circle.',title:'Dots and circles',note:'a/an is a dot; I is a large circle, he a small one.',items:wd('a an I he')},
 {img:'sd001',title:'The curves: k, g, r, l',note:'Deep at the end for k and g, at the beginning for r and l. k matches r in size, g matches l.',items:rv('curve',['k','g','r','l'])},
 {img:'sd014',title:'The straight lines: n, m, t, d',note:'Watch the lengths.',items:rv('line',['n','m','t','d'])},
 {img:'gregg003',title:'Phrasing',note:'Trace each phrase, then write it from memory without lifting.',items:['gw:I will','gw:he can','gw:it will','gw:in the']},
 {img:'gregg004',title:'Punctuation',note:'Copy each mark.',items:cp('gregg004')},
 {img:'gregg005',title:'Sentence drill',note:'Write one sentence at a time. Tap a word for a clue.',items:cp('gregg005')},
 {img:'gregg008',title:'A and E groups',note:'Large circle for the a group, small circle for the e group.',items:rv('vow',['a','e']),quiz:['The short i of “din” belongs to which group?',['A group','E group'],'E group']},
 {at:'they are seldom used.',title:'Marking vowels',note:'',items:[],quiz:['How is the medium sound marked?',['A dot','A dash','Not marked'],'A dot']},
 {img:'gregg010',title:'Writing motion',note:'Copy both motions.',items:cp('gregg010'),quiz:['Right motion is…',['clockwise','counterclockwise'],'clockwise']},
 {img:'sd002',title:'Circle on a curve',note:'The circle goes inside the curve. Copy the joinings.',items:cp('sd002')},
 {img:'gregg011',title:'New words: circle on a curve',note:'',items:cp('gregg011')},
 {at:'He cannot hear Lee.',title:'Sentences: circles and curves',note:'Write one sentence at a time. Tap a word for a clue.',items:[...cp('sd004')]},
 {img:'sd003',title:'Circle on a straight line',note:'Right motion. Copy a-d, d-a, a-m, m-a.',items:[...cp('sd003'),...gw('day')]},
 {img:'gregg012',title:'New words: circle on a straight line',note:'',items:cp('gregg012')},
 {at:'He hit me in the head.',title:'Sentences: circles and straight lines',note:'Write one sentence at a time. Tap a word for a clue.',items:[...cp('sd005')]},
 {img:'gregg013',title:'Reading and dictation',note:'Write one sentence at a time. Tap a word for a clue.',items:cp('gregg013')}]};
const CHARTS={"gregg015": "writ raid dig rid ticket tag red tack taken read take rattle rate deck riddle", "gregg016": "deed dad mean main", "gregg017": "wreck rag lake kill", "gregg018": "cream eagle glen crane glee glare creed glean acre crate gleam maker", "gregg019": "gray green eager grain greet clay greed grim clan", "gregg020": "ark dark mark milk"};
const chart=(f,title)=>({img:f,title,note:'Learn each new word.',items:CHARTS[f].split(' ').map(w=>GW[w]?'gw:'+w:'sp:'+w+'@'+f)});
const pad=(f,title,note,quiz)=>({img:f,title,note,items:cp(f),quiz});
LESSON[2]=[
 pad('sd008','Circle outside an angle','Copy r-a-n and k-a-n.',['Where strokes form an angle, the circle goes…',['inside it','outside it'],'outside it']),
 pad('sd009','n-a-l and m-e-l','Lengthen n and m a little.'),
 pad('gregg014','Circles between strokes','Copy each outline.'),
 pad('sd006','Circle inside the curve','Copy r-a-t and t-a-k.',['With no angle, the circle goes…',['inside the curve','outside the curve'],'inside the curve']),
 chart('gregg015','New words: inside the curve'),
 {img:'sd007',title:'Sentences',note:'Write one sentence at a time. Tap a word for a clue.',items:cp('sd007')},
 {at:'a more facile outline.',title:'Omitted vowels',note:'',items:[],quiz:['Which vowel is left out of “taken”?',['a','e'],'e']},
 pad('sd010','Between straight strokes','Copy m-a-m and d-e-d.',['Which motion is the circle?',['right','left'],'right']),
 chart('gregg016','New words: straight strokes'),
 chart('gregg017','New words: opposite curves'),
 pad('sd011','g-a-l and l-a-g','Turn the circle back on the first curve.'),
 pad('sd012','Kr, Gl and Rk','Keep the curves shallow.'),
 chart('gregg018','New words: kr and gl'),
 pad('sd013','Gr and Kl','Show the difference in length.'),
 chart('gregg019','New words: gr and kl'),
 chart('gregg020','New words: rk and lk'),
 {img:'sd015',title:'The signs for th',note:'Compare th with its parent stroke, t.',items:rv('th2u',['t','th','th2'])},
 pad('gregg021','Words with th','Copy each outline.'),
 pad('gregg024','Brief forms','Copy the forms you have the letters for.'),
 pad('gregg025','Business abbreviations','Copy each one.'),
 {img:'gregg026',title:'Reading and dictation',note:'Write one sentence at a time. Tap a word for a clue.',items:cp('gregg026')}];
/* blended strokes: the parent stroke, lengthened */
try{for(const[id,from,l]of[['ded','d','Ted / Ded / Det'],['men','m','Men / Mem']]){if(!I[id]){const m=document.getElementById('meas');m.setAttribute('d',D(I[from]));const L=m.getTotalLength(),p=[...Array(25)].map((_,i)=>m.getPointAtLength(L*i/24)),a=p[0],z=p[24],cx=(a.x+z.x)/2,cy=(a.y+z.y)/2;
 I[id]={...I[from],id,d:'M'+p.map(q=>(cx+(q.x-cx)*1.6).toFixed(1)+' '+(cy+(q.y-cy)*1.6).toFixed(1)).join(' L'),dots:[]}}SIGNS.push({id,l,w:[]})}}catch(e){console.warn('blends',e)}
LESSON[3]=[
 {img:'gregg027',title:'New sign: ted, ded, det',note:'d and t blended into one long upward stroke.',items:['sign:ded',...cp('gregg027')],quiz:['“det” usually comes at the…',['beginning of a word','end of a word'],'beginning of a word']},
 {img:'gregg028',title:'New sign: men, mem',note:'m and n blended into one long stroke.',items:['sign:men',...cp('gregg028')]},
 pad('gregg029','Frequent-word drill','Copy each outline.'),
 {img:'gregg030',title:'Brief forms',note:'Learn each word, then copy the whole chart.',items:[...["were", "where", "when", "what", "other", "time", "into"].map(w=>'gw:'+w),...cp('gregg030')]},
 {at:'should not be phrased.',title:'Phrasing rules',note:'',items:[],quiz:['A pronoun is generally joined to the word…',['before it','after it'],'after it']},
 pad('gregg031','Phrase drill','Write each phrase without lifting.'),
 {img:'gregg032',title:'Reading and dictation',note:'Write one sentence at a time. Tap a word for a clue.',items:cp('gregg032')},
 {at:'Yours truly,',title:'Writing practice',note:'Write from the longhand. Tap Plate to compare with the manual’s shorthand.',items:cp('trans03')}];
try{for(const[id,l]of[['ls','S (left)'],['p','P'],['b','B'],['rs','S (right)'],['f','F'],['v','V'],['sh','Sh'],['ch','Ch'],['j','J']])SIGNS.push({id,l,w:[]})}catch(e){}
/* use the approved blend shapes where the app already has them */
fetch('data/export/app-shapes.json').then(r=>r.json()).then(j=>{for(const[id,k]of[['ded','ted-ded'],['men','men-mem']]){const x=j.shapes[k];if(x&&x.d&&I[id])Object.assign(I[id],{d:x.d,dots:x.dots||[]})}}).catch(()=>{});
const say=(c,quiz)=>Object.assign(c,{quiz});
LESSON[4]=[
 {img:'gregg034',title:'The downward signs',note:'All are written downwards. Trace, then write from memory.',items:['ls','p','b','rs','f','v','sh','ch','j'].map(x=>'sign:'+x),quiz:['Which strokes are the smallest?',['s and sh','b and v'],'s and sh']},
 {img:'sd016',title:'Left-motion curves: s, p, b',note:'Deep at the end. Keep the three sizes distinct.',items:rv('left',['ls','p','b']),quiz:['Where is the deep part of right s, f and v?',['beginning','end'],'beginning']},
 {img:'sd016',title:'Right-motion curves: s, f, v',note:'Deep at the beginning.',items:rv('right',['rs','f','v'])},
 {img:'sd018',title:'Sentences: left-motion curves',note:'Write one sentence at a time. Tap a word for a clue.',items:cp('sd018')},
 pad('sd020','Circle with b and v','Copy b-a, a-v, a-b, v-a. Don’t retrace the consonant.'),
 pad('sd021','Same-motion strokes','Copy p-a-r and k-a-f.'),
 pad('sd022','Opposite-motion strokes','Start r or l before the circle is complete.'),
 pad('sd023','Very acute angles','Copy d-a-sh and sh-a-d, with the vowel as a loop.'),
 pad('gregg036','Movement drill: pr and pl','One sweep, starting to the left.',['pr and pl start…',['to the left','straight down'],'to the left']),
 {img:'sd017',title:'Sentences: pr and pl',note:'Write one sentence at a time. Tap a word for a clue.',items:cp('sd017')},
 pad('gregg037','Movement drill: br and bl','One sweep, starting down.',['br and bl start…',['to the left','down'],'down']),
 {img:'sd019',title:'Sentences: br and bl',note:'Write one sentence at a time. Tap a word for a clue.',items:cp('sd019')},
 pad('gregg038','Movement drill: fr and fl','Round the angle.'),
 pad('gregg039','Frequent-word drill','Copy each outline.'),
 {img:'gregg040',title:'Brief forms',note:'Copy the whole chart, then the words below.',items:[...cp('gregg040'),...["over", "after", "every"].map(w=>'gw:'+w)]},
 pad('gregg041','Helping-verb phrases','“been” after have, has or had is written b.'),
 pad('gregg042','Business abbreviations','Copy each one.'),
 {img:'gregg043',dict:1,title:'Reading and dictation',note:'Write one sentence at a time. Tap a word for a clue.',items:cp('gregg043')}];
try{if(!I.ss)I.ss={...I.ls,id:'ss'};SIGNS.push({id:'ss',l:'Ses',w:[]})}catch(e){}
fetch('data/export/app-shapes.json').then(r=>r.json()).then(j=>{const x=j.shapes.ss;if(x&&x.d&&I.ss)Object.assign(I.ss,{d:x.d,dots:x.dots||[]})}).catch(()=>{});
Object.assign(CHARTS,{"gregg049": "sips phrase daze", "gregg050": "saves seeds sashes", "gregg051": "sell spell salary sale spread self piece spare trace pass space dress base less class", "gregg058": "parts changes ships forms"});
LESSON[5]=[
 {img:'gregg047',title:'Right s and left s',note:'Both are written downwards. Write each from memory.',items:rv('s5',['rs','ls']),quiz:['Which sign is used for the z sound?',['the s sign','the sh sign'],'the s sign']},
 pad('gregg048','The z tick','Add the short dash at a right angle.'),
 pad('gregg049','When to use left s','Copy the outlines.',['Next to p, b, r and l, use…',['left s','right s'],'left s']),
 chart('gregg049','New words: left s'),
 chart('gregg050','New words: right s'),
 chart('gregg051','Frequent words'),
 pad('gregg052','S between strokes','Copy each joining.',['s right after a circle vowel belongs to…',['the consonant before it','the consonant after it'],'the consonant before it']),
 {img:'gregg053',title:'New sign: ses',note:'Two s signs blended.',items:['sign:ss',...cp('gregg053')]},
 pad('gregg054','Plurals with ses','Compare the forms.'),
 {img:'gregg055',title:'Brief forms',note:'Copy the whole chart.',items:[...cp('gregg055'),...(GW.under?['gw:under']:[])]},
 pad('gregg056','The “thing” dot','Copy each word.'),
 pad('gregg057','Plurals of brief forms','Add another s of the same motion.'),
 chart('gregg058','New words: other plurals'),
 {img:'gregg059',dict:1,title:'Reading and dictation',note:'Write one sentence at a time. Tap a word for a clue.',items:cp('gregg059')}];
const PLATE=f=>PL[f]||'https://greggshorthand.github.io/images/'+f+(f.startsWith('sd')?'.gif':'.gif');
const need=u=>[...new Set((LESSON[u]||[]).flatMap((c,i)=>[...c.items,...(c.words?SIGNS.flatMap(x=>x.w.map(w=>'word:'+w)):[]),...(c.quiz?['quiz:'+u+':'+c.title]:[])]))];
const sg=id=>SIGNS.find(x=>x.id==id);
const btn=(key,ok,label,off,lock)=>`<button class="w ${ok?'ok':''}" ${off?'disabled':''} ${lock?`data-lock="${lock}"`:''} data-k="${key}">${ok?'✓':off?'🔒':'✎'} ${label}</button>`;
function comp(c,i){if(!c.items.length&&!c.quiz)return'';let h=`<div class="tip"><h3>${c.title}</h3><p>${c.note}</p>`;
 for(const key of c.items){const[kind,v]=key.split(':'),ok=P.mc[key];
  h+=c.words?`<div>${btn(key,ok,sg(v).l)}${sg(v).w.map(w=>btn('word:'+w,P.mc['word:'+w],w,!ok,key)).join('')}</div>`:btn(key,ok,kind=='fill'?'Fill in the chart':kind=='copy'?(KEYS[v]?'Write sentences':'Copy practice'):kind=='rev'?sg(v.split('@')[0]).l:tag(v)||v.split('@')[0])}
 if(c.quiz){const q=c.quiz;h+=`<p>${q[0]} ${P.mc['quiz:'+n+':'+c.title]?'✓':''}</p>${q[1].map(o=>`<button class="w ${P.mc['quiz:'+n+':'+c.title]&&o==q[2]?'right':''}" data-q="${i}">${o}</button>`).join('')}`}
 return h+'</div>'}
function overlay(title,body){const d=document.createElement('div');d.id='tr';d.style.overflow='auto';d.innerHTML=`<h2>${title}</h2>${body}<p class="msg" style="text-align:center"></p><div class="bt" style="text-align:center"></div>`;document.body.append(d);return d}
/* W = fixed drawing width (0 = screen pixels). The layer re-sizes itself whenever its box changes. */
function ink(c,strokes,locked,W=0){const x=c.getContext('2d'),hist=[];c.style.touchAction='none';let cur,down,k=1;
 const dot=p=>x.fillRect(p[0]-2/k,p[1]-2/k,4/k,4/k),line=(a,b)=>{x.beginPath();x.moveTo(...a);x.lineTo(...b);x.stroke()};
 const redraw=()=>{x.clearRect(0,0,c.width,c.height);for(const s of strokes){dot(s[0]);for(let i=1;i<s.length;i++)line(s[i-1],s[i])}};
 const pt=e=>{const b=c.getBoundingClientRect();return[(e.clientX-b.left)/k,(e.clientY-b.top)/k]};
 const rub=p=>{const near=s=>s.some((b,i)=>{const a=s[i-1]||b,dx=b[0]-a[0],dy=b[1]-a[1],t=Math.max(0,Math.min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/(dx*dx+dy*dy||1)));return Math.hypot(a[0]+t*dx-p[0],a[1]+t*dy-p[1])<10/k});
  if(strokes.some(near)){hist.push([...strokes]);strokes.splice(0,strokes.length,...strokes.filter(s=>!near(s)));redraw()}};
 const pad={erasing:false,redraw,undo(){if(locked())return;const h=hist.pop();if(h)strokes.splice(0,strokes.length,...h);else strokes.pop();redraw()},clear(){hist.push([...strokes]);strokes.length=0;redraw()}};
 c.onpointerdown=e=>{if(locked())return;c.setPointerCapture(e.pointerId);down=true;const p=pt(e);if(pad.erasing)return rub(p);hist.push([...strokes]);cur=[p];strokes.push(cur);dot(p)};
 c.onpointermove=e=>{if(!down)return;const p=pt(e);if(pad.erasing)return rub(p);if(cur){line(cur[cur.length-1],p);cur.push(p)}};
 c.onpointerup=c.onpointercancel=()=>{down=false;cur=null};
 function size(){const r=c.getBoundingClientRect(),z=devicePixelRatio||1;if(!r.width||!r.height)return;c.width=r.width*z;c.height=r.height*z;k=W?r.width/W:1;x.setTransform(z*k,0,0,z*k,0,0);x.lineWidth=3/k;x.lineCap=x.lineJoin='round';x.strokeStyle=x.fillStyle='#111';redraw()}
 size();if(window.ResizeObserver)new ResizeObserver(size).observe(c);return pad}
function tools(d,bt){if(!d.pad)return;const u=document.createElement('button'),e=document.createElement('button');u.textContent='↶ Undo';u.onclick=()=>d.pad.undo();
 const label=()=>e.textContent=d.pad.erasing?'✎ Draw':'⌫ Eraser';label();e.onclick=()=>{d.pad.erasing=!d.pad.erasing;label()};bt.prepend(u,e)}
function bar(d,list){const bt=d.querySelector('.bt');bt.innerHTML='';for(const[t,f]of list){const b=document.createElement('button');b.textContent=t;b.onclick=f;bt.append(b)}tools(d,bt)}
/* plates and sentences: controls stay at the top; keyed text goes one sentence at a time with word clues */
const mini=u=>`<figure style="display:inline-block;margin:0 4px;text-align:center"><svg viewBox="0 0 600 320" width="90" height="48"><g data-u="${u}"></g></svg><figcaption>${u=='h'?'h dot':u=='ing'?'-ing dot':u}</figcaption></figure>`;
function clue(box,w){const k=w.toLowerCase(),sign=SIGNS.find(x=>x.w.some(y=>y.toLowerCase()==k));
 if(GW[k]&&!sign){box.innerHTML=`<img src="data/mountain/img/${GW[k]}.png" alt="${k}" style="height:64px;background:#fff">`;return}
 const u=sign?[sign.id]:SP[k]||[];box.innerHTML=u.map(mini).join('')||'<small>No picture for this word. Check the plate.</small>';
 box.querySelectorAll('[data-u]').forEach(g=>{const it=I[g.dataset.u=='ing'?'h':g.dataset.u];if(it)drawGrad(g,D(it),{w:14,dots:DOTS(it)})})}
function copy(key,then,one,pl){const f=pl||key.split(':')[1],list=one?[one]:KEYS[f]?KEYS[f].match(/[^.?;!]+([.?;!]+|$)/g).map(x=>x.trim()):null,strokes=[];
 let i=0;while(list&&i<list.length-1&&P.mc[key+'#'+i])i++;
 const d=overlay(one?`Write “${one}”`:'Copy practice',(one&&!pl?'':`<img src="${PLATE(f)}" ${list&&!one?'hidden':''} style="max-width:100%;max-height:25vh;flex:none;object-fit:contain;margin:auto">`)+`<div class="sen"></div><div class="cl" style="height:80px;flex:none;overflow:auto;text-align:center"></div><div style="position:relative;flex:1;min-height:160px;border:1px dashed #999"><canvas style="position:absolute;inset:0;width:100%;height:100%;touch-action:none"></canvas></div>`);
 d.insertBefore(d.querySelector('.bt'),d.children[1]);
 const c=d.querySelector('canvas'),cl=d.querySelector('.cl'),sen=d.querySelector('.sen'),plate=d.querySelector('img');
 const clear=()=>d.pad?.clear();
 function show(){strokes.length=0;d.pad=ink(c,strokes,()=>false);tools2();cl.innerHTML='';if(!list)return;sen.innerHTML=(one?'':`<small>Sentence ${i+1} of ${list.length} ${P.mc[key+'#'+i]?'✓':''}</small><br>`)+list[i].split(' ').map(w=>`<button>${esc(w)}</button>`).join(' ');
  sen.querySelectorAll('button').forEach(b=>b.onclick=()=>clue(cl,b.textContent.replace(/\W/g,'')))}
 const close=()=>{d.remove();then()};const tools2=()=>{const e=[...d.querySelectorAll('.bt button')].find(b=>b.textContent=='✎ Draw');if(e)e.textContent='⌫ Eraser'};
 const mark=ok=>{if(ok&&!strokes.length)return;const k=list&&!one?key+'#'+i:key;if(ok&&pl)P.m[one]={word:one,sp:1,plate:pl,t:Date.now()};if(ok)P.mc[k]=Date.now();else delete P.mc[k];
  if(list&&!one){if(list.every((_,j)=>P.mc[key+'#'+j]))P.mc[key]=Date.now();save();if(i<list.length-1){i++;show();return}}save();d.remove();then(!!one)};
 d.pad={};bar(d,[['✕ Close',close],['Clear',clear],...(list&&!one?[['‹',()=>{if(i){i--;show()}}],['›',()=>{if(i<list.length-1){i++;show()}}],['Plate',()=>{plate.hidden=!plate.hidden}]]:[]),['Still learning',()=>mark(false)],['I got it right',()=>mark(true)]]);
 show();if(one)clue(cl,one)}
/* dataset words are pictures: rough score from how closely the ink and the picture cover each other, size ignored */
const norm=p=>{const X=p.map(q=>q[0]),Y=p.map(q=>q[1]),a=Math.min(...X),b=Math.max(...X),c=Math.min(...Y),e=Math.max(...Y),k=Math.max(b-a,e-c)||1;return p.map(q=>[(q[0]-(a+b)/2)/k,(q[1]-(c+e)/2)/k])};
const gap=(a,b)=>a.reduce((t,p)=>{let m=9;for(const q of b){const v=(p[0]-q[0])**2+(p[1]-q[1])**2;if(v<m)m=v}return t+Math.sqrt(m)},0)/a.length;
function pixels(im){const c=document.createElement('canvas');c.width=im.naturalWidth;c.height=im.naturalHeight;const x=c.getContext('2d');x.fillStyle='#fff';x.fillRect(0,0,c.width,c.height);x.drawImage(im,0,0);const a=x.getImageData(0,0,c.width,c.height).data,o=[];for(let i=0;i<a.length;i+=4)if(a[i]<170)o.push([i/4%c.width,i/4/c.width|0]);return o.filter((_,i)=>i%Math.ceil(o.length/500)==0)}
function gdrill(key,then){const w=key.split(':')[1],row=GW[w]??P.m[w]?.row;if(P.m[w]?.lb)LB[w]??=P.m[w].lb;const name=tag(w)||`“${w}”`,strokes=[];let trace=true,done=false,d;
 const end=ok=>{if(ok){P.mc[key]=Date.now();P.m[w]={word:w,row,gw:1,lb:LB[w],t:Date.now()};save()}d.remove();then(true)};
 function view(){d&&d.remove();strokes.length=0;done=false;d=overlay(`${trace?'Trace':'Write'} ${name}`,`<div class="bx"><img src="${src(row)}" alt="" ${trace?'':'hidden'}><canvas></canvas></div>`);
  const im=d.querySelector('img');d.pad=ink(d.querySelector('canvas'),strokes,()=>done);
  bar(d,[['Close',()=>{d.remove();then()}],['Clear',view],...(trace?[['Now freehand →',()=>{trace=false;view()}]]:[['Show shape',e=>{if(done)return;im.hidden=!im.hidden;e.target.textContent=im.hidden?'Show shape':'Hide shape'}],['Check',()=>{const p=[];for(const s of strokes)s.forEach((q,i)=>{const a=s[i-1]||q,m=Math.ceil(Math.hypot(q[0]-a[0],q[1]-a[1])/3)||1;for(let j=1;j<=m;j++)p.push([a[0]+(q[0]-a[0])*j/m,a[1]+(q[1]-a[1])*j/m])});
   const ref=pixels(im);if(p.length<5||!ref.length)return;const A1=norm(p),B=norm(ref),sc=Math.round(100*Math.max(0,1-(gap(A1,B)+gap(B,A1))/2/.12)),ok=sc>=60;done=true;im.hidden=false;
   d.querySelector('.msg').textContent=`${sc}% (rough score) · ${ok?'Looks right':'Not quite'}`;
   bar(d,[['Retry',view],[ok?'Still learning':'I got it right',()=>end(!ok)],[ok?'Next ✓':'Still learning →',()=>end(ok)]])}]])])}
 view()}
/* trace, then freehand, scored; the learner has the last word on the score */
function drill(key,then){if(key.startsWith('fill:'))return fill(key,()=>then());if(key.startsWith('copy:'))return copy(key,then);if(key.startsWith('sp:')){const[w,f]=key.slice(3).split('@');return copy(key,then,w,f)}if(key.startsWith('gw:'))return gdrill(key,then);
 const[kind,tag]=key.split(':'),v=tag.split('@')[0],s=kind=='word'?SIGNS.find(x=>x.w.includes(v)):sg(v),it=I[s.id];
 let trace=kind=='sign',strokes=[],cur,res,peek=false;
 const d=document.createElement('div');d.id='tr';document.body.append(d);
 function view(){d.innerHTML=`<h2>${kind=='word'?'Write “'+v+'”':(trace?'Trace ':'Write ')+s.l}</h2><div class="bx"><svg viewBox="0 0 600 320" style="position:absolute;inset:0;width:100%;height:100%"><line x1="30" x2="570" y1="190" y2="190" stroke="#bbb" stroke-dasharray="4 6"/><g></g></svg><canvas></canvas></div><p class="msg" style="text-align:center">${trace?'Trace from the green dot.':'Write it from memory.'}</p><div class="bt" style="text-align:center"></div>`;
  const bx=d.querySelector('.bx');bx.style.height='auto';bx.style.aspectRatio='600/320';
  const g=d.querySelector('g'),c=d.querySelector('canvas'),r=c.getBoundingClientRect(),k=r.width/600;d.pad=ink(c,strokes,()=>!!res,600);
  const model=()=>{drawGrad(g,D(it),{w:5,dots:DOTS(it)});const m=document.getElementById('meas');m.setAttribute('d',D(it));const a=m.getPointAtLength(0);g.insertAdjacentHTML('beforeend',`<circle cx="${a.x}" cy="${a.y}" r="8" fill="#2a8a4a"/>`)};
  if(trace||peek)model();
  const bar=list=>{const bt=d.querySelector('.bt');bt.innerHTML='';for(const[t,f]of list){const b=document.createElement('button');b.textContent=t;b.onclick=f;bt.append(b)}tools(d,bt)};
  const again=()=>{strokes=[];res=null;view()};
  const done=ok=>{upd(s.id,ok,peek?1:0);note(s.id,'w',{type:'recall',ok,q:ok?Math.max(.5,(res.sc-40)/50):0,hint:peek?1:0});
   if(ok){P.mc[key]=Date.now();if(kind=='word')P.m[v]={word:v,u:s.id,t:Date.now()};save()}d.remove();then(true)};
  bar([['Close',()=>{d.remove();then()}],['Clear',again],...(trace?[['Now freehand →',()=>{trace=false;again()}]]:[['Show shape',e=>{const on=g.childElementCount>0;if(on)g.innerHTML='';else{peek=true;model()}e.target.textContent=on?'Show shape':'Hide shape'}],['Check',()=>{
   const m=document.getElementById('meas');m.setAttribute('d',D(it));const tp=[];for(let l=0,L=m.getTotalLength();l<=L;l+=4){const q=m.getPointAtLength(l);tp.push([q.x,q.y])}
   res=Scorer.score(strokes,tp,DOTS(it));if(!res)return;model();g.setAttribute('transform',`translate(${res.dx} ${res.dy})`);const ok=res.sc>=60;
   d.querySelector('.msg').textContent=`${res.sc}% · ${ok?'Looks right':'Not quite'}`;
   bar([['Retry',again],[ok?'Still learning':'I got it right',()=>done(!ok)],[ok?'Next ✓':'Still learning →',()=>done(ok)]])}]])])}
 view()}
/* Units without hand-made cards: build them from the manual's own plates, image descriptions and keys. */
const PL={};
async function auto(u){const B=U.blocks,list=[],rows={};for(const x of Object.values(U.words)){rows[x.word.toLowerCase()]=x.row;GW[x.word.toLowerCase()]??=x.row}
 for(let i=0;i<B.length;i++){const b=B[i];if(!b.img)continue;
  const f=b.img.split('/').pop().replace(/\.\w+$/,''),alt=(b.alt||'').trim(),parts=alt.split(':').pop().split(',').map(w=>w.trim().toLowerCase()).filter(Boolean);PL[f]=b.img;
  const next=B[i+1]?.t,card={img:b.img,title:alt&&alt.length<40?alt:'Practice',note:'Copy the outlines.',items:cp(f)};
  const key=next&&next.match(/^\W*Key\W+(.*)/);
  if(key){KEYS[f]=key[1];Object.assign(card,{title:'Sentences',note:'Write one sentence at a time. Tap a word for a clue.'})}
  else if(/reading|dictation/i.test(alt)){const k=await dictation(u);if(k)KEYS[f]=k;Object.assign(card,{title:'Reading and dictation',note:k?'Write one sentence at a time. Tap a word for a clue.':'Read the plate, then write it out.'})}
  else if(!f.startsWith('sd')&&parts.length>2&&parts.every(w=>/^[a-z'-]+$/.test(w)))Object.assign(card,{title:'New words',note:'Learn each word.',items:[...new Set(parts)].map(w=>rows[w]!=null?'gw:'+w:'sp:'+w+'@'+f)});
  list.push(card)}
 return list}
async function dictation(u){try{const r=await fetch(`https://greggshorthand.github.io/trpanu${String(u).padStart(2,'0')}.html`);if(!r.ok)return;
 const td=[...new DOMParser().parseFromString(await r.text(),'text/html').querySelectorAll('td')].sort((a,b)=>b.textContent.length-a.textContent.length)[0];
 return td&&td.textContent.replace(/\s+/g,' ').replace(/^.*?Dictation Practice/i,'').replace(/\[\d+ words\]|\[?- Back -\]?/g,'').trim()}catch(e){}}
/* Charts with no word list: cut them into [label, outline] pairs in the browser. */
const LB={},SPLIT='gregg021 gregg024 gregg025 gregg029 gregg030 gregg031 gregg039 gregg040 gregg041 gregg042 gregg055 gregg056'.split(' ');
const runs=(n,ink,join)=>{const o=[];for(let i=0;i<n;i++)if(ink(i)){const l=o[o.length-1];if(l&&i-l[1]<=join+1)l[1]=i;else o.push([i,i])}return o};
function cut(a,W,H){const rows=runs(H,y=>{for(let x=0;x<W;x++)if(a(x,y))return 1},2).filter(r=>r[1]-r[0]>4),out=[];if(!rows.length)return out;
 const h=rows.map(r=>r[1]-r[0]+1).sort((p,q)=>p-q)[rows.length>>1];
 for(const[t,b]of rows){const c=runs(W,x=>{for(let y=t;y<=b;y++)if(a(x,y))return 1},Math.floor(h*.5));if(c.length%2)continue;
  for(let i=0;i<c.length;i+=2)out.push([[c[i][0],t,c[i][1],b],[c[i+1][0],t,c[i+1][1],b]])}
 return out}
async function split(f){const im=new Image();im.crossOrigin='anonymous';im.src=PLATE(f)+'?cut';await im.decode();
 const c=document.createElement('canvas'),W=c.width=im.naturalWidth,H=c.height=im.naturalHeight,x=c.getContext('2d');x.fillStyle='#fff';x.fillRect(0,0,W,H);x.drawImage(im,0,0);
 const d=x.getImageData(0,0,W,H).data;
 const crop=([l,t,r,b])=>{const o=document.createElement('canvas'),w=r-l+7,q=b-t+7;o.width=w*4;o.height=q*4;const g=o.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,o.width,o.height);g.drawImage(c,l,t,r-l+1,b-t+1,12,12,(r-l+1)*4,(b-t+1)*4);return o.toDataURL()};
 return cut((i,j)=>d[(j*W+i)*4]<170,W,H).map(([lab,sh],i)=>{const k=f+'-'+i;GW[k]=crop(sh);LB[k]=crop(lab);return'gw:'+k})}
const FILL='gregg011 gregg012 gregg015 gregg016 gregg017 gregg018 gregg019 gregg020 gregg049 gregg050 gregg051 gregg058'.split(' ').concat(SPLIT);
const CW={gregg011:'eke egg ache key gay ear ill air ail ray array airy alley hack hag',gregg012:'aim ate add eat hid tea day may me eddy ham heat head heed hate'},FW={};
const plate=c=>(c.items.find(k=>/^(copy|sp):/.test(k))||'').split(/[:@]/).pop()||c.img?.split('/').pop().replace(/\..*/,'');
async function splitAll(u){const done=new Set();for(const c of LESSON[u]){if(c.filled||!c.img)continue;const f=c.img.includes('/')?c.img.split('/').pop().replace(/\..*/,''):c.img;
 if(!FILL.includes(f)&&!/phrase|brief form|abbreviation|new words/i.test(c.title))continue;if(f.startsWith('sd'))continue;
 FW[f]=[...new Set([...(FW[f]||[]),...(CW[f]?.split(' ')||[]),...c.items.filter(k=>/^(gw|sp):/.test(k)).map(k=>k.split(/[:@]/)[1])])];
 c.items=done.has(f)?[]:['fill:'+f];done.add(f);c.note=c.items.length?'Write each outline in the space beside its word, then compare with the chart.':c.note;c.filled=1}}
/* the chart with only its text left: every second column (the outlines) is painted out */
async function mask(f){const im=new Image();im.crossOrigin='anonymous';im.src=PLATE(f)+'?cut';await im.decode();
 const c=document.createElement('canvas'),W=c.width=im.naturalWidth,H=c.height=im.naturalHeight,x=c.getContext('2d');x.fillStyle='#fff';x.fillRect(0,0,W,H);x.drawImage(im,0,0);
 const d=x.getImageData(0,0,W,H).data,cols=columns((i,j)=>d[(j*W+i)*4]<170,W,H);if(!cols)throw 0;
 const full=c.toDataURL();x.fillStyle='#fff';for(let i=1;i<cols.length;i+=2){const l=(cols[i-1][1]+cols[i][0])/2,r=i+1<cols.length?(cols[i][1]+cols[i+1][0])/2:W;x.fillRect(l,0,r-l,H)}
 return{full,blank:c.toDataURL(),W,H}}
function columns(a,W,H){const rows=runs(H,y=>{for(let x=0;x<W;x++)if(a(x,y))return 1},1).filter(r=>r[1]-r[0]>4);if(!rows.length)return;
 const h=Math.min(rows.map(r=>r[1]-r[0]+1).sort((p,q)=>p-q)[rows.length>>1],W*.035),c=runs(W,x=>{for(let y=0;y<H;y++)if(a(x,y))return 1},Math.floor(h*.5));
 return c.length%2?null:c}
async function fill(key,then){const f=key.slice(5);let m;try{m=await mask(f)}catch(e){return copy('copy:'+f,()=>{then()})}
 P.fill=P.fill||{};const d=overlay('Fill in the chart',`<div class="pair" style="display:flex;flex-wrap:wrap;gap:8px;justify-content:center"><div class="me" style="position:relative;flex:1 1 320px;max-width:760px;align-self:flex-start;border:1px dashed #999"><img src="${m.blank}" alt="chart words" style="width:100%;display:block"><canvas style="position:absolute;inset:0;width:100%;height:100%"></canvas></div><img class="key" hidden src="${m.full}" alt="manual chart" style="flex:1 1 320px;max-width:760px;width:100%;align-self:flex-start"></div>`);
 d.insertBefore(d.querySelector('.bt'),d.children[1]);
 const c=d.querySelector('canvas'),w=1000,strokes=(P.fill[f]||[]).map(s=>s.map(p=>[p[0]*w,p[1]*w])),key2=d.querySelector('.key');
 const keep=()=>{P.fill[f]=strokes.map(s=>s.map(p=>[+(p[0]/w).toFixed(4),+(p[1]/w).toFixed(4)]));save()};
 d.pad=ink(c,strokes,()=>false,w);c.addEventListener('pointerup',keep);
 const end=(ok)=>{keep();if(ok){P.mc[key]=Date.now();for(const x of FW[f]||[])P.m[x]??={word:x,sp:1,plate:f,t:Date.now()};save()}d.remove();then(ok)};
 const buttons=()=>bar(d,[['✕ Close',()=>end()],['Reset',()=>{d.pad.clear();key2.hidden=true;keep();buttons()}],key2.hidden?['Done: show chart',()=>{if(!strokes.length)return;keep();key2.hidden=false;buttons()}]:['Hide chart',()=>{key2.hidden=true;buttons()}],...(key2.hidden?[]:[['Retry',()=>{d.pad.clear();key2.hidden=true;keep();buttons()}],['I got it ✓',()=>end(true)]])]);
 buttons()}
const tag=k=>LB[k]?`<img src="${LB[k]}" alt="chart item" style="height:22px;vertical-align:middle">`:null;
const src=row=>String(row).startsWith('data:')?row:`data/mountain/img/${row}.png`;
async function peaks(){const ix=await get('index.json').catch(()=>null);
 if(!ix){A.innerHTML='<h1>The Mountain</h1><p>Lessons are not built yet. Run the “Build dictionary” action, then reload.</p><button onclick="map()">Back</button>';return}
 const done=Object.keys(P.mc).filter(k=>+k).length;let h=`<div class="mt"><button onclick="map()">Back</button><h1>${done==36?'Summit reached':'The Mountain'}</h1><p>${done} of 36 camps</p>`;
 for(let p=12;p>0;p--){h+=`<h3>${p==12?'▲ Summit · ':''}Peak ${p}</h3>`;for(let c=1;c<4;c++){const u=(p-1)*3+c;h+=`<button class="w ${P.mc[u]?'ok':''}" ${P.ua||u==1||P.mc[u-1]?'':'disabled'} onclick="Mountain.camp(${u})">${P.mc[u]?'✓ ':''}Camp ${c} · Unit ${u}</button>`}}
 A.innerHTML=h+`<p><button onclick="Mountain.unlock()">${P.ua?'Lock camps again':'Unlock all camps (testing)'}</button></p></div>`}
async function camp(u){n=u;U=await get(`u${u}.json`);LESSON[u]??=await auto(u);for(const c of LESSON[u])if(c.dict){const k=await dictation(u);if(k)KEYS[c.img]=k}await splitAll(u);draw();scrollTo(0,0)}
function draw(){const L=LESSON[n],y=scrollY,all=L?need(n):Object.keys(U.words),got=all.filter(w=>L?P.mc[w]:P.m[w]).length,used=new Set();
 const card=i=>{used.add(i);return comp(L[i],i)},para=t=>`<p>${md(t)}</p>`;
 const text=t=>{let h='',p=0;(L||[]).map((c,i)=>[c.at?t.indexOf(c.at):-1,c,i]).filter(x=>x[0]>=0).sort((a,b)=>a[0]-b[0]).forEach(([at,c,i])=>{const e=at+c.at.length;if(e>p)h+=para(t.slice(p,e));p=e;h+=card(i)});return h+(t.slice(p).trim()?para(t.slice(p)):'')};
 const after=b=>(L||[]).map((c,i)=>c.img&&b.img.includes(c.img)?card(i):'').join('');
 A.innerHTML=`<div class="mt"><button onclick="Mountain.peaks()">Peaks</button><h1>Unit ${n}</h1><p id="ct">${got} of ${all.length} done</p>`+U.blocks.map(b=>b.t?text(b.t):`<p><img loading="lazy" src="${b.img}" alt="${esc(b.alt)}"><br>${(L?[]:b.w||[]).map(w=>`<button class="w ${P.m[w]?'ok':''}" data-w="${esc(w)}">✎ ${esc(U.words[w].word)}</button>`).join('')}</p>`+after(b)).join('')+(L||[]).map((c,i)=>used.has(i)?'':comp(c,i)).join('')+`<button id="fin" class="p" ${got<all.length?'disabled':''} onclick="Mountain.finish()">Complete camp</button></div>`;
 A.querySelectorAll('[data-w]').forEach(e=>e.onclick=()=>trace(e.dataset.w,U.words[e.dataset.w],draw));
 A.querySelectorAll('[data-k]').forEach(e=>e.onclick=()=>open(e));
 A.querySelectorAll('[data-q]').forEach(e=>e.onclick=()=>{const c=L[e.dataset.q];e.parentNode.querySelectorAll('[data-q="'+e.dataset.q+'"]').forEach(o=>{o.classList.remove('right','wrong');if(o.textContent==c.quiz[2])o.classList.add('right')});if(e.textContent!=c.quiz[2])e.classList.add('wrong');P.mc['quiz:'+n+':'+c.title]=Date.now();save();refresh()})}
/* Next carries on through this card's exercises and stops at its end */
function open(b){drill(b.dataset.k,next=>{refresh();if(!next||b.dataset.k.startsWith('copy:'))return;const l=[...b.closest('.tip').querySelectorAll('[data-k]')],e=l.slice(l.indexOf(b)+1).find(x=>!x.disabled&&!x.dataset.k.startsWith('copy:'));if(e)open(e)})}
/* update marks without rebuilding the lesson, so the page never moves */
function refresh(){const all=LESSON[n]?need(n):Object.keys(U.words),got=all.filter(w=>LESSON[n]?P.mc[w]:P.m[w]).length;
 A.querySelectorAll('[data-k]').forEach(e=>{const ok=P.mc[e.dataset.k],off=e.dataset.lock&&!P.mc[e.dataset.lock];e.disabled=!!off;e.classList.toggle('ok',!!ok);const t=e.firstChild;if(t&&t.nodeType==3)t.nodeValue=t.nodeValue.replace(/^(✓|✎|🔒)/,ok?'✓':off?'🔒':'✎')});
 const ct=A.querySelector('#ct'),fin=A.querySelector('#fin');if(ct)ct.textContent=`${got} of ${all.length} done`;if(fin)fin.disabled=got<all.length}
window.Mountain={unlock(){P.ua=!P.ua;save();peaks()},peaks,camp,finish(){P.mc[n]=Date.now();save();peaks()}};
const om=window.map;window.map=function(){om.apply(this,arguments);A.insertAdjacentHTML('afterbegin','<button class="les" onclick="Mountain.peaks()"><span class="sp">⛰ The Mountain<br><span class="mut sm">12 peaks, 36 camps: the Anniversary manual</span></span></button>')};
const oa=window.almanac;window.almanac=function(){oa.apply(this,arguments);const ids=Object.keys(P.m);if(!ids.length)return;
 A.insertAdjacentHTML('beforeend',`<div class="mt" id="mw"><h3>Words from the Mountain (${ids.length})</h3>${ids.map(w=>`<button class="w" data-a="${esc(w)}">${P.m[w].lb?`<img src="${P.m[w].lb}" alt="chart item" style="height:22px">`:esc(P.m[w].word)}</button>`).join('')}</div>`);
 A.querySelectorAll('[data-a]').forEach(e=>e.onclick=()=>P.m[e.dataset.a].u||P.m[e.dataset.a].gw?drill((P.m[e.dataset.a].u?'word:':'gw:')+e.dataset.a,window.almanac):P.m[e.dataset.a].sp?drill('sp:'+e.dataset.a+'@'+P.m[e.dataset.a].plate,window.almanac):trace(e.dataset.a,P.m[e.dataset.a],window.almanac))};
map();})();
