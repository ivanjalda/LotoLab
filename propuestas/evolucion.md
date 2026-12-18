# Evolucion: sustituciones y motores nuevos

> Motor `evolucion` · LotoPulse · 2026-12-18
> Estado: **propuesta** (solo propuesta; no se publica ni se envia nada sin pasar por la revision y por el aviso de Telegram con «No publicar»).

Confianza de los datos: **media**

## Candidatos a sustituir (10%% con menos utilidad)

- **calidad_og_imagen** (30.0 pts, 2 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **cro_checkout_friccion** (30.0 pts, 10 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **datos_embudo_real** (30.0 pts, 10 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **leg_afirmaciones_absolutas** (30.0 pts, 10 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **leg_enlaces_legales** (30.0 pts, 12 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **leg_formularios_privacidad** (30.0 pts, 10 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **leg_frases_prohibidas** (30.0 pts, 12 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **loto:base_loterias** (30.0 pts, 10 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **loto:cal_ancho_completo** (30.0 pts, 10 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **loto:cal_enlaces_rotos** (30.0 pts, 10 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **loto:cal_h1_unico** (30.0 pts, 10 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **loto:cal_i18n_paridad** (30.0 pts, 10 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **loto:cli_chat_faq** (30.0 pts, 10 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **loto:cli_chat_obligatorias** (30.0 pts, 10 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **loto:cli_cta_paginas** (30.0 pts, 10 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **loto:cli_embudo_clics** (30.0 pts, 10 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 
- **loto:con_calendario** (30.0 pts, 10 ejec.): casi nunca encuentra ni propone nada nuevo (productividad 0.0, novedad 0.0) → sustituir o bajar a semanal. 

## Motores nuevos para huecos

- «calidad_contraste» encuentra problemas casi todos los dias y nadie los corrige → `calidad_contraste_arreglo` (calidad): Aplica automaticamente la correccion segura del hallazgo de calidad_contraste y pasa la puerta de calidad.
- «loto_juego_responsable» encuentra problemas casi todos los dias y nadie los corrige → `loto_juego_responsable_arreglo` (negocio): Aplica automaticamente la correccion segura del hallazgo de loto_juego_responsable y pasa la puerta de calidad.
- «aprendizaje» encuentra problemas casi todos los dias y nadie los corrige → `aprendizaje_arreglo` (aprendizaje): Aplica automaticamente la correccion segura del hallazgo de aprendizaje y pasa la puerta de calidad.
- «leg_privacidad_contenido» encuentra problemas casi todos los dias y nadie los corrige → `leg_privacidad_contenido_arreglo` (cumplimiento): Aplica automaticamente la correccion segura del hallazgo de leg_privacidad_contenido y pasa la puerta de calidad.
- «evolucion» encuentra problemas casi todos los dias y nadie los corrige → `evolucion_arreglo` (aprendizaje): Aplica automaticamente la correccion segura del hallazgo de evolucion y pasa la puerta de calidad.
- «datos_workflows_audit» encuentra problemas casi todos los dias y nadie los corrige → `datos_workflows_audit_arreglo` (datos): Aplica automaticamente la correccion segura del hallazgo de datos_workflows_audit y pasa la puerta de calidad.

## Detalle sugerido por IA (groq; revisar)

**Reemplazos**  
- calidad_og_imagen → Fuente: *Open Images Dataset* (Google); Métrica: proporción de imágenes con etiquetas útiles ≥ 15 %; Riesgo: bajo‑moderado (posible falta de cobertura de dominios específicos).  
- cro_checkout_friccion → Fuente: *Google Analytics Demo Account*; Métrica: reducción del abandono de checkout ≥ 5 %; Riesgo: bajo (dependencia de datos de tráfico real).  
- datos_embudo_real → Fuente: *Kaggle – “E‑Commerce Funnel”*; Métrica: precisión de predicción de conversiones ≥ 70 %; Riesgo: moderado (sesgo de muestra).  
- leg_afirmaciones_absolutas → Fuente: *EU Public Legal Corpus* (EUR‑LEX); Métrica: % de afirmaciones marcadas correctamente ≥ 80 %; Riesgo: bajo (variabilidad de terminología).  
- leg_enlaces_legales → Fuente: *OpenLegalData* (repositorio de enlaces normativos); Métrica: cobertura de enlaces obligatorios ≥ 90 %; Riesgo: bajo‑moderado (cambios legislativos).  
- leg_formularios_privacidad → Fuente: *IAB Transparency & Consent Framework*; Métrica: cumplimiento de requisitos de privacidad ≥ 95 %; Riesgo: bajo (actualizaciones regulatorias).  
- leg_frases_prohibidas → Fuente: *Spanish Data Protection Authority (AEPD) guidelines*; Métrica: detección de frases prohibidas ≥ 85 %; Riesgo: bajo (evolución de vocabulario).  
- loto:base_loterias → Fuente: *Datos oficiales de Loterías y Apuestas del Estado* (open data); Métrica: integridad de catálogos ≥ 99 %; Riesgo: bajo (cambios en juegos ofrecidos).  

**Nuevos motores**  
- calidad_contraste_arreglo → Fuente: *Image Quality Assessment (IQA) Benchmark* (KADID‑10k); Métrica: tasa de corrección automática exitosa ≥ 80 %; Riesgo: moderado (posibles falsos positivos).  
- loto_juego_responsable_arreglo → Fuente: *Responsible Gambling Council* (recursos abiertos); Métrica: detección de contenido de juego responsable ≥ 90 %; Riesgo: bajo (sensibilidad a contextos locales).  
- aprendizaje_arreglo → Fuente: *UCI Machine Learning Repository* (datasets de clasificación); Métrica: mejora en precisión de detección de anomalías ≥ 10 % respecto al baseline; Riesgo: moderado (sobre‑ajuste).  
- leg_privacidad_contenido_arreglo → Fuente: *European Data Protection Board* (directrices públicas); Métrica: cumplimiento de privacidad de contenido ≥ 95 %; Riesgo: bajo‑moderado (cambios regulatorios).  
- evolucion_arreglo → Fuente: *GitHub – Awesome‑Machine‑Learning* (lista de modelos evolutivos); Métrica: reducción de errores de evolución ≥ 15 %; Riesgo: moderado (complejidad de integración).  
- datos_workflows_audit_arreglo → Fuente: *Apache Airflow Open Source Docs* (ejemplos de auditoría); Métrica: detección de fallos de workflow ≥ 85 %; Riesgo: bajo (dependencia de configuración correcta).  

---

**Aviso legal:** La información proporcionada es solo para mayores de edad. Si necesitas ayuda con el juego problemático, visita **jugarbien.es** (España) o llama al **1‑800‑GAMBLER** (EE. UU.). LotoPulse no garantiza resultados y cada sorteo es independiente; los datos y métricas son meramente informativos.

— Rueda, Aprendizaje y evolucion de LotoPulse
