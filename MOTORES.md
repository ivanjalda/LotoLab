# Motores de LotoPulse — equipo Bombo

Informa cada dia a **ALTAIR** (Direccion de Producto, Contenido y Portafolio) con `INFORME_AL_DIRECTOR.md`. Todo queda dentro de este negocio.

**Resumen:** 136 motores reales = 87 que ya existian + 49 nuevos (de ellos 35 impulsan ventas o captacion de clientes, 71%).

Todos los motores nuevos corren en una sola vuelta diaria (`motores/ejecutar.py`, flujo `motores80.yml`), en paralelo y con tope de tiempo. Los que usan IA gratuita (Gemini, Groq, OpenRouter, Cloudflare) se reparten por dias de la semana y, sin claves, usan plantillas propias con datos reales de la web. Los cambios en la web solo son aditivos y pasan una puerta de calidad que revierte lo que falle; precios, pagos, correos a clientes y publicaciones en redes solo son propuestas.

## Equipo

| Rol | Responsable | Que hace |
|---|---|---|
| seo | **Cifra** (Jefe de SEO) | SEO y visibilidad |
| contenido | **Bola** (Editor de estadisticas) | Contenido y producto |
| conversion | **Premio** (Jefe de conversion) | Conversion y ventas |
| captacion | **Boleto** (Captacion y alianzas) | Captacion y alianzas |
| social | **Sorteo** (Redes sociales) | Redes sociales |
| email | **Resultado** (Email y retencion) | Correo y retencion |
| calidad | **Control** (Calidad tecnica) | Calidad tecnica |
| datos | **Azar** (Datos y fiabilidad) | Datos y fiabilidad |
| cumplimiento | **Limite** (Juego responsable y legal) | Cumplimiento y legal |
| comunidad | **Apoyo** (Atencion al jugador) | Atencion y comunidad |
| aprendizaje | **Rueda** (Aprendizaje y evolucion) | Aprendizaje y evolucion |
| negocio | **Bombo** (Especialista en loterias) | Especialidad del negocio |

## Motores nuevos (49)

