# Evolucion: sustituciones y motores nuevos

> Motor `evolucion` · LotoPulse · 2026-12-14
> Estado: **propuesta** (solo propuesta; no se publica ni se envia nada sin pasar por la revision y por el aviso de Telegram con «No publicar»).

Confianza de los datos: **baja** (aun hay pocas ejecuciones: no tomar decisiones definitivas)

## Candidatos a sustituir (10%% con menos utilidad)

- **calidad_schema_valido** (30.0 pts, 5 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **cro_checkout_friccion** (30.0 pts, 5 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **cumplimiento_cambios_normativa** (30.0 pts, 5 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **datos_embudo_real** (30.0 pts, 5 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **leg_afirmaciones_absolutas** (30.0 pts, 5 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **leg_enlaces_legales** (30.0 pts, 7 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **leg_formularios_privacidad** (30.0 pts, 5 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **leg_frases_prohibidas** (30.0 pts, 7 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **loto:base_loterias** (30.0 pts, 6 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **loto:cal_ancho_completo** (30.0 pts, 6 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **loto:cal_enlaces_rotos** (30.0 pts, 6 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **loto:cal_h1_unico** (30.0 pts, 6 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **loto:cal_i18n_paridad** (30.0 pts, 6 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **loto:cli_chat_faq** (30.0 pts, 6 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **loto:cli_chat_obligatorias** (30.0 pts, 6 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **loto:cli_cta_paginas** (30.0 pts, 6 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **loto:cli_embudo_clics** (30.0 pts, 6 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 

## Motores nuevos para huecos

- «evolucion» encuentra problemas casi todos los dias y nadie los corrige → `evolucion_arreglo` (aprendizaje): Aplica automaticamente la correccion segura del hallazgo de evolucion y pasa la puerta de calidad.
- «datos_workflows_audit» encuentra problemas casi todos los dias y nadie los corrige → `datos_workflows_audit_arreglo` (datos): Aplica automaticamente la correccion segura del hallazgo de datos_workflows_audit y pasa la puerta de calidad.
- «leg_privacidad_contenido» encuentra problemas casi todos los dias y nadie los corrige → `leg_privacidad_contenido_arreglo` (cumplimiento): Aplica automaticamente la correccion segura del hallazgo de leg_privacidad_contenido y pasa la puerta de calidad.
- «loto_juego_responsable» encuentra problemas casi todos los dias y nadie los corrige → `loto_juego_responsable_arreglo` (negocio): Aplica automaticamente la correccion segura del hallazgo de loto_juego_responsable y pasa la puerta de calidad.
- «calidad_contraste» encuentra problemas casi todos los dias y nadie los corrige → `calidad_contraste_arreglo` (calidad): Aplica automaticamente la correccion segura del hallazgo de calidad_contraste y pasa la puerta de calidad.
- «aprendizaje» encuentra problemas casi todos los dias y nadie los corrige → `aprendizaje_arreglo` (aprendizaje): Aplica automaticamente la correccion segura del hallazgo de aprendizaje y pasa la puerta de calidad.

— Rueda, Aprendizaje y evolucion de LotoPulse
