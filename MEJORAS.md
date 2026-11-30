# MEJORAS de LotoPulse

## Estado (hecho)
- Motor de mantenimiento: scripts/mantenimiento.py, cada 3 h, con revisión diaria (data/revision.json).
- Motor de mejora: scripts/mejora.py + scripts/hoy.py, cada día 06:40 UTC. Genera data/resumen_diario.json, data/publicaciones.json, data/crecimiento.json y hoy.html, y avisa a Bing con IndexNow.
- Páginas: cuenta.html, admin.html, premium.html, hoy.html.
- Firebase Auth + Firestore (colección users).

## PENDIENTES (por prioridad)
- [ ] (a) Premium: favoritos en el perfil (cuenta.html)
- [ ] (b) Premium: todas las combinaciones por sorteo
- [ ] (c) Historial de aciertos del análisis transparente
- [ ] (d) Exportar a CSV
- [ ] (e) Loterías de México (Melate, Revancha, Revanchita)
- [ ] (f) Combinaciones para las loterías de España en sugerencias.json
- [ ] (g) Enlace a hoy.html y premium.html desde el menú de la portada y sitemap
- [ ] (h) Mejorar textos de venta y SEO de cada vista
- [ ] (i) Alertas por Telegram para Premium
- [ ] (j) Panel admin: ver lista de espera (campo waitlist en users) y conversiones

## Reglas
- Todo gratis. No cambiar precios ni enlaces de Stripe. Nunca decir que una combinación aumenta la probabilidad de ganar. Aviso +18 siempre.

## Registro diario
- 2026-11-30: creado este archivo. Revisión sin errores; avisos de fotos 404 en anuncios DAZMOND, DAZ Premium Fit y Valmont (pendiente de revisar, ver img/).
