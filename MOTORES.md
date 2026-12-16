# Motores de LotoPulse — equipo Bombo

Informa cada dia a **ALTAIR** (Direccion de Producto, Contenido y Portafolio) con `INFORME_AL_DIRECTOR.md`. Todo queda dentro de este negocio.

**Resumen:** 184 motores reales = 87 que ya existian + 49 de la ola 80 + 48 de la ola 150 (de los 97 nuevos, 75 impulsan ventas o captacion de clientes, 77%; de la ola 150: 40).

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

## Motores nuevos (97: ola 80 + ola 150)

| # | Motor | Ola | Rol | Que hace | Datos | Frecuencia | Ventas | Cambia la web | Estado |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `kw_huecos` | 80 | Cifra | Cruza las palabras clave semilla del negocio con la web y lista las paginas nuevas que faltan (huecos de busqueda). | sitio | diario | si | no (propuesta/estado) | operativo |
| 2 | `kw_briefs` | 80 | Bola | Redacta briefs completos (esquema, preguntas, enlaces internos) para las 5 paginas nuevas mas prometedoras. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 3 | `kw_preguntas` | 80 | Cifra | Genera preguntas largas de busqueda (tipo «como», «cuanto», «que pasa si») por cada tema fuerte de la web. | sitio | diario | si | no (propuesta/estado) | operativo |
| 4 | `cro_embudo_pasos` | 80 | Premio | Mide cuantos clics hay desde la portada hasta el alta/suscripcion (grafo real de enlaces). | sitio | diario | si | no (propuesta/estado) | operativo |
| 5 | `cro_autoridad_enlaces` | 80 | Premio | Calcula que paginas tienen mas autoridad interna (PageRank) y cuales no empujan al alta. | sitio | diario | si | no (propuesta/estado) | operativo |
| 6 | `cro_prueba_social` | 80 | Premio | Reune cifras reales de la propia web (paginas, secciones, idiomas) para usar como prueba de confianza sin inventar nada. | sitio | diario | si | no (propuesta/estado) | operativo |
| 7 | `cro_titulares` | 80 | Premio | Propone 3 variantes de titular y de boton para las 8 paginas mas importantes (pruebas A/B). | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 8 | `cro_faq_objeciones` | 80 | Premio | Redacta las objeciones tipicas de compra o registro y sus respuestas honestas, para la FAQ. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 9 | `cro_imanes` | 80 | Premio | Propone 5 imanes de captacion gratuitos (guias, listas, plantillas) a partir de los temas reales de la web. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 10 | `cro_estacional` | 80 | Premio | Calendario de los proximos 90 dias con fechas y temporadas que mueven la demanda del negocio. | sitio | diario | si | no (propuesta/estado) | operativo |
| 11 | `cro_paquetes` | 80 | Premio | Propone estructura de planes y paquetes (gratis, premium, anual) como propuesta. No toca precios ni pagos. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 12 | `soc_calendario` | 80 | Sorteo | Calendario de publicaciones de 30 dias (canal, idioma, gancho, formato, enlace con UTM) con las paginas reales mas fuertes. | sitio | diario | si | no (propuesta/estado) | operativo |
| 13 | `soc_calidad_filtro` | 80 | Control | Filtro de calidad de redes (redes_calidad.json): rechaza piezas con renders planos, recortes feos o sin logo. | sitio | diario | si | no (propuesta/estado) | operativo |
| 14 | `soc_pinterest` | 80 | Sorteo | Pines listos para revisar: titulo, descripcion con palabras clave, tablero y enlace con UTM por cada tema fuerte. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 15 | `soc_instagram` | 80 | Sorteo | Carruseles e ideas de reel para Instagram y Facebook con portada, laminas y texto de apoyo. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 16 | `soc_ganchos` | 80 | Sorteo | Banco de 40 ganchos de apertura probados (preguntas, cifras, errores, promesas honestas) con los temas reales. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 17 | `soc_hashtags` | 80 | Sorteo | Hashtags y palabras clave por tema, sacados de los textos reales de la web (sin hashtags prohibidos de la marca). | sitio | diario | si | no (propuesta/estado) | operativo |
| 18 | `soc_utm` | 80 | Azar | Hoja de enlaces con UTM para cada canal y tema, para medir de donde llegan las visitas. | sitio | diario | si | no (propuesta/estado) | operativo |
| 19 | `soc_telegram_posts` | 80 | Sorteo | Mensajes para el canal de Telegram del negocio: novedades reales de la semana con enlace. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 20 | `soc_prensa` | 80 | Boleto | Angulos de prensa con datos reales de la web y borrador de nota para medios y bloggers. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 21 | `soc_backlinks` | 80 | Boleto | Lista de objetivos de enlaces (directorios, blogs, universidades, medios) y borrador de mensaje de contacto. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 22 | `mail_bienvenida` | 80 | Resultado | Secuencia de bienvenida de 5 correos (borradores para Brevo) con la ayuda mas util de la web. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 23 | `mail_reactivacion` | 80 | Resultado | Correos para recuperar a suscriptores inactivos (win-back), 3 pasos, borradores para Brevo. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 24 | `mail_alta_abandonada` | 80 | Resultado | Correos para quien empezo el alta o miro Premium y no termino (recuperacion), borradores para Brevo. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 25 | `mail_asuntos` | 80 | Resultado | Banco de asuntos de correo (30) por tema real, con longitud adecuada y sin trucos engañosos. | sitio | diario | si | no (propuesta/estado) | operativo |
| 26 | `mail_boletin_semanal` | 80 | Resultado | Borrador del boletin semanal con las paginas nuevas o mas fuertes de la semana. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 27 | `com_resenas` | 80 | Apoyo | Mensajes para pedir resenas reales a usuarios satisfechos (borrador; nunca se compran ni se inventan). | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 28 | `com_nps` | 80 | Apoyo | Encuesta NPS de 3 preguntas para medir satisfaccion y detectar a quienes recomendarian la marca. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 29 | `loto_juego_responsable` | 80 | Bombo | Cada pagina con numeros de loteria debe llevar aviso de mayores de edad, no-prediccion y ayuda para el juego problematico. | sitio | diario |  | no (propuesta/estado) | operativo |
| 30 | `loto_no_prediccion` | 80 | Bombo | Vigila que ningun texto de la web, de las colas de redes ni de los borradores afirme que se predicen o garantizan numeros ganadores. | sitio | diario |  | no (propuesta/estado) | operativo |
| 31 | `loto_botes_contenido` | 80 | Bombo | Convierte los botes altos de Powerball/Mega Millions en ideas de contenido informativo (probabilidades reales, no predicciones). | sitio | diario | si | no (propuesta/estado) | operativo |
| 32 | `loto_loterias_sin_pagina` | 80 | Bombo | Detecta loterias que ya tienen datos propios pero aun no tienen pagina de estadisticas en la web (huecos de SEO). | sitio | diario | si | no (propuesta/estado) | operativo |
| 33 | `leg_avisos_pie` | 80 | Limite | Anade el aviso obligatorio de la marca (no es asesoria, juego responsable, seguridad...) a las paginas que lo necesitan. | sitio | diario |  | si (aditivo) | operativo |
| 34 | `leg_enlaces_legales` | 80 | Limite | Anade enlaces a privacidad y terminos al pie de las paginas que no los tienen (cumplimiento y confianza). | sitio | diario |  | si (aditivo) | operativo |
| 35 | `leg_frases_prohibidas` | 80 | Limite | Busca en toda la web y en las colas de redes promesas o frases que la marca nunca debe decir. | sitio | diario |  | no (propuesta/estado) | operativo |
| 36 | `web_correo_marca` | 80 | Limite | Decision del dueno: el contacto visible es el correo de la marca, nunca el personal. | sitio | diario |  | si (aditivo) | operativo |
| 37 | `seo_robots` | 80 | Cifra | Mantiene robots.txt: mapa del sitio declarado y carpetas internas fuera de buscadores. | sitio | diario |  | si (aditivo) | operativo |
| 38 | `seo_faq_schema` | 80 | Cifra | Convierte las preguntas visibles de cada pagina en datos estructurados FAQ (resultados enriquecidos). | sitio | diario | si | si (aditivo) | operativo |
| 39 | `seo_og` | 80 | Cifra | Completa las etiquetas Open Graph (titulo, descripcion, imagen) para que los enlaces compartidos luzcan bien. | sitio | diario | si | si (aditivo) | operativo |
| 40 | `seo_meta_descripcion` | 80 | Cifra | Anade meta description (desde el primer parrafo real) a las paginas que no tienen. | sitio | diario |  | si (aditivo) | operativo |
| 41 | `seo_indexnow` | 80 | Cifra | Avisa a Bing/Yandex (IndexNow) de las paginas nuevas o cambiadas por los motores. | IndexNow | diario | si | no (propuesta/estado) | operativo |
| 42 | `datos_kpi` | 80 | Azar | Recoge las cifras clave del negocio (altas, suscriptores, paginas, visitas) y su evolucion diaria. | sitio | diario | si | no (propuesta/estado) | operativo |
| 43 | `datos_ejecuciones` | 80 | Azar | Lee de GitHub las ultimas 30 ejecuciones de cada flujo y calcula fiabilidad y duracion. | API de GitHub | diario |  | no (propuesta/estado) | operativo |
| 44 | `datos_presupuesto_minutos` | 80 | Azar | Suma el tiempo diario de todos los flujos del repositorio y avisa si pasa del tope de 20 minutos al dia. | sitio | diario |  | no (propuesta/estado) | operativo |
| 45 | `datos_cambios_dia` | 80 | Azar | Compara la web con la de ayer: paginas nuevas, borradas y cambiadas (crecimiento real). | sitio | diario | si | no (propuesta/estado) | operativo |
| 46 | `datos_workflows_audit` | 80 | Azar | Audita los flujos de GitHub Actions: tiempo limite, concurrencia y permisos. | sitio | diario |  | no (propuesta/estado) | operativo |
| 47 | `aprendizaje` | 80 | Rueda | Puntua la utilidad de cada motor en sus ultimas 30 ejecuciones (fiabilidad, productividad, novedad, impacto) y ordena el ranking. | sitio | diario |  | no (propuesta/estado) | operativo |
| 48 | `evolucion` | 80 | Rueda | Propone sustituir el 10% de motores menos utiles y crear motores nuevos para los huecos detectados. Solo propone; no borra nada. | sitio | diario |  | no (propuesta/estado) | operativo |
| 49 | `informe_director` | 80 | Rueda | Escribe INFORME_AL_DIRECTOR.md: ventas y clientes nuevos, 5 acciones, cambios aplicados y lo que necesita el dueno. | sitio | diario |  | no (propuesta/estado) | operativo |
| 50 | `seo_titulos_arreglo` | 150 | Cifra | Acorta en vivo los titulos de mas de 70 caracteres quitando solo el sufijo repetido de la marca; lista el resto con una version corta propuesta. | sitio | diario | si | si (aditivo) | operativo |
| 51 | `seo_x_default` | 150 | Cifra | Anade en vivo hreflang x-default a las paginas con version en dos idiomas que no lo tienen (Google sabe cual mostrar a quien no es de ninguno de los dos). | sitio | diario |  | si (aditivo) | operativo |
| 52 | `seo_twitter_cards` | 150 | Cifra | Anade en vivo la tarjeta grande de X/Twitter a las paginas que ya tienen imagen Open Graph y no tienen tarjeta (vista previa al compartir el enlace). | sitio | diario | si | si (aditivo) | operativo |
| 53 | `seo_descripciones_arreglo` | 150 | Cifra | Revisa la longitud de las meta descripciones (120-160) y propone una version a partir del primer parrafo real; mejora el porcentaje de clics en Google. | sitio | semanal | si | no (propuesta/estado) | operativo |
| 54 | `seo_paginas_pais_ciudad` | 150 | Cifra | Crea borradores de paginas nuevas para los huecos de busqueda (HTML con el estilo de la marca, guias relacionadas y fuentes de la propia web); nunca se publican solos. | sitio | semanal | si | no (propuesta/estado) | operativo |
| 55 | `contenido_glosario` | 150 | Bola | Reune los terminos que se repiten en los encabezados de varias paginas y deja un borrador de glosario por idioma enlazando a cada guia (SEO de definiciones). | sitio | semanal | si | no (propuesta/estado) | operativo |
| 56 | `contenido_actualizacion` | 150 | Bola | Ordena las paginas por urgencia de renovar (antiguedad de su fecha de comprobacion x enlaces entrantes) y deja la cola de la semana con lo que hay que verificar. | sitio | diario | si | no (propuesta/estado) | operativo |
| 57 | `calidad_velocidad_real` | 150 | Control | Mide la velocidad real con PageSpeed Insights (API gratuita) de 3 paginas clave al dia en movil y guarda la tendencia. | PageSpeed Insights | diario |  | no (propuesta/estado) | operativo |
| 58 | `calidad_contraste` | 150 | Control | Calcula el contraste de los colores de texto sobre el fondo (variables CSS de cada tema, claro y oscuro) frente al minimo de accesibilidad 4.5:1 y avisa de los pares que no llegan. | sitio | diario |  | no (propuesta/estado) | operativo |
| 59 | `calidad_schema_valido` | 150 | Control | Comprueba que cada bloque de datos estructurados (JSON-LD) se lee como JSON valido y tiene @context y @type; un bloque roto hace perder los resultados enriquecidos. | sitio | diario |  | no (propuesta/estado) | operativo |
| 60 | `calidad_imagenes_dimensiones` | 150 | Control | Cuenta las imagenes sin ancho y alto declarados (provocan saltos de diseno al cargar) y las pagina con mas casos. | sitio | semanal |  | no (propuesta/estado) | operativo |
| 61 | `calidad_og_imagen` | 150 | Control | Comprueba que la imagen social (og:image) de cada pagina existe, es PNG/JPG y mide al menos 1200x630 (si es PNG); si no, el enlace compartido sale sin imagen o recortado. | sitio | semanal | si | no (propuesta/estado) | operativo |
| 62 | `cumplimiento_cambios_normativa` | 150 | Limite | Vigila cada dia 12 paginas oficiales citadas por la web (rotando): guarda una huella del texto y avisa si cambia de forma notable o si el enlace deja de existir; lista las guias afectadas. | paginas oficiales | diario | si | no (propuesta/estado) | operativo |
| 63 | `leg_afirmaciones_absolutas` | 150 | Limite | Busca afirmaciones absolutas o de resultado («100 % seguro», «sin riesgo», «el mejor», «siempre») en la web y las colas de redes, descartando las que van negadas; son las que mas problemas dan. | sitio | diario | si | no (propuesta/estado) | operativo |
| 64 | `leg_formularios_privacidad` | 150 | Limite | Comprueba que cada pagina que recoge un correo o datos (formulario o campo email) enlaza la politica de privacidad y, si hay casilla de consentimiento, que esta sin marcar de antemano. | sitio | diario |  | no (propuesta/estado) | operativo |
| 65 | `leg_privacidad_contenido` | 150 | Limite | Revisa que la politica de privacidad cubra los puntos habituales (quien responde, para que, derechos, conservacion, terceros, cookies, contacto, menores) y lista lo que falta. | sitio | diario |  | no (propuesta/estado) | operativo |
| 66 | `leg_terminos_cancelacion` | 150 | Limite | Revisa que los terminos digan lo que el cliente necesita antes de pagar (como cancelar, reembolsos, renovacion, cambios de precio, edad minima, ley aplicable) y lista lo que falta; da confianza y evita disputas. | sitio | diario | si | no (propuesta/estado) | operativo |
| 67 | `datos_embudo_real` | 150 | Azar | Calcula el embudo visita, clic en conversion, alta y plan de pago con la analitica propia (consentida) en cuanto tenga datos; mientras tanto indica exactamente que falta conectar. | sitio | diario | si | no (propuesta/estado) | operativo |
| 68 | `datos_competencia_precios` | 150 | Azar | Lee cada semana las paginas publicas de planes de los competidores (respetando robots.txt) y apunta sus precios y nombres de plan para compararlos con los propios; solo informacion. | webs publicas | semanal | si | no (propuesta/estado) | operativo |
| 69 | `cro_prueba_ab_real` | 150 | Premio | Define experimentos A/B listos para medir (titular y boton de las 5 paginas clave, con reparto estable y muestra minima) y lee el resultado cuando la analitica propia tenga datos. | sitio | semanal | si | no (propuesta/estado) | operativo |
| 70 | `cro_popup_salida` | 150 | Premio | Prepara un aviso de salida accesible (una vez por visita, se cierra con Esc, solo escritorio) que ofrece el recurso gratuito mas relevante de cada pagina; sin descuentos ni urgencia. Solo propuesta. | sitio | semanal | si | no (propuesta/estado) | operativo |
| 71 | `cro_checkout_friccion` | 150 | Premio | Puntua de 0 a 100 las paginas de alta y de Premium: pasos hasta pagar, campos pedidos, precio y cancelacion visibles, salidas por correo; solo lectura, no toca precios ni pagos. | sitio | diario | si | no (propuesta/estado) | operativo |
| 72 | `cro_confianza_bloque` | 150 | Premio | Calcula cifras de confianza verificables en el propio repositorio (paginas, idiomas, fuentes oficiales citadas, fecha de la ultima revision) y las deja en un bloque HTML sin superlativos. | sitio | diario | si | no (propuesta/estado) | operativo |
| 73 | `cro_pagina_gracias` | 150 | Premio | Comprueba que exista una pagina de confirmacion tras el alta y, si falta, deja el borrador por idioma con los siguientes pasos (3 guias utiles y compartir). | sitio | semanal | si | no (propuesta/estado) | operativo |
| 74 | `cro_captura_email_cobertura` | 150 | Premio | Lista las guias con contenido que no ofrecen ningun formulario ni enlace de suscripcion o aviso (cada visita sin captura es un contacto perdido) y propone donde ponerlo. | sitio | diario | si | no (propuesta/estado) | operativo |
| 75 | `captacion_directorios` | 150 | Boleto | Comprueba que sitio esta verificado en Search Console, Bing, Pinterest y Facebook (etiquetas de verificacion) y deja el estado de alta de cada directorio gratuito del sector. | sitio | semanal | si | no (propuesta/estado) | operativo |
| 76 | `captacion_digital_pr_datos` | 150 | Boleto | Convierte cifras reales y verificables de la web (rutas cubiertas, paginas, cambios oficiales detectados) en 3 angulos de nota de prensa o de dato para medios y bloggers. | sitio | semanal | si | no (propuesta/estado) | operativo |
| 77 | `captacion_colaboradores` | 150 | Boleto | Para cada tipo de colaborador del negocio genera busquedas para encontrarlos, criterios de calidad y el mensaje de propuesta (honesto, con intercambio claro); nunca se envia solo. | sitio | semanal | si | no (propuesta/estado) | operativo |
| 78 | `soc_mejor_hora` | 150 | Sorteo | Aprende el mejor dia y hora de publicacion de los datos de viralidad; mientras no haya datos usa una hipotesis razonada por zona horaria del publico y la deja como plan a medir 14 dias. | sitio | diario | si | no (propuesta/estado) | operativo |
| 79 | `soc_reciclaje_contenido` | 150 | Sorteo | Reutiliza cada 60 dias las piezas ya publicadas con un gancho nuevo (las colas de redes de la propia marca) y avisa de cuando habra la primera pieza elegible. | sitio | diario | si | no (propuesta/estado) | operativo |
| 80 | `mail_segmentos` | 150 | Resultado | Define los segmentos de Brevo (idioma, interes por tema, nuevos, activos, dormidos, Premium) con los atributos y filtros exactos para crearlos; solo propuesta. | sitio | semanal | si | no (propuesta/estado) | operativo |
| 81 | `mail_pruebas_asunto` | 150 | Resultado | Revisa los asuntos de correo (repetidos, largos, con palabras que activan el spam) y propone 3 variantes por asunto con un plan de prueba 20/20/60. | sitio | semanal | si | no (propuesta/estado) | operativo |
| 82 | `mail_baja_encuesta` | 150 | Resultado | Borrador de la encuesta de 3 preguntas al darse de baja y del correo de recuperacion a los 14 dias con novedades reales de la web. | sitio | semanal | si | no (propuesta/estado) | operativo |
| 83 | `com_respuestas_resenas` | 150 | Apoyo | Redacta respuestas tipo para resenas recibidas (positiva, neutra, queja, peticion de consejo que no se puede dar) en cada idioma, para aprobar; nunca se publican solas. | sitio | semanal | si | no (propuesta/estado) | operativo |
| 84 | `apr_ranking_ventas` | 150 | Rueda | Pone en un solo ranking los motores de ventas: cuantas acciones y hallazgos han producido en 14 dias y cuales llevan una semana sin aportar nada (candidatos a cambiar). | sitio | diario | si | no (propuesta/estado) | operativo |
| 85 | `cro_404_util` | 150 | Premio | Comprueba que exista una pagina 404 con enlaces utiles y, si falta, deja el borrador con las mejores paginas y el boton de conversion para no perder visitas. | sitio | semanal | si | no (propuesta/estado) | operativo |
| 86 | `loto_probabilidades_oficiales` | 150 | Bombo | Calcula la probabilidad exacta del premio mayor de cada loteria con las reglas guardadas en los datos y comprueba que cada pagina diga esa cifra; una probabilidad mal escrita es el error que mas dana la confianza. | sitio | diario | si | no (propuesta/estado) | operativo |
| 87 | `loto_ayuda_juego_enlaces` | 150 | Limite | Comprueba que las paginas con numeros enlazan ayuda para el juego problematico y que esos enlaces siguen vivos (si el enlace de ayuda se cae, el aviso de juego responsable pierde su funcion). | paginas de ayuda | diario |  | no (propuesta/estado) | operativo |
| 88 | `loto_lenguaje_urgencia` | 150 | Limite | Busca lenguaje de presion o de suerte («ahora o nunca», «tu dia de suerte», «cambia tu vida») en la web y en las colas de redes; en loterias el marketing debe ser sobrio y sin urgencia. | sitio | diario | si | no (propuesta/estado) | operativo |
| 89 | `loto_cola_aviso_18` | 150 | Limite | Antes de publicar, comprueba que cada pieza de las colas de redes lleve +18 y la frase de que es estadistica y no prediccion; lista las que no cumplen para que no salgan. | sitio | diario | si | no (propuesta/estado) | operativo |
| 90 | `loto_falacia_jugador_contenido` | 150 | Bola | Detecta paginas que muestran numeros calientes, frios o atrasados sin explicar que cada sorteo es independiente, y redacta el bloque explicativo; es la aclaracion que mas protege al lector y mas valor da a la web. | sitio | diario | si | no (propuesta/estado) | operativo |
| 91 | `loto_cobertura_idiomas_loteria` | 150 | Azar | Comprueba que cada loteria con datos tenga pagina en espanol y en ingles y que se enlacen entre si (hreflang): una de las dos versiones sin su pareja pierde el trafico del otro idioma. | sitio | diario | si | no (propuesta/estado) | operativo |
| 92 | `loto_calendario_sorteos` | 150 | Bola | Saca de las reglas de los datos los dias de sorteo de cada loteria y arma el calendario semanal de contenido informativo (resumen despues de cada sorteo); sin urgencia ni «bote» como gancho. | sitio | diario | si | no (propuesta/estado) | operativo |
| 93 | `loto_comprobador_cobertura` | 150 | Bola | Revisa que el comprobador de boletos cubra todas las loterias con datos (la busqueda «comprobar boleto de X» es una de las de mas intencion) y lista las que faltan con el esquema de pagina. | sitio | diario | si | no (propuesta/estado) | operativo |
| 94 | `loto_calculadora_probabilidad` | 150 | Boleto | Genera la calculadora gratuita de probabilidad real de cada loteria (combinaciones, probabilidad del premio mayor y probabilidad acumulada tras anos de juego): una herramienta educativa que blogs de matematicas y medios enlazan; propuesta. | sitio | semanal | si | no (propuesta/estado) | operativo |
| 95 | `seo_migas_schema` | 150 | Cifra | Anade en vivo datos estructurados de migas de pan (BreadcrumbList) a las paginas dentro de carpetas, con los nombres reales de sus secciones. | sitio | diario | si | si (aditivo) | operativo |
| 96 | `soc_videos_cortos_guion_largo` | 150 | Sorteo | Convierte las guias mas leidas en guiones de video de 3-5 minutos (gancho, un apartado por encabezado, fuentes en pantalla y cierre), con la IA gratuita si hay clave. | sitio + IA gratuita | semanal | si | no (propuesta/estado) | operativo |
| 97 | `idiomas_nuevos` | 150 | Bola | Propone el siguiente idioma a anadir segun los paises donde se juega cada loteria que la web ya cubre (p. ej. EuroMillions se juega en 9 paises); aviso previo de revisar las normas de publicidad de juego de cada pais. | sitio | semanal | si | no (propuesta/estado) | operativo |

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
| 54 | Botes candidatos a aviso por correo (retencion) | `scripts/motores_lib` | avisa de un hallazgo |
| 55 | Archivos de datos atrasados (recuperacion) | `scripts/motores_lib` | avisa de un hallazgo |
| 56 | Exito de las ultimas ejecuciones y revision (recuperacion) | `scripts/motores_lib` | operativo |
| 57 | Copia de seguridad por hash de data/*.json (recuperacion) | `scripts/motores_lib` | operativo |
| 58 | Estado de las fuentes de datos (recuperacion) | `scripts/motores_lib` | avisa de un hallazgo |
| 59 | Huecos abiertos frente a la competencia (clientes) | `scripts/motores_lib` | operativo |
| 60 | Salud de la cola de publicaciones en redes (retencion) | `scripts/motores_lib` | avisa de un hallazgo |
| 61 | Privacidad, terminos y correo de contacto coherentes (clientes) | `scripts/motores_lib` | operativo |
| 62 | Escaner de promesas prohibidas (textos y paginas) (contenidos) | `scripts/motores_lib` | avisa de un hallazgo |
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
