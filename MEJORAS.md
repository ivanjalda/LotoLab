# MEJORAS de LotoPulse

## Estado (hecho)
- Motor de mantenimiento: scripts/mantenimiento.py, cada 3 h, con revisión diaria (data/revision.json).
- Motor de mejora: scripts/mejora.py + scripts/hoy.py + scripts/premium_combos.py, cada día 06:40 UTC. Genera data/resumen_diario.json, data/publicaciones.json, data/crecimiento.json, data/premium_combos.json y hoy.html, y avisa a Bing con IndexNow.
- Páginas: cuenta.html, admin.html, premium.html, hoy.html, combinaciones.html, aciertos.html.
- Firebase Auth + Firestore (colección users).
- Favoritos Premium en cuenta.html (campo favorites en users, máx. 20; solo plan distinto de free).
- Exportar a CSV: combinaciones.html muestra a Premium un botón «Descargar CSV» con todas las combinaciones de todos los sorteos (columnas loteria, sorteo, combinacion, n1..nN, extra; con BOM para abrir bien en Excel). Se genera en el navegador, sin servidor. Posible mejora: CSV del historial de aciertos (aciertos.html), pública.
- Todas las combinaciones Premium: combinaciones.html muestra hasta 25 combinaciones por sorteo (las 5 primeras son las gratuitas de sugerencias.json) leyendo data/premium_combos.json, solo si users/{uid}.plan es distinto de free.
- Historial de aciertos: aciertos.html (pública, ES/EN, ancho completo) lee data/historial.json y muestra, por lotería, premios de nuestras combinaciones frente al azar (prueba en 150 sorteos pasados + en vivo) y los últimos 30 sorteos resueltos. Con aviso de que las diferencias pueden ser azar.

## PENDIENTES (por prioridad)
- [x] (a) Premium: favoritos en el perfil (cuenta.html) — hecho 2026-11-30
- [x] (b) Premium: todas las combinaciones por sorteo — hecho 2026-12-02 (combinaciones.html + scripts/premium_combos.py)
- [x] (c) Historial de aciertos del análisis transparente — hecho 2026-12-03 (aciertos.html)
- [x] (d) Exportar a CSV — hecho 2026-12-04 (botón Descargar CSV en combinaciones.html)
- [ ] (e) Loterías de México (Melate, Revancha, Revanchita)
- [ ] (f) Combinaciones para las loterías de España en sugerencias.json
- [x] (g) Enlaces a Hoy, Combinaciones, Aciertos y Premium en el menú de la portada (ES/EN) y en sitemap.xml — hecho 2026-12-05
- [x] (h) Textos de venta: Suscripción de la portada y premium.html reescritas (3 $/mes, ventajas reales vs. «muy pronto», para quién es, preguntas frecuentes) — hecho 2026-12-06. Falta SEO fino en hoy/combinaciones/aciertos/cuenta — EN CURSO: premium.html hecho 2026-12-06; faltan hoy.html (generada por scripts/hoy.py), combinaciones.html, aciertos.html y cuenta.html (Open Graph, JSON-LD, descripción más vendedora)
  - 2026-12-07 (turno de noche): (h) TERMINADO. hoy.html (scripts/hoy.py) con descripción que vende, Open Graph, datos para Google y caja «Crear cuenta gratis / Ver Premium» ES/EN; recuerda el idioma elegido (lp_lang). combinaciones, aciertos y cuenta con Open Graph, Twitter y JSON-LD; imagen para compartir img/og-lotopulse.png en todas (también en las 6 páginas de scripts/seo.py); cuenta.html en sitemap.xml.
- [ ] (i) Alertas por Telegram personales para Premium (bot por crear con @BotFather; ver noche/autorizaciones.md en YARVIS)
- [x] (j) Panel admin: lista de espera (waitlist) y conversión a pago — hecho 2026-12-09 (admin.html)

- SEO EE. UU.: scripts/seo.py genera cada día 6 páginas (Powerball, Mega Millions y Millionaire for Life, en inglés y español: *-statistics.html y estadisticas-*.html) con datos reales, probabilidad calculada, preguntas frecuentes (datos para Google), hreflang, sitemap y aviso a Bing (IndexNow). Enlazadas desde el pie de la portada.

## Reglas
- Todo gratis. No cambiar precios ni enlaces de Stripe. Nunca decir que una combinación aumenta la probabilidad de ganar. Aviso +18 siempre.

