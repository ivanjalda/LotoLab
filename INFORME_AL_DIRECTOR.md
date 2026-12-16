# Informe diario al Director — LotoPulse

**Fecha:** 2026-12-16 · **De:** equipo Bombo · **Para:** ALTAIR (Direccion de Producto, Contenido y Portafolio) → SIRIUS (CEO) → dueno
**Motores:** 184 reales (87 existentes + 49 de la ola 80 + 48 de la ola 150; 75 de los nuevos son de ventas) · detalle en `MOTORES.md`

## 1. Ventas y clientes nuevos
- noticias ultimo dia: **404** (+30 vs ayer)
- loterias con numeros: **3**
- motores existentes ok: **62** (-1 vs ayer)
- paginas publicadas: **32** (+3 vs ayer)
- Premium: producto creado en Stripe (3 USD/mes) pero sin enlace de pago activo; nadie puede pagar todavia. Solo tu puedes aprobarlo.

## 2. Cinco acciones principales para ALTAIR
1. Poner captura de contactos en 20 guias largas _(motor cro_captura_email_cobertura)_
2. Preparar contenido para Despues de Navidad: nuevos objetivos de ano (2026-12-26) _(motor cro_estacional)_
3. Crear pagina para «estadisticas primitiva» _(motor kw_huecos)_
4. Completar los terminos de uso: falta Renovacion automatica o no _(motor leg_terminos_cancelacion)_
5. Crear comprobador para: es_primitiva, es_bonoloto, es_euromillones _(motor loto_comprobador_cobertura)_

## 3. Aplicado hoy en la web (solo cambios seguros que pasaron la puerta de calidad)
- Archivos cambiados: **2**; revertidos por la puerta de calidad: **0**
  - leg_avisos_pie: 1
  - seo_migas_schema: 1
  - seo_titulos_arreglo: 1
- Precios, pagos, Stripe, descuentos, correos a clientes y publicaciones en redes: **no se tocan**; solo propuestas.

## 4. Propuestas y borradores pendientes de revision (57)
Estan en `propuestas/`: apr_ranking_ventas, aprendizaje, calidad_contraste, calidad_imagenes_dimensiones, captacion_colaboradores, captacion_digital_pr_datos, captacion_directorios, com_nps, com_resenas, com_respuestas_resenas, cro_captura_email_cobertura, cro_checkout_friccion, cro_confianza_bloque, cro_estacional, cro_faq_objeciones, cro_imanes, cro_paquetes, cro_popup_salida, cro_prueba_ab_real, cro_prueba_social, cro_titulares, datos_competencia_precios, evolucion, idiomas_nuevos, kw_briefs ...
Todo lo que redacte una IA de respaldo lo revisa Claude antes de publicarse.

## 5. Necesita al dueno
- Crear/aprobar el enlace de pago de Premium (hoy nadie puede pagar).
- Revisar las normas de Meta, TikTok y Pinterest sobre contenido de loterias/juego antes de activar publicaciones; los motores solo proponen.
- Anadir al menos una clave de IA gratuita como secreto del repositorio (GEMINI_API_KEY, GROQ_API_KEY u OPENROUTER_API_KEY): hasta entonces los borradores usan plantillas propias.
- Crear una clave gratuita de PageSpeed (Google Cloud, API «PageSpeed Insights») y guardarla como secreto PSI_API_KEY: sin ella Google rechaza las mediciones de velocidad (error 429).

## 6. Salud de los motores
- Ejecutados hoy: **62**, con fallo: **0**
- Tiempo total: 7 s · IA usada: ninguna (plantillas propias)
- Aprendizaje: 165 motores puntuados, confianza media; menos utiles: calidad_og_imagen, cro_checkout_friccion, cumplimiento_cambios_normativa, datos_embudo_real, leg_afirmaciones_absolutas, leg_enlaces_legales

— Bombo, equipo de LotoPulse · reporta a ALTAIR
