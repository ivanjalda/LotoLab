/* Comprobador de La Primitiva, Bonoloto, Euromillones, El Gordo, EuroDreams y Lototurf (LotoPulse).
   Lee los últimos sorteos de /data/es_*.json y compara en el navegador: no se envía ni se guarda nada.
   Categorías según las reglas oficiales de cada juego; el importe de cada categoría cambia en cada sorteo
   (escrutinio oficial), por eso no se inventa ninguna cantidad. */
(function(){
var LOTS=[
 {id:"es_primitiva",name:"La Primitiva",slug:"primitiva",k:6,max:49,kind:"pb",esp:true,es:"/estadisticas-primitiva.html",en:"/la-primitiva-statistics.html"},
 {id:"es_bonoloto",name:"Bonoloto",slug:"bonoloto",k:6,max:49,kind:"pb",esp:false,es:"/estadisticas-bonoloto.html",en:"/bonoloto-statistics.html"},
 {id:"es_euromillones",name:"Euromillones",enName:"EuroMillions",slug:"euromillones",k:5,max:50,kind:"em",es:"/estadisticas-euromillones.html",en:"/euromillions-statistics.html"},
 {id:"es_elgordo",name:"El Gordo",slug:"elgordo",k:5,max:54,kind:"gordo",es:"/estadisticas-el-gordo.html",en:"/el-gordo-statistics.html"},
 {id:"es_eurodreams",name:"EuroDreams",slug:"eurodreams",k:6,max:40,kind:"dreams",es:"/estadisticas-eurodreams.html",en:"/eurodreams-statistics.html"},
 {id:"es_lototurf",name:"Lototurf",slug:"lototurf",k:6,max:31,kind:"turf",es:"/estadisticas-lototurf.html",en:"/lototurf-statistics.html"}];
/* Euromillones: [números, estrellas] de la 1.ª a la 13.ª categoría */
var EM=[[5,2],[5,1],[5,0],[4,2],[4,1],[3,2],[4,0],[2,2],[3,1],[3,0],[1,2],[2,1],[2,0]];
/* Categorías oficiales (loteriasyapuestas.es, «Cómo jugar», comprobado el 17/12/2026): [números, extra acertado 1/0].
   El Gordo: 8 categorías + reintegro (solo el número clave). Lototurf: 7 + reintegro. EuroDreams: 6 (el Sueño solo cuenta con 6). */
var GD=[[5,1],[5,0],[4,1],[4,0],[3,1],[3,0],[2,1],[2,0]],TF=[[6,1],[6,0],[5,1],[5,0],[4,1],[4,0],[3,1]];
var T={es:{
 title:"Comprobar Primitiva, Euromillones, El Gordo y más | LotoPulse",
 t1:"¿He ganado? Comprueba tu Primitiva, Bonoloto, Euromillones, El Gordo, EuroDreams o Lototurf",
 t2:"Elige el juego y el sorteo, escribe tus números y mira en segundos tus aciertos y tu categoría de premio. Gratis y sin guardar nada.",
 lDraw:"Sorteo",lNums:"Tus números",lR:"Reintegro (opcional, 0-9)",lS:"Tus 2 estrellas (1-12)",lK:"Tu número clave (0-9)",lD:"Tu número Sueño (1-5)",lH:"Tu caballo (1-12) y reintegro (opcional, 0-9)",go:"Comprobar",
 loading:"Cargando los últimos sorteos…",fail:"Ahora mismo no podemos cargar los sorteos. Prueba de nuevo en un minuto.",
 eEmpty:"Rellena todos los números.",eRange:"Cada número debe estar entre 1 y {max}.",eDup:"No repitas números.",eR:"El reintegro debe ser un número del 0 al 9.",eS:"Cada estrella debe estar entre 1 y 12, sin repetir.",eK:"El número clave debe ser del 0 al 9.",eD:"El número Sueño debe ser del 1 al 5.",eH:"El caballo debe ser un número del 1 al 12.",
 win:"¡Hay premio!",lose:"Esta vez no hay premio",
 cat:"Categoría: {c}",esp:"Categoría especial (6 aciertos + reintegro)",reint:"Has acertado el reintegro: premio de reintegro (devuelve el importe jugado).",reintK:"Has acertado el número clave: premio de reintegro (devuelve el importe jugado).",
 match:"Has acertado {m} de {k} números",matchC:" + el complementario",matchS:" y {s} de 2 estrellas",matchK:" + el número clave",matchD:" + el número Sueño",matchH:" + el caballo ganador",
 amount:"El importe de cada categoría cambia en cada sorteo según el escrutinio oficial.",
 claim:"Confirma siempre tu boleto en loteriasyapuestas.es o en un punto de venta oficial antes de cobrar.",
 drawn:"Combinación ganadora del {d}",hist:"Con estos números habrías tenido premio en {p} de los últimos {n} sorteos.",
 b1:"No te pierdas ningún sorteo",b2:"Crea tu cuenta gratis, sin tarjeta: estadísticas de España y EE. UU., números del día, botes y correo diario.",b3:"Crear cuenta gratis",b4:"Ver Premium",
 tLast:"Últimos {n} resultados de {g}",lh:["Fecha","Combinación ganadora"],
 tPrize:"Categorías de premio de {g}",ph:["Categoría","Aciertos"],
 comp:"C",reL:"R",star:"★",kL:"Clave",dL:"Sueño",hL:"Caballo",xK:"número clave",xD:"Sueño",xH:"caballo ganador",
 pnote:"Categorías según las reglas oficiales de Loterías y Apuestas del Estado. El importe de cada una se reparte en cada sorteo entre los acertantes.",
 note:"Información, no predicción: ninguna combinación aumenta la probabilidad de ganar. La comprobación se hace en tu navegador y el sorteo más reciente puede tardar unas horas en aparecer. Resultados: copia diaria de los resultados oficiales; el resultado que vale es el de loteriasyapuestas.es. Solo mayores de 18 años. Juega con responsabilidad.",
 tFaq:"Preguntas frecuentes",
 faq:[["¿Cómo sé si mi boleto de la Primitiva tiene premio?","Elige La Primitiva, el sorteo, escribe tus 6 números y, si quieres, tu reintegro. Verás cuántos aciertos tienes y la categoría. El importe de cada categoría cambia en cada sorteo: confírmalo siempre en loteriasyapuestas.es o en un punto de venta."],
  ["¿Cuándo cuenta el complementario?","En La Primitiva y en Bonoloto el complementario solo cambia la categoría cuando aciertas 5 números: 5 + complementario es la 2.ª categoría."],
  ["¿Qué categorías de premio tiene Euromillones?","Trece: desde 5 números + 2 estrellas (1.ª) hasta 2 números + 0 estrellas (13.ª). El comprobador te dice en cuál estás."],
  ["¿Qué premios tiene El Gordo de la Primitiva?","Ocho categorías y el reintegro: desde 5 números + número clave (1.ª) hasta 2 números (8.ª). Si solo aciertas el número clave, tienes el reintegro."],
  ["¿Cuándo cuenta el número Sueño de EuroDreams?","Solo con 6 aciertos: 6 + Sueño es la 1.ª categoría y 6 sin Sueño la 2.ª. Con 5, 4, 3 o 2 números tienes la 3.ª, 4.ª, 5.ª o 6.ª, aciertes o no el Sueño."],
  ["¿Qué categorías tiene Lototurf?","Siete y el reintegro: desde 6 números + caballo ganador (1.ª) hasta 3 números + caballo ganador (7.ª). El caballo es el ganador de la 4.ª carrera de la jornada."],
  ["¿Guardáis mis números?","No. La comprobación se hace en tu navegador y no se envía ni se guarda nada."]],
 l1:"Estadísticas La Primitiva",l2:"Estadísticas Bonoloto",l3:"Estadísticas Euromillones",l6:"Estadísticas El Gordo",l7:"Estadísticas EuroDreams",l8:"Estadísticas Lototurf",l4:"Comprobar Powerball y Mega Millions",l5:"Números de hoy",
 foot:"© Community16 LLC · LotoPulse · Información estadística, no predicción. +18. Juega con responsabilidad. Si el juego es un problema: 900 200 225 (España)."},
en:{
 title:"Spain lottery checker: Primitiva, EuroMillions & more | LotoPulse",
 t1:"Did I win? Check your La Primitiva, Bonoloto, EuroMillions, El Gordo, EuroDreams or Lototurf ticket",
 t2:"Pick the game and the draw, type your numbers and see your matches and prize tier in seconds. Free, and nothing is stored.",
 lDraw:"Draw",lNums:"Your numbers",lR:"Refund number (optional, 0-9)",lS:"Your 2 Lucky Stars (1-12)",lK:"Your key number (0-9)",lD:"Your Dream number (1-5)",lH:"Your horse (1-12) and refund number (optional, 0-9)",go:"Check",
 loading:"Loading the latest draws…",fail:"We could not load the draws right now. Please try again in a minute.",
 eEmpty:"Fill in all the numbers.",eRange:"Each number must be between 1 and {max}.",eDup:"Do not repeat numbers.",eR:"The refund number must be from 0 to 9.",eS:"Each star must be between 1 and 12, without repeating.",eK:"The key number must be from 0 to 9.",eD:"The Dream number must be from 1 to 5.",eH:"The horse must be a number from 1 to 12.",
 win:"You have a prize!",lose:"No prize this time",
 cat:"Prize tier: {c}",esp:"Special tier (6 matches + refund number)",reint:"You matched the refund number (reintegro): you get the amount played back.",reintK:"You matched the key number: refund prize (reintegro), you get the amount played back.",
 match:"You matched {m} of {k} numbers",matchC:" + the bonus ball",matchS:" and {s} of 2 stars",matchK:" + the key number",matchD:" + the Dream number",matchH:" + the winning horse",
 amount:"The amount of each tier changes every draw, according to the official results.",
 claim:"Always confirm your ticket at loteriasyapuestas.es or at an official retailer before claiming.",
 drawn:"Winning numbers of {d}",hist:"With these numbers you would have won a prize in {p} of the last {n} draws.",
 b1:"Never miss a draw",b2:"Create your free account, no card needed: Spain and US statistics, numbers of the day, jackpots and a daily email.",b3:"Create a free account",b4:"See Premium",
 tLast:"Latest {n} {g} results",lh:["Date","Winning numbers"],
 tPrize:"{g} prize tiers",ph:["Tier","Matches"],
 comp:"B",reL:"R",star:"★",kL:"Key",dL:"Dream",hL:"Horse",xK:"key number",xD:"Dream",xH:"winning horse",
 pnote:"Tiers per the official rules of Loterías y Apuestas del Estado. The amount of each tier is shared among the winners of every draw.",
 note:"Information, not a prediction: no combination increases the probability of winning. The check runs in your browser and the newest draw may take a few hours to appear. Results: daily copy of the official results; the official result is the one at loteriasyapuestas.es. 18+ only. Play responsibly.",
 tFaq:"Frequently asked questions",
 faq:[["How do I check my La Primitiva ticket?","Choose La Primitiva, pick the draw, type your 6 numbers and, if you want, your refund number. You will see your matches and prize tier. Amounts change every draw: always confirm at loteriasyapuestas.es or at a retailer."],
  ["When does the bonus ball count?","In La Primitiva and Bonoloto the bonus ball (complementario) only changes the tier when you match 5 numbers: 5 + bonus is the 2nd tier."],
  ["How many prize tiers does EuroMillions have?","Thirteen: from 5 numbers + 2 stars (1st) to 2 numbers + 0 stars (13th). The checker tells you which one you are in."],
  ["What prizes does El Gordo de la Primitiva have?","Eight tiers plus the refund: from 5 numbers + key number (1st) to 2 numbers (8th). If you only match the key number, you get the refund."],
  ["When does the EuroDreams Dream number count?","Only with 6 matches: 6 + Dream is the 1st tier and 6 without the Dream is the 2nd. With 5, 4, 3 or 2 numbers you get the 3rd, 4th, 5th or 6th tier, Dream or not."],
  ["What prize tiers does Lototurf have?","Seven plus the refund: from 6 numbers + winning horse (1st) to 3 numbers + winning horse (7th). The horse is the winner of the 4th race of the race day."],
  ["Do you store my numbers?","No. The check runs in your browser and nothing is sent or stored."]],
 l1:"La Primitiva statistics",l2:"Bonoloto statistics",l3:"EuroMillions statistics",l6:"El Gordo statistics",l7:"EuroDreams statistics",l8:"Lototurf statistics",l4:"Powerball & Mega Millions checker",l5:"Today's numbers",
 foot:"© Community16 LLC · LotoPulse · Statistical information, not a prediction. 18+. Play responsibly. If gambling is a problem, call 1-800-GAMBLER (US) or 900 200 225 (Spain)."}};
var L=(function(){var m=location.search.match(/[?&]lang=(en|es)/);if(m)return m[1];try{var s=localStorage.getItem("lp_lang");if(s==="en"||s==="es")return s}catch(e){}return "es"})();
var CUR="es_primitiva",DATA={},LAST=null;
(function(){var g=(location.search.match(/[?&]g=([a-z]+)/)||[])[1];LOTS.forEach(function(l){if(l.slug===g)CUR=l.id})})();
function $(i){return document.getElementById(i)}
function f(s,o){return s.replace(/\{(\w+)\}/g,function(_,k){return o[k]})}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
function lot(id){for(var i=0;i<LOTS.length;i++)if(LOTS[i].id===id)return LOTS[i]}
function gname(l){return L==="en"&&l.enName?l.enName:l.name}
function ord(n){if(L==="es")return n+".ª";var s=["th","st","nd","rd"],v=n%100;return n+(s[(v-20)%10]||s[v]||s[0])}
function fdate(d){var p=d.split("-");try{return new Date(Date.UTC(+p[0],p[1]-1,+p[2])).toLocaleDateString(L==="en"?"en-US":"es-ES",{weekday:"short",day:"numeric",month:"short",year:"numeric",timeZone:"UTC"})}catch(e){return d}}
function draws(j){return (j&&j.last_draws)||[]}
/* devuelve {cat:número o 0, esp:bool, re:bool} */
function tier(l,d,v,x){var m=d.main.filter(function(n){return v.indexOf(n)>=0}).length,r={m:m,cat:0,esp:false,re:false,c:false,s:0};
 if(l.kind==="pb"){r.c=v.indexOf(d.extras[0])>=0;r.re=(x!==null&&x===d.extras[1]);
  if(m===6){r.cat=1;if(l.esp&&r.re)r.esp=true}else if(m===5&&r.c)r.cat=2;else if(m===5)r.cat=3;else if(m===4)r.cat=4;else if(m===3)r.cat=5}
 else if(l.kind==="em"){r.s=d.extras.filter(function(n){return x.indexOf(n)>=0}).length;for(var i=0;i<EM.length;i++)if(EM[i][0]===m&&EM[i][1]===r.s){r.cat=i+1;break}}
 else if(l.kind==="gordo"){r.c=(x===d.extras[0]);r.cat=idx(GD,m,r.c);if(!r.cat&&r.c)r.re=true}
 else if(l.kind==="dreams"){r.c=(x===d.extras[0]);if(m===6)r.cat=r.c?1:2;else if(m>=2)r.cat=8-m}
 else if(l.kind==="turf"){r.c=(x[0]===d.extras[0]);r.re=(x[1]!==null&&x[1]===d.extras[1]);r.cat=idx(TF,m,r.c)}
 return r}
function idx(t,m,c){for(var i=0;i<t.length;i++)if(t[i][0]===m&&t[i][1]===(c?1:0))return i+1;return 0}
function balls(d,v,x,l){var h="";d.main.forEach(function(n){h+='<span class="ball'+(v&&v.indexOf(n)>=0?" hit":"")+'">'+n+"</span>"});
 if(l.kind==="pb"){h+='<span class="ball b'+(v&&v.indexOf(d.extras[0])>=0?" hit":"")+'" title="'+(L==="en"?"Bonus":"Complementario")+'">'+T[L].comp+" "+d.extras[0]+"</span>";
  h+='<span class="ball b'+(x!==null&&x!==undefined&&x===d.extras[1]?" hit":"")+'" title="'+(L==="en"?"Refund":"Reintegro")+'">'+T[L].reL+" "+d.extras[1]+"</span>"}
 else if(l.kind==="em")d.extras.forEach(function(n){h+='<span class="ball b'+(x&&x.indexOf(n)>=0?" hit":"")+'">★'+n+"</span>"});
 else{var t=T[L],lb=l.kind==="gordo"?t.kL:l.kind==="dreams"?t.dL:t.hL,y=l.kind==="turf"?(x?x[0]:null):x;
  h+='<span class="ball b'+(y!==null&&y!==undefined&&y===d.extras[0]?" hit":"")+'">'+lb+" "+d.extras[0]+"</span>";
  if(l.kind==="turf")h+='<span class="ball b'+(x&&x[1]!==null&&x[1]===d.extras[1]?" hit":"")+'" title="'+(L==="en"?"Refund":"Reintegro")+'">'+t.reL+" "+d.extras[1]+"</span>"}
 return h}
function renderTabs(){var h="";LOTS.forEach(function(l){h+='<button type="button" data-id="'+l.id+'" class="'+(l.id===CUR?"on":"")+'">'+esc(gname(l))+"</button>"});$("tabs").innerHTML=h;
 Array.prototype.forEach.call($("tabs").querySelectorAll("button"),function(b){b.onclick=function(){CUR=b.getAttribute("data-id");LAST=null;$("out").innerHTML="";$("err").textContent="";renderAll(true)}})}
function renderForm(reset){var l=lot(CUR),t=T[L],j=DATA[CUR],sel=$("draw"),old=sel.value;
 if(j===undefined){sel.innerHTML="<option>"+t.loading+"</option>"}else if(!j){sel.innerHTML="<option>"+t.fail+"</option>"}
 else{sel.innerHTML=draws(j).map(function(d){return '<option value="'+d.date+'">'+fdate(d.date)+"</option>"}).join("");if(old&&!reset)sel.value=old;if(!sel.value&&draws(j)[0])sel.value=draws(j)[0].date}
 var nb=$("nums");if(reset||nb.getAttribute("data-lot")!==CUR){var h="";for(var i=0;i<l.k;i++)h+='<input type="number" inputmode="numeric" min="1" max="'+l.max+'" class="n" aria-label="'+(i+1)+'">';nb.innerHTML=h;nb.setAttribute("data-lot",CUR);
  var e=$("extra"),inp=function(a,b,lab){return '<input type="number" inputmode="numeric" min="'+a+'" max="'+b+'" class="bonus x" aria-label="'+lab+'">'};
  if(l.kind==="pb")e.innerHTML=inp(0,9,"R");else if(l.kind==="em")e.innerHTML=inp(1,12,"★1")+inp(1,12,"★2");
  else if(l.kind==="gordo")e.innerHTML=inp(0,9,t.kL);else if(l.kind==="dreams")e.innerHTML=inp(1,5,t.dL);else e.innerHTML=inp(1,12,t.hL)+inp(0,9,"R")}
 $("lExtra").textContent={pb:t.lR,em:t.lS,gordo:t.lK,dreams:t.lD,turf:t.lH}[l.kind]}
function renderTables(){var l=lot(CUR),t=T[L],j=DATA[CUR];$("tLast").textContent=f(t.tLast,{n:10,g:gname(l)});$("tPrize").textContent=f(t.tPrize,{g:gname(l)});
 $("lh").innerHTML="<tr><th>"+t.lh.join("</th><th>")+"</th></tr>";$("ph").innerHTML="<tr><th>"+t.ph.join("</th><th>")+"</th></tr>";
 $("lb").innerHTML=j?draws(j).map(function(d){return "<tr><td>"+fdate(d.date)+"</td><td>"+balls(d,null,null,l)+"</td></tr>"}).join(""):"";
 var p="";if(l.kind==="pb"){var nm=L==="en"?" + bonus":" + complementario";if(l.esp)p+="<tr><td>"+(L==="en"?"Special":"Especial")+"</td><td>6 + "+(L==="en"?"refund":"reintegro")+"</td></tr>";
  [["1","6"],["2","5"+nm],["3","5"],["4","4"],["5","3"]].forEach(function(r){p+="<tr><td>"+ord(+r[0])+"</td><td>"+r[1]+"</td></tr>"});p+="<tr><td>"+(L==="en"?"Refund":"Reintegro")+"</td><td>"+(L==="en"?"Refund number":"Número de reintegro")+"</td></tr>"}
 else if(l.kind==="em")EM.forEach(function(r,i){p+="<tr><td>"+ord(i+1)+"</td><td>"+r[0]+" + "+r[1]+" ★</td></tr>"});
 else if(l.kind==="dreams"){p+="<tr><td>"+ord(1)+"</td><td>6 + "+t.xD+"</td></tr><tr><td>"+ord(2)+"</td><td>6</td></tr>";[5,4,3,2].forEach(function(n,i){p+="<tr><td>"+ord(i+3)+"</td><td>"+n+"</td></tr>"})}
 else{var tb=l.kind==="gordo"?GD:TF,xn=l.kind==="gordo"?t.xK:t.xH;tb.forEach(function(r,i){p+="<tr><td>"+ord(i+1)+"</td><td>"+r[0]+(r[1]?" + "+xn:"")+"</td></tr>"});
  p+="<tr><td>"+(L==="en"?"Refund":"Reintegro")+"</td><td>"+(l.kind==="gordo"?(L==="en"?"Key number only":"Solo el número clave"):(L==="en"?"Refund number":"Número de reintegro"))+"</td></tr>"}
 $("pb").innerHTML=p;$("pnote").textContent=t.pnote}
function check(){var l=lot(CUR),t=T[L],j=DATA[CUR],er=$("err");er.textContent="";if(!j)return;var v=[],seen={},i,ins=document.querySelectorAll("#nums .n");
 for(i=0;i<ins.length;i++){var s=ins[i].value.trim();if(s===""){er.textContent=t.eEmpty;return}var n=Number(s);if(!(n>=1&&n<=l.max&&Math.floor(n)===n)){er.textContent=f(t.eRange,{max:l.max});return}if(seen[n]){er.textContent=t.eDup;return}seen[n]=1;v.push(n)}
 var xs=document.querySelectorAll("#extra .x"),x;
 var num=function(q,a,b){q=q.trim();var z=Number(q);return(q!==""&&z>=a&&z<=b&&Math.floor(z)===z)?z:null};
 if(l.kind==="pb"){var r=xs[0].value.trim();if(r===""){x=null}else{x=Number(r);if(!(x>=0&&x<=9&&Math.floor(x)===x)){er.textContent=t.eR;return}}}
 else if(l.kind==="gordo"){x=num(xs[0].value,0,9);if(x===null){er.textContent=t.eK;return}}
 else if(l.kind==="dreams"){x=num(xs[0].value,1,5);if(x===null){er.textContent=t.eD;return}}
 else if(l.kind==="turf"){var hz=num(xs[0].value,1,12),rz=null;if(hz===null){er.textContent=t.eH;return}if(xs[1].value.trim()!==""){rz=num(xs[1].value,0,9);if(rz===null){er.textContent=t.eR;return}}x=[hz,rz]}
 else{x=[];for(i=0;i<xs.length;i++){var q=xs[i].value.trim(),z=Number(q);if(q===""){er.textContent=t.eEmpty;return}if(!(z>=1&&z<=12&&Math.floor(z)===z)||x.indexOf(z)>=0){er.textContent=t.eS;return}x.push(z)}}
 LAST={v:v,x:x};show()}
function show(){if(!LAST||!DATA[CUR])return;var l=lot(CUR),t=T[L],ds=draws(DATA[CUR]),dt=$("draw").value,d=null,i;for(i=0;i<ds.length;i++)if(ds[i].date===dt)d=ds[i];if(!d)return;
 var r=tier(l,d,LAST.v,LAST.x),won=r.cat>0||r.re,cnt=0;ds.forEach(function(e){var q=tier(l,e,LAST.v,LAST.x);if(q.cat>0||q.re)cnt++});
 var h='<div class="res'+(won?" win":"")+'"><h2>'+(won?t.win:t.lose)+"</h2><p><b>"+f(t.match,{m:r.m,k:l.k})+(l.kind==="pb"&&r.c&&r.m===5?t.matchC:"")+(l.kind==="em"?f(t.matchS,{s:r.s}):"")+(r.c&&l.kind!=="pb"?{gordo:t.matchK,dreams:t.matchD,turf:t.matchH}[l.kind]:"")+"</b></p>";
 if(r.esp)h+='<p class="big">'+t.esp+"</p>";else if(r.cat)h+='<p class="big">'+f(t.cat,{c:ord(r.cat)})+"</p>";
 if(r.re)h+="<p>"+(l.kind==="gordo"?t.reintK:t.reint)+"</p>";if(won)h+='<p class="small">'+t.amount+"</p>";
 h+='<p class="small">'+f(t.drawn,{d:fdate(d.date)})+"</p><div>"+balls(d,LAST.v,LAST.x,l)+"</div>";
 h+='<p class="small">'+f(t.hist,{p:cnt,n:ds.length})+"</p>";if(won)h+='<p class="small"><b>'+t.claim+"</b></p>";h+="</div>";$("out").innerHTML=h}
function renderText(){var t=T[L];document.documentElement.lang=L;document.title=t.title;
 ["t1","t2","lDraw","lNums","go","b1","b2","b3","b4","note","tFaq","l1","l2","l3","l6","l7","l8","l4","l5","foot"].forEach(function(k){$(k).textContent=t[k]});
 ["l1","l2","l3","l6","l7","l8"].forEach(function(k,i){$(k).href=LOTS[i][L]});
 $("faq").innerHTML=t.faq.map(function(q){return "<details><summary>"+esc(q[0])+"</summary><p>"+esc(q[1])+"</p></details>"}).join("");
 $("bes").className=L==="es"?"on":"";$("ben").className=L==="en"?"on":""}
function renderAll(reset){renderText();renderTabs();renderForm(reset);renderTables();show()}
function load(id){fetch("/data/"+id+".json?v="+Math.floor(Date.now()/600000)).then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(j){DATA[id]=j;if(id===CUR)renderAll()}).catch(function(){if(DATA[id]===undefined)DATA[id]=false;if(id===CUR)renderAll()})}
$("bes").onclick=function(){L="es";try{localStorage.setItem("lp_lang","es")}catch(e){}renderAll()};
$("ben").onclick=function(){L="en";try{localStorage.setItem("lp_lang","en")}catch(e){}renderAll()};
$("go").onclick=check;$("draw").onchange=show;
renderAll(true);LOTS.forEach(function(l){load(l.id)});
})();