## Notas técnicas
- Los favoritos se guardan con updateDoc en users/{uid}. Si las reglas de Firestore no permiten el campo favorites, al guardar saldrá "No se pudo completar": habría que añadir favorites a las reglas (lo ve Iván en la consola de Firebase). Con la cuenta gratis solo se pudo verificar la vista de invitación a Premium; la caja de favoritos no se pudo probar sin una cuenta Premium.
- combinaciones.html: igual que los favoritos, solo se pudo verificar la vista de invitación (cuenta gratis). Los datos data/premium_combos.json están generados (25 por sorteo en Powerball, Mega Millions y Millionaire for Life). Ojo: el filtro Premium es solo de la página; el archivo JSON es público en GitHub Pages (no hay servidor), así que es una comodidad, no una cerradura. Para bloquearlo de verdad habría que servir los datos desde Firestore con reglas por plan.
- premium_combos.py reutiliza las reglas de sugerencias.py y se ejecuta una vez al día; si cambia el sorteo objetivo entre ejecuciones, la lista puede ir hasta un día por detrás de sugerencias.json.
- aciertos.html no necesita script nuevo: se actualiza sola porque data/historial.json ya lo regenera el motor de datos. Posible mejora: gráfico de evolución y cuenta atrás hasta el próximo sorteo.
- Avisos pendientes de revision.json: fotos 404 de los anuncios DAZMOND, DAZ Premium Fit y Valmont & Co. (no se muestran); revisar rutas en img/.

- Chat de atención ES/EN: chat.js (preguntas frecuentes reales, logo, aviso +18; lo que no sabe lo deriva a redes@lotopulse.com). Cargado en portada, premium y cuenta.
- Precio: Premium 3 $/mes (producto ya creado en Stripe, 29/11/2026). Falta el enlace de pago: cuando exista, ponerlo en const PAY de premium.html y en yarvis/negocio.json.

## Registro diario
- 2026-11-30: creado este archivo. Revisión sin errores. Hecho (a): favoritos Premium en cuenta.html, verificado en vivo (portada y cuenta OK). Siguiente: (b).
- 2026-12-02: revisión sin errores ni avisos abiertos (solo los 3 avisos de fotos). Hecho (b): todas las combinaciones Premium (combinaciones.html + scripts/premium_combos.py conectado a mejora.yml; flujo lanzado a mano y datos generados). Verificado en vivo: página y portada OK. Siguiente: (c).
- 2026-12-03: revisión sin errores ni incidencias abiertas (solo los 3 avisos de fotos). Hecho (c): aciertos.html, verificada en vivo con datos reales. Siguiente: (d) exportar a CSV (o (g) para dar enlaces a las páginas nuevas desde la portada).
- 2026-12-04: revisión sin errores ni incidencias abiertas (solo los 3 avisos de fotos). Hecho (d): botón Descargar CSV en combinaciones.html (Premium); verificado en vivo (página y portada OK; CSV probado con los datos reales: 75 filas). Siguiente: (g) enlaces desde la portada y sitemap.

- 2026-12-05: revisión sin errores ni incidencias abiertas (solo los 3 avisos de fotos). Hecho (g): el menú de la portada tiene enlaces a Hoy, Combinaciones, Aciertos y Premium (texto ES/EN con claves nav_today, nav_combos, nav_hits, nav_prem; Premium en dorado) y sitemap.xml incluye premium, combinaciones y aciertos; verificado en vivo (menú y vista España OK). Nota: hoy.py solo añade hoy.html al sitemap, las otras tres se añadieron a mano. Siguiente: (e) México necesita antes localizar una fuente de datos real gratuita; si no se encuentra, hacer (f) o (h).
- 2026-12-06: revisión sin errores ni incidencias abiertas (solo los 3 avisos de fotos). Hecho (h) en parte: premium.html con título y descripción nuevos, Open Graph/Twitter, JSON-LD, bloque «Sin promesas falsas», enlaces a Hoy/Combinaciones/Aciertos y título según idioma; verificado en vivo (página y portada OK). Aviso para Iván: premium.html muestra Premium a 2 € / mes y el encargo habla de 3 $ / mes; no se ha tocado el precio. Siguiente: terminar (h) en el resto de vistas, o (e) México si se encuentra fuente de datos gratuita, o (f).
# MEJORAS de LotoPulse

