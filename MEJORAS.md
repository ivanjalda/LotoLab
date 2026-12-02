# MEJORAS de LotoPulse

## Estado (hecho)
- Motor de mantenimiento: scripts/mantenimiento.py, cada 3 h, con revisión diaria (data/revision.json).
- Motor de mejora: scripts/mejora.py + scripts/hoy.py + scripts/premium_combos.py, cada día 06:40 UTC. Genera data/resumen_diario.json, data/publicaciones.json, data/crecimiento.json, data/premium_combos.json y hoy.html, y avisa a Bing con IndexNow.
- Páginas: cuenta.html, admin.html, premium.html, hoy.html, combinaciones.html.
- Firebase Auth + Firestore (colección users).
- Favoritos Premium en cuenta.html (campo favorites en users, máx. 20; solo plan distinto de free).
- Todas las combinaciones Premium: combinaciones.html muestra hasta 25 combinaciones por sorteo (las 5 primeras son las gratuitas de sugerencias.json) leyendo data/premium_combos.json, solo si users/{uid}.plan es distinto de free.

## PENDIENTES (por prioridad)
- [x] (a) Premium: favoritos en el perfil (cuenta.html) — hecho 2026-11-30
- [x] (b) Premium: todas las combinaciones por sorteo — hecho 2026-12-02 (combinaciones.html + scripts/premium_combos.py)
- [ ] (c) Historial de aciertos del análisis transparente
- [ ] (d) Exportar a CSV
- [ ] (e) Loterías de México (Melate, Revancha, Revanchita)
- [ ] (f) Combinaciones para las loterías de España en sugerencias.json
- [ ] (g) Enlace a hoy.html, premium.html y combinaciones.html desde el menú de la portada y sitemap (ahora combinaciones.html solo se llega con el enlace directo)
- [ ] (h) Mejorar textos de venta y SEO de cada vista
- [ ] (i) Alertas por Telegram para Premium
- [ ] (j) Panel admin: ver lista de espera (campo waitlist en users) y conversiones

## Reglas
- Todo gratis. No cambiar precios ni enlaces de Stripe. Nunca decir que una combinación aumenta la probabilidad de ganar. Aviso +18 siempre.

## Notas técnicas
- Los favoritos se guardan con updateDoc en users/{uid}. Si las reglas de Firestore no permiten el campo favorites, al guardar saldrá "No se pudo completar": habría que añadir favorites a las reglas (lo ve Iván en la consola de Firebase). Con la cuenta gratis solo se pudo verificar la vista de invitación a Premium; la caja de favoritos no se pudo probar sin una cuenta Premium.
- combinaciones.html: igual que los favoritos, solo se pudo verificar la vista de invitación (cuenta gratis). Los datos data/premium_combos.json están generados (25 por sorteo en Powerball, Mega Millions y Millionaire for Life). Ojo: el filtro Premium es solo de la página; el archivo JSON es público en GitHub Pages (no hay servidor), así que es una comodidad, no una cerradura. Para bloquearlo de verdad habría que servir los datos desde Firestore con reglas por plan.
- premium_combos.py reutiliza las reglas de sugerencias.py y se ejecuta una vez al día; si cambia el sorteo objetivo entre ejecuciones, la lista puede ir hasta un día por detrás de sugerencias.json.
- Avisos pendientes de revision.json: fotos 404 de los anuncios DAZMOND, DAZ Premium Fit y Valmont & Co. (no se muestran); revisar rutas en img/.

## Registro diario
- 2026-11-30: creado este archivo. Revisión sin errores. Hecho (a): favoritos Premium en cuenta.html, verificado en vivo (portada y cuenta OK). Siguiente: (b).
- 2026-12-02: revisión sin errores ni avisos abiertos (solo los 3 avisos de fotos). Hecho (b): todas las combinaciones Premium (combinaciones.html + scripts/premium_combos.py conectado a mejora.yml; flujo lanzado a mano y datos generados). Verificado en vivo: página y portada OK. Siguiente: (c).
