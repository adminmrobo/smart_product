# 9주차 이후 챕터가 함께 쓰는 작은 도구 (그래프·표·버튼). 페이지마다 CH['js'] 앞에 붙인다.
import os, json
_H = os.path.dirname(__file__)


def data(name):
    return open(os.path.join(_H, '..', name), encoding='utf-8').read()


def J(o):
    return json.dumps(o, ensure_ascii=False).replace('</', '<\\/')


KIT = r'''
var K=window.K=window.K||{};
K.NS='http://www.w3.org/2000/svg';
K.el=function(t,a,p){var e=document.createElementNS(K.NS,t);for(var k in a)e.setAttribute(k,a[k]);if(p)p.appendChild(e);return e;};
K.f=function(v,d){return (+v).toFixed(d==null?1:d);};
K.w=function(v){return Math.round(v).toLocaleString('ko-KR');};
K.btns=function(box,labels,on,start){box.innerHTML='';labels.forEach(function(t,i){var b=document.createElement('button');b.className='bt';b.type='button';b.innerHTML=t;b.onclick=function(){K.pick(box,i);on(i);};box.appendChild(b);});K.pick(box,start||0);on(start||0);};
K.pick=function(box,i){Array.prototype.forEach.call(box.querySelectorAll('.bt'),function(x,j){x.classList.toggle('on',j==i);});};
K.say=function(who,mood,html){var n={doc:'박사',asst:'조수(하루)',fly:'초파리 연구원',robo:'주판봇',sia:'인턴 시아',moa:'인턴 모아'}[who];return '<div class="say" data-who="'+who+'"><img class="who" alt="" aria-hidden="true" src="'+Cast.src(who,mood)+'"><div class="bub"><b class="name">'+n+'</b><p>'+html+'</p></div></div>';};
/* 산점도: o={pts:[[x,y,색,제목]], xr:[lo,hi], yr:[lo,hi], xl, yl, lines:[{p:[[x,y],...],c,dash}], hl:[y], vl:[x], w,h} */
K.scatter=function(svg,o){svg.innerHTML='';var W=o.w||640,H=o.h||280,L=52,R=12,T=14,B=38;svg.setAttribute('viewBox','0 0 '+W+' '+H);svg.setAttribute('class','chart');
 var X=function(v){return L+(W-L-R)*(v-o.xr[0])/(o.xr[1]-o.xr[0]);},Y=function(v){return T+(H-T-B)*(1-(v-o.yr[0])/(o.yr[1]-o.yr[0]));};
 for(var g=0;g<=4;g++){var v=o.yr[0]+(o.yr[1]-o.yr[0])*g/4,y=Y(v);K.el('line',{x1:L,x2:W-R,y1:y,y2:y,stroke:'#363a52'},svg);K.el('text',{x:L-6,y:y+4,'text-anchor':'end'},svg).textContent=o.fy?o.fy(v):Chart.nice(v);
  var u=o.xr[0]+(o.xr[1]-o.xr[0])*g/4;K.el('text',{x:X(u),y:H-20,'text-anchor':'middle'},svg).textContent=o.fx?o.fx(u):Chart.nice(u);}
 if(o.xl)K.el('text',{x:(L+W-R)/2,y:H-4,'text-anchor':'middle',style:'fill:#a9a6bd'},svg).textContent=o.xl;
 if(o.yl){var t=K.el('text',{x:12,y:(T+H-B)/2,'text-anchor':'middle',transform:'rotate(-90 12 '+((T+H-B)/2)+')',style:'fill:#a9a6bd'},svg);t.textContent=o.yl;}
 (o.hl||[]).forEach(function(v){K.el('line',{x1:L,x2:W-R,y1:Y(v),y2:Y(v),stroke:'#f1b646','stroke-dasharray':'4 4'},svg);});
 (o.vl||[]).forEach(function(v){K.el('line',{x1:X(v),x2:X(v),y1:T,y2:H-B,stroke:'#f0604d','stroke-dasharray':'3 3'},svg);});
 (o.pts||[]).forEach(function(p){var c=K.el('circle',{cx:X(p[0]),cy:Y(p[1]),r:o.r||3,fill:p[2]||'#82b8ff','fill-opacity':o.op||.7},svg);if(p[3]){K.el('title',{},c).textContent=p[3];}});
 (o.lines||[]).forEach(function(l){var d='';l.p.forEach(function(q,i){d+=(i?'L':'M')+X(q[0]).toFixed(1)+' '+Y(q[1]).toFixed(1);});K.el('path',{d:d,fill:'none',stroke:l.c||'#f1b646','stroke-width':l.w||2.5,'stroke-dasharray':l.dash||''},svg);if(l.dots)l.p.forEach(function(q){K.el('circle',{cx:X(q[0]),cy:Y(q[1]),r:4,fill:l.c||'#f1b646'},svg);});});
 return {X:X,Y:Y};};
/* 가로 막대: items=[[이름,값,색]] · o.fmt · o.max · o.zero(가운데 0) */
K.hbars=function(svg,items,o){o=o||{};svg.innerHTML='';var W=o.w||640,rh=o.rh||26,L=o.L||130,R=60,H=items.length*rh+12;svg.setAttribute('viewBox','0 0 '+W+' '+H);svg.setAttribute('class','chart');
 var mx=o.max||Math.max.apply(null,items.map(function(i){return Math.abs(i[1])}))||1,mid=o.zero?L+(W-L-R)/2:L,sc=o.zero?(W-L-R)/2/mx:(W-L-R)/mx;
 if(o.zero)K.el('line',{x1:mid,x2:mid,y1:2,y2:H-6,stroke:'#6b6f86'},svg);
 items.forEach(function(it,i){var y=6+i*rh,v=it[1],x0=v<0?mid+v*sc:mid;K.el('text',{x:L-8,y:y+rh*.62,'text-anchor':'end'},svg).textContent=it[0];
  var r=K.el('rect',{x:x0,y:y+3,width:Math.max(1,Math.abs(v)*sc),height:rh-8,rx:3,fill:it[2]||'#2bb3a8'},svg);K.el('title',{},r).textContent=it[0]+' '+(o.fmt?o.fmt(v):v);
  K.el('text',{x:v<0?x0-4:x0+Math.abs(v)*sc+4,y:y+rh*.62,'text-anchor':v<0?'end':'start',style:'fill:#eceaf3'},svg).textContent=o.fmt?o.fmt(v):v;});};
K.table=function(head,rows,o){o=o||{};return '<table class="tb"><tr>'+head.map(function(h){return '<th>'+h+'</th>'}).join('')+'</tr>'+rows.map(function(r,i){return '<tr'+(o.hl&&o.hl(r,i)?' style="background:rgba(43,179,168,.16)"':'')+'>'+r.map(function(c){return '<td'+(typeof c=='number'?' class="n"':'')+'>'+(typeof c=='number'?c.toLocaleString('ko-KR'):c)+'</td>'}).join('')+'</tr>'}).join('')+'</table>';};
/* 고르기 퀴즈 묶음: items=[[질문,[보기],정답,풀이]] */
K.picks=function(box,items){box.innerHTML=items.map(function(q,i){return '<div class="q" style="margin:10px 0"><p style="margin:0 0 6px">'+(i+1)+'. '+q[0]+'</p><div class="ctrl" data-i="'+i+'">'+q[1].map(function(o,j){return '<button class="bt" type="button" data-j="'+j+'">'+o+'</button>'}).join('')+'</div><div class="eq" style="min-height:0"></div></div>'}).join('');
 Array.prototype.forEach.call(box.querySelectorAll('.ctrl'),function(c){var q=items[+c.dataset.i];Array.prototype.forEach.call(c.querySelectorAll('.bt'),function(b){b.onclick=function(){var ok=+b.dataset.j===q[2];Array.prototype.forEach.call(c.querySelectorAll('.bt'),function(x){x.classList.remove('ok','no')});b.classList.add(ok?'ok':'no');c.nextElementSibling.innerHTML=(ok?'✔ ':'✘ ')+q[3];};});});};
'''