## Estado (hecho)
- Motor de mantenimiento: scripts/mantenimiento.py, cada 3 h, con revisión diaria (data/revision.json).
- Motor de mejora: scripts/mejora.py + scripts/hoy.py + scripts/premium_combos.py, cada día 06:40 UTC. Genera data/resumen_diario.json, data/publicaciones.json, data/crecimiento.json, data/premium_combos.json y hoy.html, y avisa a Bing con IndexNow.
- Páginas: cuenta.html, admin.html, premium.html, hoy.html, combinaciones.html, aciertos.html.
- Firebase Auth + Firestore (colección users).
- Favoritos Premium en cuenta.html (campo favorites en users, máx. 20; solo plan distinto de free).
- Exportar a CSV: combinaciones.html muestra a Premium un botón «Descargar CSV» con todas las combinaciones de todos los sorteos (columnas loteria, sorteo, combinacion, n1..nN, extra; con BOM para abrir bien en Excel). Se genera en el navegador, sin servidor. Posible mejora: CSV del historial de aciertos (aciertos.html), pública.
- Todas las combinaciones Premium: combinaciones.html muestra hasta 25 combinaciones por sorteo (las 5 primeras son las gratuitas de sugerencias.json) leyendo data/premium_combos.json, solo si users/{uid}.plan es distinto de free.
- Historial de aciertos: aciertos.html (pública, ES/EN, ancho completo) lee data/historial.json y muestra, por lotería, premios de nuestras combinaciones frente al azar (prueba en 150 sorteos pasados + en vivo) y los últimos 30 sorteos resueltos. Con aviso de que las diferencias pueden ser azar.

## PENDIENTES (por prioridad)
- [x] (a) Premium: favoritos en el perfil (cuenta.html) — hecho 2026-11-30
- [x] (b) Premium: todas las combinaciones por sorteo — hecho 2026-12-02 (combinaciones.html + scripts/premium_combos.py)
- [x] (c) Historial de aciertos del análisis transparente — hecho 2026-12-03 (aciertos.html)
- [x] (d) Exportar a CSV — hecho 2026-12-04 (botón Descargar CSV en combinaciones.html)
- [ ] (e) Loterías de México (Melate, Revancha, Revanchita)
- [ ] (f) Combinaciones para las loterías de España en sugerencias.json
- [x] (g) Enlaces a Hoy, Combinaciones, Aciertos y Premium en el menú de la portada (ES/EN) y en sitemap.xml — hecho 2026-12-05
- [x] (h) Textos de venta: Suscripción de la portada y premium.html reescritas (3 $/mes, ventajas reales vs. «muy pronto», para quién es, preguntas frecuentes) — hecho 2026-12-06. Falta SEO fino en hoy/combinaciones/aciertos/cuenta
- [ ] (i) Alertas por Telegram personales para Premium (bot por crear con @BotFather; ver noche/autorizaciones.md en YARVIS)
- [x] (j) Panel admin: lista de espera (waitlist) y conversión a pago — hecho 2026-12-09 (admin.html)

## Reglas
- Todo gratis. No cambiar precios ni enlaces de Stripe. Nunca decir que una combinación aumenta la probabilidad de ganar. Aviso +18 siempre.

## Notas técnicas
- Los favoritos se guardan con updateDoc en users/{uid}. Si las reglas de Firestore no permiten el campo favorites, al guardar saldrá "No se pudo completar": habría que añadir favorites a las reglas (lo ve Iván en la consola de Firebase). Con la cuenta gratis solo se pudo verificar la vista de invitación a Premium; la caja de favoritos no se pudo probar sin una cuenta Premium.
- combinaciones.html: igual que los favoritos, solo se pudo verificar la vista de invitación (cuenta gratis). Los datos data/premium_combos.json están generados (25 por sorteo en Powerball, Mega Millions y Millionaire for Life). Ojo: el filtro Premium es solo de la página; el archivo JSON es público en GitHub Pages (no hay servidor), así que es una comodidad, no una cerradura. Para bloquearlo de verdad habría que servir los datos desde Firestore con reglas por plan.
- premium_combos.py reutiliza las reglas de sugerencias.py y se ejecuta una vez al día; si cambia el sorteo objetivo entre ejecuciones, la lista puede ir hasta un día por detrás de sugerencias.json.
- aciertos.html no necesita script nuevo: se actualiza sola porque data/historial.json ya lo regenera el motor de datos. Posible mejora: gráfico de evolución y cuenta atrás hasta el próximo sorteo.
- Avisos pendientes de revision.json: fotos 404 de los anuncios DAZMOND, DAZ Premium Fit y Valmont & Co. (no se muestran); revisar rutas en img/.

