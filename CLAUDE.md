# CLAUDE.md — Uso de aplicativos · Auditoras (lives-uso-aplicativos)

Las reglas generales de trabajo están en el repo privado `lives-instrucciones` (CLAUDE.md). Este archivo solo describe esta herramienta.

## Qué hace
En el portal (app.lives.com.pe, Calidad Manufactura) la opción se llama **«Control de auditorías»**, y así sale también en el Administrador de usuarios (registro `BT25`, 17/12/2026).

`index.html` es un tablero de solo lectura: quién usa más los aplicativos de Calidad (ranking por auditor(a)). Es la hoja «Tablero» del Excel «Uso de aplicativos Auditoras.xlsx» (`AD\entregables\Uso_Herramientas`), pasada a pantalla en vivo (pedido de Christian, 16/12/2026).
- Cada registro guardado cuenta 1:
  - Escaneos y fotos: un envío de Captura de Auditorías.
  - Hojas de medidas: una medición de Fichas Técnicas.
  - Auditorías: aplicativo LIVES hasta el 09/11 más el aplicativo de Sistemas desde el 10/11. Desde el 12/11 incluyen también las auditorías de corte y los procesos (check list) del aplicativo de Sistemas «Ingreso de Auditorías Corte», en la misma columna y el mismo gráfico (decisión de Christian, 16/12/2026).
  - Solo cuenta el uso de un aplicativo (decisión de Christian, 16/12/2026). Corte antes del 12/11 (Calidad Textil · Corte, `ctex_corte_aud`) no cuenta: lo digitaba otra persona o vino de Excel. Las filas sin auditor del Excel de Sistemas son ese mismo historial y tampoco cuentan.
- Filtros: «Ver por» (Mes, Semana, Día, Todo), período (el más reciente primero) y tipo de registro, en tres grupos (pedido de Christian, 17/12/2026):
  - Escaneos y fotos: «Solo escaneos y fotos»; solo cuentan los envíos de Captura de Auditorías.
  - Hojas de medidas: «Solo medidas» (todas) o un tipo de medida; solo cuentan las hojas de medidas.
  - Auditorías: «Solo auditorías» (todas) o un tipo de auditoría; solo cuentan las auditorías. Los tipos sin ningún registro (ej. «Otro tipo») no salen en la lista.
- Tarjetas: registros en el período, personas que usaron, primer puesto.
- Gráfico de barras apiladas de los 15 primeros: verde para escaneos y fotos, azul para medidas, naranja para auditorías. Cada tramo lleva su valor y la barra su total.
- Tabla con el ranking completo. Puesto 1 = quien más registró; los empates comparten puesto y se ordenan por nombre.
- Botón «🔍 Detalle» en cada fila (pedido de Christian, 16/12/2026): ventanita con lo de esa persona en el período, por tipo. Medidas: Corte, Antes de vapor, Después de vapor, Prenda terminada. Auditorías: Costura (taller), Acabados final (interno), Acabados (taller), Artes, En proceso (taller-costura), En proceso (interno-costura), Corte · auditoría, Corte · proceso (check list).
- Excel LIVES: Resumen (tarjetas y ranking con el filtro puesto) y Detalle (una fila por persona y día del período, con una columna por cada tipo de medida y de auditoría).
- Desde el 04/06/2026. No entran los registros sin auditora.

## Base de datos (Supabase lives-datos)
- Puerta `uso_api('datos')`: devuelve una fila por persona y día (`f`, `p`, `fo`, `me`, `si`, medidas por tipo `mc`, `ma`, `md`, `mt` y auditorías por tipo `au_cos`, `au_afi`, `au_ata`, `au_art`, `au_epr`, `au_epi`, `au_cor`, `au_cpr`, `au_otr`), `sistemas_al` y `corte_al` (últimas fechas cargadas de Sistemas). La pantalla arma los períodos y el ranking.
- `uso_tipo_aud_` (registro `Ua04` agrega «En Proceso(Interno-costura)» de Sistemas, desde el 16/12/2026, como `au_epi`; antes caía en «Otro tipo»): da el mismo código de tipo a las auditorías del aplicativo LIVES (`tipo_proceso`) y de Sistemas (`proceso`, `registro`).
- Lee `fichas_mediciones`, `fotos_registros`, `auditorias` (EN VIVO, sin anuladas), `encajado_aud_sistemas`, `uso_corte_sis` y `cat_personal`.
- `uso_corte_sis` (registro `Ua02`): auditorías de corte y procesos del aplicativo de Sistemas, una fila por «Código». Tabla aparte a propósito: `encajado_aud_sistemas` la leen Avances de Packing, el visor por talla, Estatus del Cliente y Algodín, y sus códigos chocarían.
- El nombre completo de Sistemas se cruza con el nombre corto del catálogo que tenga más palabras en común.
- `uso_unir`: nombres sueltos que se unen a una persona (CARLA → CARLA LIZANO, confirmado por Christian el 15/12/2026; PAMELLA ESTEFANI CARLOS RODRIGUEZ → PAMELLA CARLOS, 16/12/2026). Solo se usa en este cálculo. Bartolomé Rimache (PER-0090, usuario brimache) sale con su nombre de Sistemas: Christian confirmó el 16/12/2026 que es el mismo «MANUEL RIMACHI» (PER-0112) del catálogo, que no tiene registros en los aplicativos.
- El registro 000000000001 del aplicativo de corte (12/11/2026, Mirian Amado) fue una prueba (Christian, 16/12/2026): queda en `uso_corte_sis` y `uso_api` no lo cuenta (registro `Ua03`).
- `uso_norm_`: normaliza los nombres (mayúsculas, sin tildes).
- Registro `Ua01`. Al crearla se comparó con la hoja «Datos» del Excel: la misma huella en las 1 249 filas hasta el 15/12/2026.
- Las auditorías de Sistemas (también las de corte) se ponen al día solo con «actualiza reportes». Lo demás es en vivo.

## Carga de auditorías de corte (con «actualiza reportes»)
Christian baja el Excel de Calidad Manufactura → «Ingreso de Auditorías Corte» (Desde 12/11/2026 hasta el día, Buscar, Descargar Excel) y lo deja en Descargas: `Auditoria_de_Corte_AC_002_25_y_AC_001_25_Filtro_Fecha_….xlsx`. Claude:
1. copia el Excel a `AD\datos\Calidad_Manufactura\Auditorias_Corte_Sistemas` (nunca a GitHub);
2. corre `carga/cargar_auditorias_corte.py "<ruta>" <salida.json>`, que solo lee y compara: se queda con las filas con Auditor, y se detiene si el reporte cambió de forma, si trae códigos repetidos o un tipo de registro nuevo;
3. carga desde su conexión con `select uso_corte_cargar('<filas>'::jsonb, '<archivo>')` (la función no se da a anon ni a authenticated). Para no enviar un texto muy largo, las filas pueden ir comprimidas: nombres y tipos por número, y la base las vuelve a escribir completas;
4. vuelve a correr el programa: debe salir todo «iguales». Lo que no viene en el archivo se mantiene; nada se borra.

## Botones
`UAP-VER` (ver la pantalla) y `UAP-XLS` (Descargar Excel), registro `BT22`; `UAP-DET` (Detalle), registro `BT24`. Nacieron apagados. Prendidos solo a Paola Vargas (`pvargas`) y Nilo Zevallos (`nzevallos`), registros `BT23` y `BT24`.

## Quién la usa
Calidad Manufactura (auditoras y su jefatura). El link lo pone Sistemas en el portal.