| # | Motor | Rol | Que hace | Datos | Frecuencia | Ventas | Cambia la web | Estado |
|---|---|---|---|---|---|---|---|---|
| 1 | `kw_huecos` | Cifra | Cruza las palabras clave semilla del negocio con la web y lista las paginas nuevas que faltan (huecos de busqueda). | sitio | diario | si | no (propuesta/estado) | operativo |
| 2 | `kw_briefs` | Bola | Redacta briefs completos (esquema, preguntas, enlaces internos) para las 5 paginas nuevas mas prometedoras. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 3 | `kw_preguntas` | Cifra | Genera preguntas largas de busqueda (tipo «como», «cuanto», «que pasa si») por cada tema fuerte de la web. | sitio | diario | si | no (propuesta/estado) | operativo |
| 4 | `cro_embudo_pasos` | Premio | Mide cuantos clics hay desde la portada hasta el alta/suscripcion (grafo real de enlaces). | sitio | diario | si | no (propuesta/estado) | operativo |
| 5 | `cro_autoridad_enlaces` | Premio | Calcula que paginas tienen mas autoridad interna (PageRank) y cuales no empujan al alta. | sitio | diario | si | no (propuesta/estado) | operativo |
| 6 | `cro_prueba_social` | Premio | Reune cifras reales de la propia web (paginas, secciones, idiomas) para usar como prueba de confianza sin inventar nada. | sitio | diario | si | no (propuesta/estado) | operativo |
| 7 | `cro_titulares` | Premio | Propone 3 variantes de titular y de boton para las 8 paginas mas importantes (pruebas A/B). | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 8 | `cro_faq_objeciones` | Premio | Redacta las objeciones tipicas de compra o registro y sus respuestas honestas, para la FAQ. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 9 | `cro_imanes` | Premio | Propone 5 imanes de captacion gratuitos (guias, listas, plantillas) a partir de los temas reales de la web. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 10 | `cro_estacional` | Premio | Calendario de los proximos 90 dias con fechas y temporadas que mueven la demanda del negocio. | sitio | diario | si | no (propuesta/estado) | operativo |
| 11 | `cro_paquetes` | Premio | Propone estructura de planes y paquetes (gratis, premium, anual) como propuesta. No toca precios ni pagos. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 12 | `soc_calendario` | Sorteo | Calendario de publicaciones de 30 dias (canal, idioma, gancho, formato, enlace con UTM) con las paginas reales mas fuertes. | sitio | diario | si | no (propuesta/estado) | operativo |
| 13 | `soc_calidad_filtro` | Control | Filtro de calidad de redes (redes_calidad.json): rechaza piezas con renders planos, recortes feos o sin logo. | sitio | diario | si | no (propuesta/estado) | operativo |
| 14 | `soc_pinterest` | Sorteo | Pines listos para revisar: titulo, descripcion con palabras clave, tablero y enlace con UTM por cada tema fuerte. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 15 | `soc_instagram` | Sorteo | Carruseles e ideas de reel para Instagram y Facebook con portada, laminas y texto de apoyo. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 16 | `soc_ganchos` | Sorteo | Banco de 40 ganchos de apertura probados (preguntas, cifras, errores, promesas honestas) con los temas reales. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 17 | `soc_hashtags` | Sorteo | Hashtags y palabras clave por tema, sacados de los textos reales de la web (sin hashtags prohibidos de la marca). | sitio | diario | si | no (propuesta/estado) | operativo |
| 18 | `soc_utm` | Azar | Hoja de enlaces con UTM para cada canal y tema, para medir de donde llegan las visitas. | sitio | diario | si | no (propuesta/estado) | operativo |
| 19 | `soc_telegram_posts` | Sorteo | Mensajes para el canal de Telegram del negocio: novedades reales de la semana con enlace. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 20 | `soc_prensa` | Boleto | Angulos de prensa con datos reales de la web y borrador de nota para medios y bloggers. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 21 | `soc_backlinks` | Boleto | Lista de objetivos de enlaces (directorios, blogs, universidades, medios) y borrador de mensaje de contacto. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 22 | `mail_bienvenida` | Resultado | Secuencia de bienvenida de 5 correos (borradores para Brevo) con la ayuda mas util de la web. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 23 | `mail_reactivacion` | Resultado | Correos para recuperar a suscriptores inactivos (win-back), 3 pasos, borradores para Brevo. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 24 | `mail_alta_abandonada` | Resultado | Correos para quien empezo el alta o miro Premium y no termino (recuperacion), borradores para Brevo. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 25 | `mail_asuntos` | Resultado | Banco de asuntos de correo (30) por tema real, con longitud adecuada y sin trucos engañosos. | sitio | diario | si | no (propuesta/estado) | operativo |
| 26 | `mail_boletin_semanal` | Resultado | Borrador del boletin semanal con las paginas nuevas o mas fuertes de la semana. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 27 | `com_resenas` | Apoyo | Mensajes para pedir resenas reales a usuarios satisfechos (borrador; nunca se compran ni se inventan). | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 28 | `com_nps` | Apoyo | Encuesta NPS de 3 preguntas para medir satisfaccion y detectar a quienes recomendarian la marca. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 29 | `loto_juego_responsable` | Bombo | Cada pagina con numeros de loteria debe llevar aviso de mayores de edad, no-prediccion y ayuda para el juego problematico. | sitio | diario |  | no (propuesta/estado) | operativo |
| 30 | `loto_no_prediccion` | Bombo | Vigila que ningun texto de la web, de las colas de redes ni de los borradores afirme que se predicen o garantizan numeros ganadores. | sitio | diario |  | no (propuesta/estado) | operativo |
| 31 | `loto_botes_contenido` | Bombo | Convierte los botes altos de Powerball/Mega Millions en ideas de contenido informativo (probabilidades reales, no predicciones). | sitio | diario | si | no (propuesta/estado) | operativo |
| 32 | `loto_loterias_sin_pagina` | Bombo | Detecta loterias que ya tienen datos propios pero aun no tienen pagina de estadisticas en la web (huecos de SEO). | sitio | diario | si | no (propuesta/estado) | operativo |
| 33 | `leg_avisos_pie` | Limite | Anade el aviso obligatorio de la marca (no es asesoria, juego responsable, seguridad...) a las paginas que lo necesitan. | sitio | diario |  | si (aditivo) | operativo |
| 34 | `leg_enlaces_legales` | Limite | Anade enlaces a privacidad y terminos al pie de las paginas que no los tienen (cumplimiento y confianza). | sitio | diario |  | si (aditivo) | operativo |
| 35 | `leg_frases_prohibidas` | Limite | Busca en toda la web y en las colas de redes promesas o frases que la marca nunca debe decir. | sitio | diario |  | no (propuesta/estado) | operativo |
| 36 | `web_correo_marca` | Limite | Decision del dueno: el contacto visible es el correo de la marca, nunca el personal. | sitio | diario |  | si (aditivo) | operativo |
| 37 | `seo_robots` | Cifra | Mantiene robots.txt: mapa del sitio declarado y carpetas internas fuera de buscadores. | sitio | diario |  | si (aditivo) | operativo |
| 38 | `seo_faq_schema` | Cifra | Convierte las preguntas visibles de cada pagina en datos estructurados FAQ (resultados enriquecidos). | sitio | diario | si | si (aditivo) | operativo |
| 39 | `seo_og` | Cifra | Completa las etiquetas Open Graph (titulo, descripcion, imagen) para que los enlaces compartidos luzcan bien. | sitio | diario | si | si (aditivo) | operativo |
| 40 | `seo_meta_descripcion` | Cifra | Anade meta description (desde el primer parrafo real) a las paginas que no tienen. | sitio | diario |  | si (aditivo) | operativo |
| 41 | `seo_indexnow` | Cifra | Avisa a Bing/Yandex (IndexNow) de las paginas nuevas o cambiadas por los motores. | IndexNow | diario | si | no (propuesta/estado) | operativo |
| 42 | `datos_kpi` | Azar | Recoge las cifras clave del negocio (altas, suscriptores, paginas, visitas) y su evolucion diaria. | sitio | diario | si | no (propuesta/estado) | operativo |
| 43 | `datos_ejecuciones` | Azar | Lee de GitHub las ultimas 30 ejecuciones de cada flujo y calcula fiabilidad y duracion. | API de GitHub | diario |  | no (propuesta/estado) | operativo |
| 44 | `datos_presupuesto_minutos` | Azar | Suma el tiempo diario de todos los flujos del repositorio y avisa si pasa del tope de 20 minutos al dia. | sitio | diario |  | no (propuesta/estado) | operativo |
| 45 | `datos_cambios_dia` | Azar | Compara la web con la de ayer: paginas nuevas, borradas y cambiadas (crecimiento real). | sitio | diario | si | no (propuesta/estado) | operativo |
| 46 | `datos_workflows_audit` | Azar | Audita los flujos de GitHub Actions: tiempo limite, concurrencia y permisos. | sitio | diario |  | no (propuesta/estado) | operativo |
| 47 | `aprendizaje` | Rueda | Puntua la utilidad de cada motor en sus ultimas 30 ejecuciones (fiabilidad, productividad, novedad, impacto) y ordena el ranking. | sitio | diario |  | no (propuesta/estado) | operativo |
| 48 | `evolucion` | Rueda | Propone sustituir el 10% de motores menos utiles y crear motores nuevos para los huecos detectados. Solo propone; no borra nada. | sitio | diario |  | no (propuesta/estado) | operativo |
| 49 | `informe_director` | Rueda | Escribe INFORME_AL_DIRECTOR.md: ventas y clientes nuevos, 5 acciones, cambios aplicados y lo que necesita el dueno. | sitio | diario |  | no (propuesta/estado) | operativo |

