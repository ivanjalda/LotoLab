# Evolucion: sustituciones y motores nuevos

> Motor `evolucion` · LotoPulse · 2026-12-09
> Estado: **propuesta** (solo propuesta; no se publica ni se envia nada sin pasar por la revision y por el aviso de Telegram con «No publicar»).

Confianza de los datos: **baja** (aun hay pocas ejecuciones: no tomar decisiones definitivas)

## Candidatos a sustituir (10%% con menos utilidad)

- **datos_kpi** (30.0 pts, 2 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. Reemplazo sugerido: `datos_embudo_real` — Calcula el embudo visita-alta-premium cuando la analitica propia tenga datos.
- **datos_presupuesto_minutos** (30.0 pts, 2 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. Reemplazo sugerido: `datos_competencia_precios` — Compara la estructura de planes con los competidores publicos.
- **leg_enlaces_legales** (30.0 pts, 2 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. Reemplazo sugerido: `cumplimiento_cambios_normativa` — Vigila cambios en las normas oficiales que afectan al negocio.
- **leg_frases_prohibidas** (30.0 pts, 2 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. Reemplazo sugerido: `seo_titulos_arreglo` — Reescribe y aplica titulos demasiado largos o cortos pasando la puerta de calidad.
- **loto_botes_contenido** (30.0 pts, 2 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. Reemplazo sugerido: `seo_migas_schema` — Anade datos estructurados de migas de pan (BreadcrumbList) a las secciones con carpetas.
- **loto_no_prediccion** (30.0 pts, 2 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. Reemplazo sugerido: `seo_paginas_pais_ciudad` — Crea paginas de aterrizaje nuevas para huecos de busqueda con datos propios de la web.
- **soc_calidad_filtro** (30.0 pts, 2 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. Reemplazo sugerido: `calidad_velocidad_real` — Mide la velocidad real con PageSpeed (API gratuita) de las 10 paginas clave.
- **loto:base_loterias** (40.0 pts, 1 ejec.): utilidad baja frente al resto (40.0 puntos) → ajustar. Reemplazo sugerido: `cro_prueba_ab_real` — Reparte variantes de titular y mide cual consigue mas altas con la analitica propia.
- **loto:cal_ancho_completo** (40.0 pts, 1 ejec.): utilidad baja frente al resto (40.0 puntos) → ajustar. Reemplazo sugerido: `cro_popup_salida` — Propone un aviso de salida que ofrece el iman de captacion mas relevante a cada pagina.
- **loto:cal_aviso_azar** (40.0 pts, 1 ejec.): utilidad baja frente al resto (40.0 puntos) → ajustar. Reemplazo sugerido: `soc_mejor_hora` — Aprende el mejor dia y hora de publicacion con los datos de viralidad y ajusta el calendario.
- **loto:cal_enlaces_rotos** (40.0 pts, 1 ejec.): utilidad baja frente al resto (40.0 puntos) → ajustar. Reemplazo sugerido: `soc_reciclaje_contenido` — Reutiliza las piezas que mejor funcionaron cada 60 dias con un gancho nuevo.
- **loto:cal_h1_unico** (40.0 pts, 1 ejec.): utilidad baja frente al resto (40.0 puntos) → ajustar. Reemplazo sugerido: `soc_videos_cortos_guion_largo` — Convierte las guias mas leidas en guiones de video de 3-5 minutos.

## Motores nuevos para huecos

- el rol «calidad» tiene solo 1 motores → `calidad_contraste` (calidad): Comprueba el contraste de colores de texto y fondo en las paginas clave.
- el rol «captacion» tiene solo 2 motores → `captacion_directorios` (captacion): Lista de directorios gratuitos del sector con el estado de alta de cada uno.
- el rol «comunidad» tiene solo 2 motores → `com_respuestas_resenas` (comunidad): Redacta respuestas a resenas recibidas para aprobar.
- el rol «contenido» tiene solo 1 motores → `idiomas_nuevos` (contenido): Propone el siguiente idioma a anadir segun demanda de busquedas.
- idea con impacto en ventas aun sin cubrir → `mail_segmentos` (email): Propone segmentos de Brevo segun idioma, tema de interes y actividad.
- idea con impacto en ventas aun sin cubrir → `mail_pruebas_asunto` (email): Compara asuntos de correo y recomienda el que mas abre.
- idea con impacto en ventas aun sin cubrir → `captacion_colaboradores` (captacion): Busca cuentas y blogs pequenos del sector para proponer colaboraciones.
- idea con impacto en ventas aun sin cubrir → `contenido_actualizacion` (contenido): Reescribe las paginas mas antiguas con datos de este mes.

— Rueda, Aprendizaje y evolucion de LotoPulse
