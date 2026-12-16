# CLAUDE.md — Uso de aplicativos · Auditoras (lives-uso-aplicativos)

Las reglas generales de trabajo están en el repo privado `lives-instrucciones` (CLAUDE.md). Este archivo solo describe esta herramienta.

## Qué hace
`index.html` es un tablero de solo lectura: quién usa más los aplicativos de Calidad (ranking por auditor(a)). Es la hoja «Tablero» del Excel «Uso de aplicativos Auditoras.xlsx» (`AD\entregables\Uso_Herramientas`), pasada a pantalla en vivo (pedido de Christian, 16/12/2026).
- Cada registro guardado cuenta 1:
  - Escaneos y fotos: un envío de Captura de Auditorías.
  - Hojas de medidas: una medición de Fichas Técnicas.
  - Auditorías: aplicativo LIVES hasta el 09/11 más el aplicativo de Sistemas desde el 10/11.
- Filtros: «Ver por» (Mes, Semana, Día, Todo), período (el más reciente primero) y tipo de medida. Con un tipo de medida elegido solo cuentan las hojas de medidas de ese tipo; con «Solo medidas» todas las hojas de medidas.
- Tarjetas: registros en el período, personas que usaron, primer puesto.
- Gráfico de barras apiladas de los 15 primeros: verde para escaneos y fotos, azul para medidas, naranja para auditorías. Cada tramo lleva su valor y la barra su total.
- Tabla con el ranking completo. Puesto 1 = quien más registró; los empates comparten puesto y se ordenan por nombre.
- Excel LIVES: Resumen (tarjetas y ranking con el filtro puesto) y Detalle (una fila por persona y día del período).
- Desde el 04/06/2026. No entran los registros sin auditora.

## Base de datos (Supabase lives-datos)
- Puerta `uso_api('datos')`: devuelve una fila por persona y día (`f`, `p`, `fo`, `me`, `si`, y medidas por tipo `mc`, `ma`, `md`, `mt`) y `sistemas_al` (última fecha de auditorías de Sistemas). La pantalla arma los períodos y el ranking.
- Lee `fichas_mediciones`, `fotos_registros`, `auditorias` (EN VIVO, sin anuladas), `encajado_aud_sistemas` y `cat_personal`.
- El nombre completo de Sistemas se cruza con el nombre corto del catálogo que tenga más palabras en común.
- `uso_unir`: nombres sueltos que se unen a una persona (CARLA → CARLA LIZANO, confirmado por Christian el 15/12/2026). Solo se usa en este cálculo.
- `uso_norm_`: normaliza los nombres (mayúsculas, sin tildes).
- Registro `Ua01`. Al crearla se comparó con la hoja «Datos» del Excel: la misma huella en las 1 249 filas hasta el 15/12/2026.
- Las auditorías de Sistemas se ponen al día solo con «actualiza reportes». Lo demás es en vivo.

## Botones
`UAP-VER` (ver la pantalla) y `UAP-XLS` (Descargar Excel), registro `BT22`. Nacieron apagados.

## Quién la usa
Calidad Manufactura (auditoras y su jefatura). El link lo pone Sistemas en el portal.