## Registro diario
- 2026-11-30: creado este archivo. Revisión sin errores. Hecho (a): favoritos Premium en cuenta.html, verificado en vivo (portada y cuenta OK). Siguiente: (b).
- 2026-12-02: revisión sin errores ni avisos abiertos (solo los 3 avisos de fotos). Hecho (b): todas las combinaciones Premium (combinaciones.html + scripts/premium_combos.py conectado a mejora.yml; flujo lanzado a mano y datos generados). Verificado en vivo: página y portada OK. Siguiente: (c).
- 2026-12-03: revisión sin errores ni incidencias abiertas (solo los 3 avisos de fotos). Hecho (c): aciertos.html, verificada en vivo con datos reales. Siguiente: (d) exportar a CSV (o (g) para dar enlaces a las páginas nuevas desde la portada).
- 2026-12-04: revisión sin errores ni incidencias abiertas (solo los 3 avisos de fotos). Hecho (d): botón Descargar CSV en combinaciones.html (Premium); verificado en vivo (página y portada OK; CSV probado con los datos reales: 75 filas). Siguiente: (g) enlaces desde la portada y sitemap.

- 2026-12-05: revisión sin errores ni incidencias abiertas (solo los 3 avisos de fotos). Hecho (g): el menú de la portada tiene enlaces a Hoy, Combinaciones, Aciertos y Premium (texto ES/EN con claves nav_today, nav_combos, nav_hits, nav_prem; Premium en dorado) y sitemap.xml incluye premium, combinaciones y aciertos; verificado en vivo (menú y vista España OK). Nota: hoy.py solo añade hoy.html al sitemap, las otras tres se añadieron a mano. Siguiente: (e) México necesita antes localizar una fuente de datos real gratuita; si no se encuentra, hacer (f) o (h).
- 2026-12-06 (noche): Suscripción de la portada y premium.html reescritas para vender Premium a 3 $/mes con ventajas honestas (ya disponible vs. muy pronto), para quién es y preguntas frecuentes; chat de atención ES/EN; kit de empresa en YARVIS noche/kits/lotopulse.md. Pendiente de Iván: ver noche/autorizaciones.md.
- 2026-12-06 (noche, vuelta 2): páginas de búsqueda EE. UU. en inglés y español (scripts/seo.py conectado a mejora.yml), título y descripción de la portada orientados a Powerball/Mega Millions, enlaces en el pie. Siguiente: texto de ventas en cuenta.html y avisos de bote (Premium).
- 2026-12-07 18:15 (turno de noche): aciertos.html (la página de confianza) no tenía ningún botón de alta: ahora caja «Crear cuenta gratis / Ver Premium» ES/EN justo tras los resultados, inglés por defecto si el navegador no está en español y chat de ayuda.
- 2026-12-07 (vuelta 4): motor de competencia (scripts/competencia.py, motor 5): cada día compara 3 páginas reales (Powerball.net, Lottery.co.uk, LotteryUSA) con la nuestra y guarda huecos en data/competencia.json. Mejora aplicada tras el estudio: parejas de números más repetidas y calientes/fríos de los últimos 20 sorteos en las 6 páginas de estadísticas (datos reales; los fríos y calientes coinciden con los de Powerball.net). Asistente del chat ampliado: ayuda a elegir plan, guía «cómo empiezo», comprobador, botes, fuentes, cuenta y datos, y pasa a una persona por correo.

- 2026-12-09: revisión sin errores ni incidencias abiertas (solo los 3 avisos de fotos). Hecho (j): admin.html muestra «En lista de espera Premium» (waitlist y plan free), «Conversión a pago» (% de pago sobre el total), columna Lista de espera en la tabla y en el CSV; verificado en vivo. Nota: (f) ya está cubierto en parte: cada es_*.json tiene su bloque suggest/live (espana.py) con 5 combinaciones; falta llevarlas a combinaciones.html. (e) México sigue sin fuente de datos gratuita localizada. Siguiente: (f) en combinaciones.html/Premium, o (e). Ojo: este archivo tiene partes duplicadas (Estado/Pendientes aparecen dos veces); conviene limpiarlo.