## Motores que ya existian (87)

| # | Motor | Archivo | Estado |
|---|---|---|---|
| 1 | Datos de EE. UU. (Powerball, Mega Millions, Millionaire) | `scripts/loteria_engine.py` | operativo |
| 2 | Datos de Espana (6 loterias) | `scripts/espana.py` | operativo |
| 3 | Botes y ganadores del bote | `scripts/botes.py` | operativo |
| 4 | Numeros de hoy + aviso a buscadores | `scripts/hoy.py` | operativo |
| 5 | Paginas SEO por loteria | `scripts/seo.py` | operativo |
| 6 | Mejora diaria | `scripts/mejora.py` | operativo |
| 7 | Mantenimiento | `scripts/mantenimiento.py` | operativo |
| 8 | Competencia | `scripts/competencia.py` | operativo |
| 9 | Resumen semanal a Telegram | `scripts/prediccion_semanal.py` | operativo (analisis de la propia web, no de loterias) |
| 10 | Combinaciones Premium | `scripts/premium_combos.py` | operativo |
| 11 | Sugerencias e historial de aciertos | `scripts/sugerencias.py` | operativo |
| 12 | Suscriptores | `scripts/suscriptores.py` | en seco hasta tener almacen |
| 13 | Viralidad | `scripts/viralidad.py` | en seco hasta tener token de Meta |
| 14 | Publicacion en redes con veto de 2 h | `scripts/publicar_redes.py` | en seco hasta tener token |
| 15 | Prueba de fuentes oficiales | `scripts/probar_fuentes.py` | operativo |
| 16 | Director: informa a YARVIS | `yarvis/director.py` | operativo |
| 17 | Loterias con datos cargados (investigacion) | `scripts/motores_lib` | operativo |
| 18 | Chi-cuadrado de uniformidad por loteria (investigacion) | `scripts/motores_lib` | operativo |
| 19 | Deriva de frecuencias: 100 ultimos vs previos (investigacion) | `scripts/motores_lib` | operativo |
| 20 | Racha maxima de ausencia por numero (investigacion) | `scripts/motores_lib` | operativo |
| 21 | Numeros repetidos del sorteo anterior (investigacion) | `scripts/motores_lib` | operativo |
| 22 | Pares/impares y bajos/altos frente a lo esperado (investigacion) | `scripts/motores_lib` | operativo |
| 23 | Suma de la combinacion frente a la normal esperada (investigacion) | `scripts/motores_lib` | operativo |
| 24 | Sorteos con numeros consecutivos frente a lo esperado (investigacion) | `scripts/motores_lib` | operativo |
| 25 | Concentracion por terminaciones (investigacion) | `scripts/motores_lib` | operativo |
| 26 | Pareja con mayor desviacion sobre lo esperado (investigacion) | `scripts/motores_lib` | operativo |
| 27 | Evolucion del bote (investigacion) | `scripts/motores_lib` | operativo |
| 28 | Edad de los datos (investigacion) | `scripts/motores_lib` | operativo |
| 29 | Cobertura de sorteos: huecos de fechas (investigacion) | `scripts/motores_lib` | operativo |
| 30 | Autocomprobacion de probabilidades exactas (prediccion) | `scripts/motores_lib` | operativo |
| 31 | Calidad de datos: rangos y duplicados (investigacion) | `scripts/motores_lib` | operativo |
| 32 | Cobertura del sitemap.xml (buscadores) | `scripts/motores_lib` | operativo |
| 33 | robots.txt valido y con sitemap (buscadores) | `scripts/motores_lib` | operativo |
| 34 | Reciprocidad hreflang ES/EN (buscadores) | `scripts/motores_lib` | operativo |
| 35 | Longitud de title y description (buscadores) | `scripts/motores_lib` | avisa de un hallazgo |
| 36 | Titulos y descripciones duplicados (buscadores) | `scripts/motores_lib` | operativo |
| 37 | Canonical presente y coherente (buscadores) | `scripts/motores_lib` | operativo |
| 38 | JSON-LD parseable (buscadores) | `scripts/motores_lib` | operativo |
| 39 | og:image presente y con archivo (buscadores) | `scripts/motores_lib` | operativo |
| 40 | Enlaces internos rotos (calidad) | `scripts/motores_lib` | operativo |
| 41 | Un solo h1 por pagina (calidad) | `scripts/motores_lib` | operativo |
| 42 | Contenido fino por pagina (calidad) | `scripts/motores_lib` | avisa de un hallazgo |
| 43 | Paridad de claves ES/EN en index (calidad) | `scripts/motores_lib` | operativo |
| 44 | Aviso +18 y azar en paginas de loteria (calidad) | `scripts/motores_lib` | operativo |
| 45 | Ancho completo sin max-width (calidad) | `scripts/motores_lib` | operativo |
| 46 | Secretos en el repositorio (seguridad) | `scripts/motores_lib` | operativo |
| 47 | Enlaces externos noopener y https (seguridad) | `scripts/motores_lib` | operativo |
| 48 | Precio de Premium igual en todas las paginas (precios) | `scripts/motores_lib` | operativo |
| 49 | Paginas de contenido con enlace a cuenta o Premium (clientes) | `scripts/motores_lib` | operativo |
| 50 | Clics de la portada al alta (clientes) | `scripts/motores_lib` | operativo |
| 51 | Cobertura y paridad ES/EN de las FAQ del chat (clientes) | `scripts/motores_lib` | operativo |
| 52 | Preguntas obligatorias presentes en el chat (clientes) | `scripts/motores_lib` | operativo |
| 53 | Enlace de pago de Premium configurado (precios) | `scripts/motores_lib` | avisa de un hallazgo |
| 54 | Botes candidatos a aviso por correo (retencion) | `scripts/motores_lib` | operativo |
| 55 | Archivos de datos atrasados (recuperacion) | `scripts/motores_lib` | operativo |
| 56 | Exito de las ultimas ejecuciones y revision (recuperacion) | `scripts/motores_lib` | operativo |
| 57 | Copia de seguridad por hash de data/*.json (recuperacion) | `scripts/motores_lib` | operativo |
| 58 | Estado de las fuentes de datos (recuperacion) | `scripts/motores_lib` | operativo |
| 59 | Huecos abiertos frente a la competencia (clientes) | `scripts/motores_lib` | operativo |
| 60 | Salud de la cola de publicaciones en redes (retencion) | `scripts/motores_lib` | avisa de un hallazgo |
| 61 | Privacidad, terminos y correo de contacto coherentes (clientes) | `scripts/motores_lib` | avisa de un hallazgo |
| 62 | Escaner de promesas prohibidas (textos y paginas) (contenidos) | `scripts/motores_lib` | operativo |
| 63 | Aviso +18 y no-prediccion en cada publicacion (redes) | `scripts/motores_lib` | operativo |
| 64 | Longitud frente a limites de cada red (redes) | `scripts/motores_lib` | avisa de un hallazgo |
| 65 | Hashtags por publicacion e idioma (redes) | `scripts/motores_lib` | operativo |
| 66 | Calendario de contenidos a 7 dias (contenidos) | `scripts/motores_lib` | operativo |
| 67 | Frescura de noticias (48 h) (contenidos) | `scripts/motores_lib` | operativo |
| 68 | Borrador del correo diario (contenidos) | `scripts/motores_lib` | operativo |
| 69 | Coherencia de numeros con los datos (redes) | `scripts/motores_lib` | operativo |
| 70 | Proporcion ES/EN en publicaciones (redes) | `scripts/motores_lib` | operativo |
| 71 | Duplicados de texto en publicaciones (redes) | `scripts/motores_lib` | operativo |
| 72 | Texto, enlace e imagen por publicacion (redes) | `scripts/motores_lib` | operativo |
| 73 | Estado de la cola de redes (redes) | `scripts/motores_lib` | avisa de un hallazgo |
| 74 | Enlaces con dominio correcto (redes) | `scripts/motores_lib` | operativo |
| 75 | Legibilidad: longitud media de frase (contenidos) | `scripts/motores_lib` | operativo |
| 76 | Numeros fuera de 2 sigma en 20, 50 y 200 sorteos (investigacion) | `scripts/motores_lib` | operativo |
| 77 | Dias entre registros con bote en subida (investigacion) | `scripts/motores_lib` | operativo |
| 78 | Probabilidad de acertar al menos un numero (1, 2 y k) (prediccion) | `scripts/motores_lib` | operativo |
| 79 | Probabilidad de 2 o mas premios menores en 10 boletos (prediccion) | `scripts/motores_lib` | operativo |
| 80 | Coste de 1, 10 y 100 boletos con probabilidad de premio mayor (prediccion) | `scripts/motores_lib` | operativo |
| 81 | Boletos para 50% de probabilidad de premio mayor (prediccion) | `scripts/motores_lib` | operativo |
| 82 | Persistencia: frecuencias de la mitad antigua frente a la nueva (investigacion) | `scripts/motores_lib` | operativo |
| 83 | Combinaciones Premium: rango, tamano y sin duplicados (investigacion) | `scripts/motores_lib` | operativo |
| 84 | Combinaciones Premium frente a la suma aleatoria (investigacion) | `scripts/motores_lib` | operativo |
| 85 | Dias de la semana de los sorteos y cobertura de dias oficiales (investigacion) | `scripts/motores_lib` | operativo |
| 86 | Tamano del historico y edad de cada loteria (investigacion) | `scripts/motores_lib` | operativo |
| 87 | Mayor serie de sorteos sin ganador de bote (investigacion) | `scripts/motores_lib` | operativo |

## Autoaprendizaje

`aprendizaje` puntua cada motor con sus ultimas 30 ejecuciones y `evolucion` propone sustituir el 10% menos util y crear motores para los huecos. Resultados en `estado/aprendizaje.json`, `estado/evolucion.json` y `propuestas/`. Nunca borra nada solo.
