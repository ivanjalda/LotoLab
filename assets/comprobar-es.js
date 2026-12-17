/* Comprobador de La Primitiva, Bonoloto y Euromillones (LotoPulse).
   Lee los últimos sorteos de /data/es_*.json y compara en el navegador: no se envía ni se guarda nada.
   Categorías según las reglas oficiales de cada juego; el importe de cada categoría cambia en cada sorteo
   (escrutinio oficial), por eso no se inventa ninguna cantidad. */
(function(){
var LOTS=[
 {id:"es_primitiva",name:"La Primitiva",slug:"primitiva",k:6,max:49,kind:"pb",esp:true,es:"/estadisticas-primitiva.html",en:"/la-primitiva-statistics.html"},
 {id:"es_bonoloto",name:"Bonoloto",slug:"bonoloto",k:6,max:49,kind:"pb",esp:false,es:"/estadisticas-bonoloto.html",en:"/bonoloto-statistics.html"},
 {id:"es_euromillones",name:"Euromillones",enName:"EuroMillions",slug:"euromillones",k:5,max:50,kind:"em",es:"/estadisticas-euromillones.html",en:"/euromillions-statistics.html"}];
/* Euromillones: [números, estrellas] de la 1.ª a la 13.ª categoría */
var EM=[[5,2],[5,1],[5,0],[4,2],[4,1],[3,2],[4,0],[2,2],[3,1],[3,0],[1,2],[2,1],[2,0]];
var T={es:{
 title:"Comprobar Primitiva, Bonoloto y Euromillones: ¿he ganado? | LotoPulse",
 t1:"¿He ganado? Comprueba tu Primitiva, Bonoloto o Euromillones",
 t2:"Elige el juego y el sorteo, escribe tus números y mira en segundos tus aciertos y tu categoría de premio. Gratis y sin guardar nada.",
 lDraw:"Sorteo",lNums:"Tus números",lR:"Reintegro (opcional, 0-9)",lS:"Tus 2 estrellas (1-12)",go:"Comprobar",
 loading:"Cargando los últimos sorteos…",fail:"Ahora mismo no podemos cargar los sorteos. Prueba de nuevo en un minuto.",
 eEmpty:"Rellena todos los números.",eRange:"Cada número debe estar entre 1 y {max}.",eDup:"No repitas números.",eR:"El reintegro debe ser un número del 0 al 9.",eS:"Cada estrella debe estar entre 1 y 12, sin repetir.",
 win:"¡Hay premio!",lose:"Esta vez no hay premio",
 cat:"Categoría: {c}",esp:"Categoría especial (6 aciertos + reintegro)",reint:"Has acertado el reintegro: premio de reintegro (devuelve el importe jugado).",
 match:"Has acertado {m} de {k} números",matchC:" + el complementario",matchS:" y {s} de 2 estrellas",
 amount:"El importe de cada categoría cambia en cada sorteo según el escrutinio oficial.",
 claim:"Confirma siempre tu boleto en loteriasyapuestas.es o en un punto de venta oficial antes de cobrar.",
 drawn:"Combinación ganadora del {d}",hist:"Con estos números habrías tenido premio en {p} de los últimos {n} sorteos.",
 b1:"No te pierdas ningún sorteo",b2:"Crea tu cuenta gratis, sin tarjeta: estadísticas de España y EE. UU., números del día, botes y correo diario.",b3:"Crear cuenta gratis",b4:"Ver Premium",
 tLast:"Últimos {n} resultados de {g}",lh:["Fecha","Combinación ganadora"],
 tPrize:"Categorías de premio de {g}",ph:["Categoría","Aciertos"],
 comp:"C",reL:"R",star:"★",
 pnote:"Categorías según las reglas oficiales de Loterías y Apuestas del Estado. El importe de cada una se reparte en cada sorteo entre los acertantes.",
 note:"Información, no predicción: ninguna combinación aumenta la probabilidad de ganar. La comprobación se hace en tu navegador y el sorteo más reciente puede tardar unas horas en aparecer. Resultados: copia diaria de los resultados oficiales; el resultado que vale es el de loteriasyapuestas.es. Solo mayores de 18 años. Juega con responsabilidad.",
 tFaq:"Preguntas frecuentes",
 faq:[["¿Cómo sé si mi boleto de la Primitiva tiene premio?","Elige La Primitiva, el sorteo, escribe tus 6 números y, si quieres, tu reintegro. Verás cuántos aciertos tienes y la categoría. El importe de cada categoría cambia en cada sorteo: confírmalo siempre en loteriasyapuestas.es o en un punto de venta."],
  ["¿Cuándo cuenta el complementario?","En La Primitiva y en Bonoloto el complementario solo cambia la categoría cuando aciertas 5 números: 5 + complementario es la 2.ª categoría."],
  ["¿Qué categorías de premio tiene Euromillones?","Trece: desde 5 números + 2 estrellas (1.ª) hasta 2 números + 0 estrellas (13.ª). El comprobador te dice en cuál estás."],
  ["¿Guardáis mis números?","No. La comprobación se hace en tu navegador y no se envía ni se guarda nada."]],
 l1:"Estadísticas La Primitiva",l2:"Estadísticas Bonoloto",l3:"Estadísticas Euromillones",l4:"Comprobar Powerball y Mega Millions",l5:"Números de hoy",
 foot:"© Community16 LLC · LotoPulse · Información estadística, no predicción. +18. Juega con responsabilidad. Si el juego es un problema: 900 200 225 (España)."},
en:{
 title:"Spain lottery checker: La Primitiva, Bonoloto & EuroMillions | LotoPulse",
 t1:"Did I win? Check your La Primitiva, Bonoloto or EuroMillions ticket",
 t2:"Pick the game and the draw, type your numbers and see your matches and prize tier in seconds. Free, and nothing is stored.",
 lDraw:"Draw",lNums:"Your numbers",lR:"Refund number (optional, 0-9)",lS:"Your 2 Lucky Stars (1-12)",go:"Check",
 loading:"Loading the latest draws…",fail:"We could not load the draws right now. Please try again in a minute.",
 eEmpty:"Fill in all the numbers.",eRange:"Each number must be between 1 and {max}.",eDup:"Do not repeat numbers.",eR:"The refund number must be from 0 to 9.",eS:"Each star must be between 1 and 12, without repeating.",
 win:"You have a prize!",lose:"No prize this time",
 cat:"Prize tier: {c}",esp:"Special tier (6 matches + refund number)",reint:"You matched the refund number (reintegro): you get the amount played back.",
 match:"You matched {m} of {k} numbers",matchC:" + the bonus ball",matchS:" and {s} of 2 stars",
 amount:"The amount of each tier changes every draw, according to the official results.",
 claim:"Always confirm your ticket at loteriasyapuestas.es or at an official retailer before claiming.",
 drawn:"Winning numbers of {d}",hist:"With these numbers you would have won a prize in {p} of the last {n} draws.",
 b1:"Never miss a draw",b2:"Create your free account, no card needed: Spain and US statistics, numbers of the day, jackpots and a daily email.",b3:"Create a free account",b4:"See Premium",
 tLast:"Latest {n} {g} results",lh:["Date","Winning numbers"],
 tPrize:"{g} prize tiers",ph:["Tier","Matches"],
 comp:"B",reL:"R",star:"★",
 pnote:"Tiers per the official rules of Loterías y Apuestas del Estado. The amount of each tier is shared among the winners of every draw.",
 note:"Information, not a prediction: no combination increases the probability of winning. The check runs in your browser and the newest draw may take a few hours to appear. Results: daily copy of the official results; the official result is the one at loteriasyapuestas.es. 18+ only. Play responsibly.",
 tFaq:"Frequently asked questions",
 faq:[["How do I check my La Primitiva ticket?","Choose La Primitiva, pick the draw, type your 6 numbers and, if you want, your refund number. You will see your matches and prize tier. Amounts change every draw: always confirm at loteriasyapuestas.es or at a retailer."],
  ["When does the bonus ball count?","In La Primitiva and Bonoloto the bonus ball (complementario) only changes the tier when you match 5 numbers: 5 + bonus is the 2nd tier."],
  ["How many prize tiers does EuroMillions have?","Thirteen: from 5 numbers + 2 stars (1st) to 2 numbers + 0 stars (13th). The checker tells you which one you are in."],
  ["Do you store my numbers?","No. The check runs in your browser and nothing is sent or stored."]],
 l1:"La Primitiva statistics",l2:"Bonoloto statistics",l3:"EuroMillions statistics",l4:"Powerball & Mega Millions checker",l5:"Today's numbers",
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
 else{r.s=d.extras.filter(function(n){return x.indexOf(n)>=0}).length;for(var i=0;i<EM.length;i++)if(EM[i][0]===m&&EM[i][1]===r.s){r.cat=i+1;break}}
 return r}
function balls(d,v,x,l){var h="";d.main.forEach(function(n){h+='<span class="ball'+(v&&v.indexOf(n)>=0?" hit":"")+'">'+n+"</span>"});
 if(l.kind==="pb"){h+='<span class="ball b'+(v&&v.indexOf(d.extras[0])>=0?" hit":"")+'" title="'+(L==="en"?"Bonus":"Complementario")+'">'+T[L].comp+" "+d.extras[0]+"</span>";
  h+='<span class="ball b'+(x!==null&&x!==undefined&&x===d.extras[1]?" hit":"")+'" title="'+(L==="en"?"Refund":"Reintegro")+'">'+T[L].reL+" "+d.extras[1]+"</span>"}
 else d.extras.forEach(function(n){h+='<span class="ball b'+(x&&x.indexOf(n)>=0?" hit":"")+'">★'+n+"</span>"});return h}
function renderTabs(){var h="";LOTS.forEach(function(l){h+='<button type="button" data-id="'+l.id+'" class="'+(l.id===CUR?"on":"")+'">'+esc(gname(l))+"</button>"});$("tabs").innerHTML=h;
 Array.prototype.forEach.call($("tabs").querySelectorAll("button"),function(b){b.onclick=function(){CUR=b.getAttribute("data-id");LAST=null;$("out").innerHTML="";$("err").textContent="";renderAll(true)}})}
function renderForm(reset){var l=lot(CUR),t=T[L],j=DATA[CUR],sel=$("draw"),old=sel.value;
 if(j===undefined){sel.innerHTML="<option>"+t.loading+"</option>"}else if(!j){sel.innerHTML="<option>"+t.fail+"</option>"}
 else{sel.innerHTML=draws(j).map(function(d){return '<option value="'+d.date+'">'+fdate(d.date)+"</option>"}).join("");if(old&&!reset)sel.value=old;if(!sel.value&&draws(j)[0])sel.value=draws(j)[0].date}
 var nb=$("nums");if(reset||nb.getAttribute("data-lot")!==CUR){var h="";for(var i=0;i<l.k;i++)h+='<input type="number" inputmode="numeric" min="1" max="'+l.max+'" class="n" aria-label="'+(i+1)+'">';nb.innerHTML=h;nb.setAttribute("data-lot",CUR);
  var e=$("extra");if(l.kind==="pb")e.innerHTML='<input type="number" inputmode="numeric" min="0" max="9" class="bonus x" aria-label="R">';else e.innerHTML='<input type="number" inputmode="numeric" min="1" max="12" class="bonus x" aria-label="★1"><input type="number" inputmode="numeric" min="1" max="12" class="bonus x" aria-label="★2">'}
 $("lExtra").textContent=l.kind==="pb"?t.lR:t.lS}
function renderTables(){var l=lot(CUR),t=T[L],j=DATA[CUR];$("tLast").textContent=f(t.tLast,{n:10,g:gname(l)});$("tPrize").textContent=f(t.tPrize,{g:gname(l)});
 $("lh").innerHTML="<tr><th>"+t.lh.join("</th><th>")+"</th></tr>";$("ph").innerHTML="<tr><th>"+t.ph.join("</th><th>")+"</th></tr>";
 $("lb").innerHTML=j?draws(j).map(function(d){return "<tr><td>"+fdate(d.date)+"</td><td>"+balls(d,null,null,l)+"</td></tr>"}).join(""):"";
 var p="";if(l.kind==="pb"){var nm=L==="en"?" + bonus":" + complementario";if(l.esp)p+="<tr><td>"+(L==="en"?"Special":"Especial")+"</td><td>6 + "+(L==="en"?"refund":"reintegro")+"</td></tr>";
  [["1","6"],["2","5"+nm],["3","5"],["4","4"],["5","3"]].forEach(function(r){p+="<tr><td>"+ord(+r[0])+"</td><td>"+r[1]+"</td></tr>"});p+="<tr><td>"+(L==="en"?"Refund":"Reintegro")+"</td><td>"+(L==="en"?"Refund number":"Número de reintegro")+"</td></tr>"}
 else EM.forEach(function(r,i){p+="<tr><td>"+ord(i+1)+"</td><td>"+r[0]+" + "+r[1]+" ★</td></tr>"});
 $("pb").innerHTML=p;$("pnote").textContent=t.pnote}
function check(){var l=lot(CUR),t=T[L],j=DATA[CUR],er=$("err");er.textContent="";if(!j)return;var v=[],seen={},i,ins=document.querySelectorAll("#nums .n");
 for(i=0;i<ins.length;i++){var s=ins[i].value.trim();if(s===""){er.textContent=t.eEmpty;return}var n=Number(s);if(!(n>=1&&n<=l.max&&Math.floor(n)===n)){er.textContent=f(t.eRange,{max:l.max});return}if(seen[n]){er.textContent=t.eDup;return}seen[n]=1;v.push(n)}
 var xs=document.querySelectorAll("#extra .x"),x;
 if(l.kind==="pb"){var r=xs[0].value.trim();if(r===""){x=null}else{x=Number(r);if(!(x>=0&&x<=9&&Math.floor(x)===x)){er.textContent=t.eR;return}}}
 else{x=[];for(i=0;i<xs.length;i++){var q=xs[i].value.trim(),z=Number(q);if(q===""){er.textContent=t.eEmpty;return}if(!(z>=1&&z<=12&&Math.floor(z)===z)||x.indexOf(z)>=0){er.textContent=t.eS;return}x.push(z)}}
 LAST={v:v,x:x};show()}
function show(){if(!LAST||!DATA[CUR])return;var l=lot(CUR),t=T[L],ds=draws(DATA[CUR]),dt=$("draw").value,d=null,i;for(i=0;i<ds.length;i++)if(ds[i].date===dt)d=ds[i];if(!d)return;
 var r=tier(l,d,LAST.v,LAST.x),won=r.cat>0||r.re,cnt=0;ds.forEach(function(e){var q=tier(l,e,LAST.v,LAST.x);if(q.cat>0||q.re)cnt++});
 var h='<div class="res'+(won?" win":"")+'"><h2>'+(won?t.win:t.lose)+"</h2><p><b>"+f(t.match,{m:r.m,k:l.k})+(l.kind==="pb"&&r.c&&r.m===5?t.matchC:"")+(l.kind==="em"?f(t.matchS,{s:r.s}):"")+"</b></p>";
 if(r.esp)h+='<p class="big">'+t.esp+"</p>";else if(r.cat)h+='<p class="big">'+f(t.cat,{c:ord(r.cat)})+"</p>";
 if(r.re)h+="<p>"+t.reint+"</p>";if(won)h+='<p class="small">'+t.amount+"</p>";
 h+='<p class="small">'+f(t.drawn,{d:fdate(d.date)})+"</p><div>"+balls(d,LAST.v,LAST.x,l)+"</div>";
 h+='<p class="small">'+f(t.hist,{p:cnt,n:ds.length})+"</p>";if(won)h+='<p class="small"><b>'+t.claim+"</b></p>";h+="</div>";$("out").innerHTML=h}
function renderText(){var t=T[L];document.documentElement.lang=L;document.title=t.title;
 ["t1","t2","lDraw","lNums","go","b1","b2","b3","b4","note","tFaq","l1","l2","l3","l4","l5","foot"].forEach(function(k){$(k).textContent=t[k]});
 $("l1").href=LOTS[0][L];$("l2").href=LOTS[1][L];$("l3").href=LOTS[2][L];
 $("faq").innerHTML=t.faq.map(function(q){return "<details><summary>"+esc(q[0])+"</summary><p>"+esc(q[1])+"</p></details>"}).join("");
 $("bes").className=L==="es"?"on":"";$("ben").className=L==="en"?"on":""}
function renderAll(reset){renderText();renderTabs();renderForm(reset);renderTables();show()}
function load(id){fetch("/data/"+id+".json?v="+Math.floor(Date.now()/600000)).then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(j){DATA[id]=j;if(id===CUR)renderAll()}).catch(function(){if(DATA[id]===undefined)DATA[id]=false;if(id===CUR)renderAll()})}
$("bes").onclick=function(){L="es";try{localStorage.setItem("lp_lang","es")}catch(e){}renderAll()};
$("ben").onclick=function(){L="en";try{localStorage.setItem("lp_lang","en")}catch(e){}renderAll()};
$("go").onclick=check;$("draw").onchange=show;
renderAll(true);LOTS.forEach(function(l){load(l.id)});
})();
