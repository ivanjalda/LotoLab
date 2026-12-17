# Aviso de salida con recurso gratuito

> Motor `cro_popup_salida` · LotoPulse · 2026-12-17
> Estado: **propuesta** (solo propuesta; no se publica ni se envia nada sin pasar por la revision y por el aviso de Telegram con «No publicar»).

Sin cuenta atras, sin «ultima oportunidad» y sin descuentos: solo un recurso util. Obligatorio por la regla de juego responsable de la marca.

Oferta por pagina:

| Pagina | Idioma | Texto de la oferta |
|---|---|---|
| cuenta.html | es | Lista de pasos de «Crea tu cuenta gratis · LotoPulse» para guardar (gratis) |
| privacidad.html | es | Lista de pasos de «Política de privacidad» para guardar (gratis) |
| terminos.html | es | Lista de pasos de «Términos de uso» para guardar (gratis) |
| premium.html | es | Lista de pasos de «LotoPulse Premium» para guardar (gratis) |
| lottery-number-checker.html | en | Step-by-step checklist for “Did I Win? Powerball & Mega Millions Number Checker” (free) |
| euromillions-statistics.html | en | Step-by-step checklist for “EuroMillions Statistics” (free) |
| la-primitiva-statistics.html | en | Step-by-step checklist for “La Primitiva Statistics” (free) |
| el-gordo-statistics.html | en | Step-by-step checklist for “El Gordo de la Primitiva Statistics” (free) |

Codigo base (sustituir {OFERTA} por el texto de la pagina):

```html
<div id="salida" role="dialog" aria-modal="true" aria-labelledby="salida-t" hidden style="position:fixed;inset:0;background:#0009;display:flex;align-items:center;justify-content:center;z-index:9999">
  <div style="background:#fff;color:#111;padding:24px;border-radius:12px;width:min(92vw,420px)">
    <p id="salida-t"><strong>{OFERTA}</strong></p>
    <p><a href="https://lotopulse.com/premium.html">Guia gratuita</a></p>
    <button type="button" id="salida-x">Cerrar</button>
  </div>
</div>
<script>
(function(){var d=document.getElementById('salida'),k='salida_vista';if(sessionStorage.getItem(k)||matchMedia('(pointer:coarse)').matches)return;
function m(){d.hidden=false;sessionStorage.setItem(k,1);document.getElementById('salida-x').focus();}
document.addEventListener('mouseout',function(e){if(e.clientY<=0&&!e.relatedTarget)m();});
function c(){d.hidden=true;}document.getElementById('salida-x').onclick=c;document.addEventListener('keydown',function(e){if(e.key==='Escape')c();});})();
</script>
```

> Borrador informativo: LotoPulse ofrece estadistica, nunca prediccion ni garantia de premios. Solo mayores de 18 anos. Ayuda: jugarbien.es (Espana) · 1-800-GAMBLER (EE. UU.).

— Premio, Jefe de conversion de LotoPulse
