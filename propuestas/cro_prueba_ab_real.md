# Plan de pruebas A/B

> Motor `cro_prueba_ab_real` · LotoPulse · 2026-12-10
> Estado: **propuesta** (solo propuesta; no se publica ni se envia nada sin pasar por la revision y por el aviso de Telegram con «No publicar»).

Estado de la medicion: **sin datos todavia (la analitica propia no esta activa)**.

Regla de decision: no elegir ganador con menos de 400 visitas por variante ni antes de 14 dias; solo se cambia el titular si la variante B mejora la tasa de clics en la conversion de forma estable.

| Experimento | Pagina | Idioma | A (actual) | B (variante) |
|---|---|---|---|---|
| ab-es-cuenta-html | cuenta.html | es | Suscríbete gratis | Suscríbete gratis: lo esencial, paso a paso |
| ab-es-privacidad-html | privacidad.html | es | Política de privacidad | Política de privacidad: lo esencial, paso a paso |
| ab-es-terminos-html | terminos.html | es | Términos de uso | Términos de uso: lo esencial, paso a paso |
| ab-en-el-gordo-statistics-html | el-gordo-statistics.html | en | El Gordo de la Primitiva statistics: most common and overdue | El Gordo de la Primitiva statistics |
| ab-en-la-primitiva-statistics-html | la-primitiva-statistics.html | en | La Primitiva statistics: most common and overdue numbers | La Primitiva statistics |
| ab-en-euromillions-statistics-html | euromillions-statistics.html | en | EuroMillions statistics: most common and overdue numbers | EuroMillions statistics |

```js
// reparto estable por navegador (sin cookies de seguimiento): A o B segun un numero guardado en localStorage
var v=localStorage.getItem('ab_v')||(Math.random()<.5?'A':'B');localStorage.setItem('ab_v',v);
if(v==='B'){var h=document.querySelector('h1');if(h)h.textContent=window.AB_TITULAR_B;}
// al hacer clic en el boton de conversion: registrar {experimento, variante} en la analitica propia con consentimiento
```

> Borrador informativo: LotoPulse ofrece estadistica, nunca prediccion ni garantia de premios. Solo mayores de 18 anos. Ayuda: jugarbien.es (Espana) · 1-800-GAMBLER (EE. UU.).

— Premio, Jefe de conversion de LotoPulse
