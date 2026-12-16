# -*- coding: utf-8 -*-
r"""Carga de las auditorias de corte del aplicativo de Sistemas para «Uso de aplicativos · Auditoras»
(parte de «actualiza reportes», decision de Christian del 16/12/2026).

Uso (solo en la PC, lo corre Claude):
    python cargar_auditorias_corte.py "<Descargas>/Auditoria_de_Corte_AC_002_25_y_AC_001_25_....xlsx" [salida.json]

Que hace:
  1. Lee la hoja «Detalle» del Excel que baja Christian de Calidad Manufactura -> «Ingreso de Auditorias Corte»
     (boton Descargar Excel). Busca la hoja por sus columnas, no por su nombre. Solo filas visibles.
  2. Se queda con las filas que traen Auditor: es el uso real del aplicativo (desde el 12/11/2026). Las filas sin
     auditor son el historial que Sistemas paso desde la base anterior y NO cuentan como uso del aplicativo.
  3. Compara contra la tabla `uso_corte_sis` (solo lee) y dice cuantas son nuevas, cuantas cambian y cuantas
     estan iguales. Lo que no viene en el archivo se MANTIENE: nunca se borra nada.
  4. Deja las filas nuevas o cambiadas en un .json. Este programa NO escribe en la base: la carga la hace Claude
     desde su conexion con  select uso_corte_cargar('<filas>'::jsonb, '<archivo>')  y luego vuelve a correr este
     programa para comprobar que todo quedo igual.
"""
import sys, os, io, json, warnings, urllib.request

SB = 'https://xxfufpddgoyhbotjmaiy.supabase.co'
KEY = 'sb_publishable_1g-n6UT70EUlNAo8Lyc04w_jKR4LpXZ'
COLS = ['Fecha', 'Código', 'Registro', 'O/Corte', 'OP', 'Resultado', 'Auditor']
CAMPOS = ['codigo', 'fecha', 'registro', 'oc', 'op', 'auditor', 'resultado']
REGISTROS = {'Auditoría de Corte', 'Proceso'}


def T(v):
    return '' if v is None else str(v).strip()


def leer(ruta):
    import openpyxl
    warnings.simplefilter('ignore')
    wb = openpyxl.load_workbook(ruta, data_only=True)
    hoja = cab = enc = None
    vistas = []
    for ws in wb.worksheets:
        if ws.sheet_state != 'visible':
            continue
        fs = list(ws.iter_rows(min_row=1, max_row=12, values_only=True))
        c = next((i for i, f in enumerate(fs) if f and T(f[0]) == 'Fecha' and 'Código' in [T(x) for x in f]), None)
        if c is None:
            continue
        e = [T(x) for x in fs[c]]
        falta = [x for x in COLS if x not in e]
        vistas.append('%s (faltan: %s)' % (ws.title, ', '.join(falta) or 'ninguna'))
        if not falta:
            if hoja is not None:
                raise SystemExit('Hay mas de una hoja con las columnas de auditorias de corte. No se carga.')
            hoja, cab, enc = ws, c, e
    if hoja is None:
        raise SystemExit('Ninguna hoja trae todas las columnas (' + ', '.join(COLS) + '). Hojas revisadas: ' +
                         ('; '.join(vistas) or 'ninguna') + '. El reporte cambio de forma: no se carga.')
    pos = {c: enc.index(c) for c in COLS}
    ocultas = {i for i, d in hoja.row_dimensions.items() if d.hidden}
    out, sin_auditor, saltadas, tipos_raros = [], 0, 0, set()
    for n, f in enumerate(hoja.iter_rows(min_row=cab + 2, values_only=True), cab + 2):
        if n in ocultas:
            saltadas += 1
            continue
        cod = T(f[pos['Código']])
        if not cod.isdigit():
            continue
        if not T(f[pos['Auditor']]):
            sin_auditor += 1
            continue
        reg = T(f[pos['Registro']])
        if reg not in REGISTROS:
            tipos_raros.add(reg)
        fe = f[pos['Fecha']]
        if hasattr(fe, 'strftime'):
            fe = fe.strftime('%Y-%m-%d')
        else:
            d, m, a = T(fe)[:10].split('/')
            fe = '%s-%s-%s' % (a, m, d)
        out.append([cod.zfill(12), fe, reg, T(f[pos['O/Corte']]), T(f[pos['OP']]), T(f[pos['Auditor']]),
                    T(f[pos['Resultado']])])
    cods = [r[0] for r in out]
    if len(cods) != len(set(cods)):
        raise SystemExit('El Excel trae codigos repetidos. No se carga.')
    if tipos_raros:
        raise SystemExit('Tipos de registro nuevos en el Excel: %s. No se carga sin revisar.' % ', '.join(sorted(tipos_raros)))
    return out, sin_auditor, saltadas


def en_base():
    out, desde = {}, 0
    while True:
        req = urllib.request.Request(SB + '/rest/v1/uso_corte_sis?select=*&order=codigo&limit=1000&offset=%d' % desde,
                                     headers={'apikey': KEY, 'Authorization': 'Bearer ' + KEY})
        d = json.load(urllib.request.urlopen(req, timeout=120))
        for r in d:
            out[r['codigo']] = r
        desde += 1000
        if len(d) < 1000:
            return out


def igual(fila, t):
    return all((t[c] or '') == fila[i] for i, c in enumerate(CAMPOS) if i)


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    ruta = sys.argv[1]
    F, sin_auditor, saltadas = leer(ruta)
    B = en_base()
    # columnas del archivo en el orden de la tabla: codigo, fecha, registro, oc, op, auditor, resultado
    nuevas = [r for r in F if r[0] not in B]
    cambian = [r for r in F if r[0] in B and not igual(r, B[r[0]])]
    iguales = len(F) - len(nuevas) - len(cambian)
    solo_base = sorted(set(B) - {r[0] for r in F})
    print('Archivo: %s' % os.path.basename(ruta))
    print('Registros con auditor (uso del aplicativo): %d  ->  nuevos %d, con cambio %d, iguales %d' %
          (len(F), len(nuevas), len(cambian), iguales))
    print('Sin auditor (historial pasado a Sistemas, no cuenta): %d · filas ocultas saltadas: %d' % (sin_auditor, saltadas))
    print('En la base y no en este Excel (se mantienen): %d' % len(solo_base))
    if F:
        print('Fechas: %s a %s' % (min(r[1] for r in F), max(r[1] for r in F)))
        por = {}
        for r in F:
            por[r[5]] = por.get(r[5], 0) + 1
        for k, v in sorted(por.items(), key=lambda x: -x[1]):
            print('  %4d  %s' % (v, k))
    for r in cambian[:20]:
        t = B[r[0]]
        print('  cambia %s: %s' % (r[0], ', '.join(c for i, c in enumerate(CAMPOS) if i and (t[c] or '') != r[i])))
    if len(sys.argv) > 2:
        # orden que espera uso_corte_cargar: codigo, fecha, registro, oc, op, auditor, resultado
        with io.open(sys.argv[2], 'w', encoding='utf-8') as fh:
            json.dump(nuevas + cambian, fh, ensure_ascii=False, separators=(',', ':'))
        print('Filas por cargar guardadas en %s (%d)' % (sys.argv[2], len(nuevas) + len(cambian)))


if __name__ == '__main__':
    main()
