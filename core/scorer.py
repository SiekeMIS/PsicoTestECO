# core/scorer.py
"""
Scorer para ECO:
- índices de validez: inconsistencia, impresión positiva, involucramiento
- cálculo de puntaje por competencia (PD)
- consolidación a metacompetencias
- mapeo a percentiles (usa CSVs si están disponibles)
- niveles e interpretaciones básicas (fallback)
- inserta resultados en DB (scores_competencias, scores_metacompetencias)
- actualiza la tabla evaluations (puntaje_global, percentil_global, valido)
"""

import os
import csv
from collections import defaultdict, OrderedDict
from core.database import SessionLocal, DBManager
from sqlalchemy import text

DATA_FOLDER = os.path.join(os.path.dirname(__file__), "..", "data")
PERCENTILES_FOLDER = os.path.join(DATA_FOLDER, "percentiles")     # opcional CSVs por competencia
INTERPRETATIONS_FOLDER = os.path.join(DATA_FOLDER, "interpretaciones")  # opcional: textos por competencia


# ---------- UTILIDADES ----------
def _load_percentile_table(competencia_nombre):
    """
    Busca un CSV en data/percentiles/<competencia_nombre>.csv con columnas:
      pd,percentil
    Orden esperado: PD ascendente.
    Devuelve lista de tuplas (pd, percentil).
    Si no existe, devuelve None.
    """
    fname = os.path.join(PERCENTILES_FOLDER, f"{competencia_nombre}.csv")
    if not os.path.exists(fname):
        return None
    table = []
    with open(fname, newline="", encoding="utf-8") as f:
        rdr = csv.DictReader(f)
        for r in rdr:
            try:
                pd = float(r.get("pd") or r.get("PD") or r.get("puntaje") )
                pct = float(r.get("percentil") or r.get("percentil_100") or r.get("pct") )
                table.append((pd, pct))
            except Exception:
                continue
    table.sort(key=lambda x: x[0])
    return table


def _map_pd_to_percentil_from_table(pd_value, table):
    """Interpolación lineal en la tabla PD->percentil."""
    if table is None or len(table) == 0:
        return None
    # si menor que min
    if pd_value <= table[0][0]:
        return table[0][1]
    if pd_value >= table[-1][0]:
        return table[-1][1]
    # buscar segmento
    for i in range(len(table)-1):
        x0, y0 = table[i]
        x1, y1 = table[i+1]
        if x0 <= pd_value <= x1:
            # interpolación
            if x1 == x0:
                return y0
            t = (pd_value - x0) / (x1 - x0)
            return y0 + t * (y1 - y0)
    return table[-1][1]


def _pd_to_percentil_fallback(pd_value, n_items):
    """
    Fallback: si no hay tabla, aproximamos percentil linealmente:
      min PD = n_items*1, max PD = n_items*5
      percentil = 100 * (pd - min) / (max - min)
    Esto es una aproximación proporcional (no normativa).
    """
    min_pd = n_items * 1.0
    max_pd = n_items * 5.0
    if max_pd == min_pd:
        return 50.0
    pct = 100.0 * (pd_value - min_pd) / (max_pd - min_pd)
    if pct < 0: pct = 0.0
    if pct > 100: pct = 100.0
    return pct


def _percentil_to_nivel(percentil):
    """
    Mapeo según manual:
      1-9   -> nivel 1 (Muy bajo)
      10-24 -> nivel 2 (Bajo)
      25-75 -> nivel 3 (Medio)
      76-90 -> nivel 4 (Alto)
      91-99 -> nivel 5 (Muy alto)
    """
    if percentil is None:
        return None
    p = float(percentil)
    if p <= 9:
        return 1
    if p <= 24:
        return 2
    if p <= 75:
        return 3
    if p <= 90:
        return 4
    return 5


def _nivel_to_label(nivel):
    mapping = {
        1: "Muy bajo",
        2: "Bajo",
        3: "Medio",
        4: "Alto",
        5: "Muy alto"
    }
    return mapping.get(nivel, "")


def _load_interpretation(competencia_nombre, nivel):
    """
    Busca en data/interpretaciones/<competencia>.txt un bloque por nivel.
    Formato simple esperado (opcional).
    Si no existe, retorna una interpretación genérica basada en el nivel.
    """
    fname = os.path.join(INTERPRETATIONS_FOLDER, f"{competencia_nombre}.txt")
    if os.path.exists(fname):
        # formato simple: líneas separadas por encabezados "NIVEL 1", etc.
        try:
            with open(fname, encoding="utf-8") as f:
                text = f.read()
            # buscar "NIVEL X" y devolver bloque hasta "NIVEL Y" o EOF
            marker = f"NIVEL {nivel}"
            if marker in text:
                start = text.index(marker)
                rest = text[start:]
                # cortar hasta siguiente "NIVEL"
                for k in range(1,6):
                    if k == nivel: 
                        continue
                    next_marker = f"NIVEL {k}"
                    if next_marker in rest:
                        end = rest.index(next_marker)
                        return rest[:end].strip()
                return rest.strip()
        except Exception:
            pass
    # fallback
    return f"{_nivel_to_label(nivel)} (interpretación automática pendiente)."


# ---------- FUNCIONES PRINCIPALES ----------
def compute_indices(evaluation_id):
    """
    Calcula:
      - indice_inconsistencia: suma de diferencias absolutas de pares definidos en inconsistency_pairs
      - indice_impresion (impresion positiva): cuenta de 5s e inversas
      - indice_involucramiento: cuenta de 3s
    Devuelve dict con los índices y bandera invalidez (según umbrales del manual).
    """
    db = SessionLocal()
    try:
        # traer respuestas y atributos de items
        q = text("""
            SELECT r.id, i.numero, i.es_negativo, r.respuesta, r.respuesta_proc
            FROM responses r JOIN items i ON r.item_id = i.id
            WHERE r.evaluation_id = :ev
            ORDER BY i.numero;
        """)
        rows = db.execute(q, {"ev": evaluation_id}).fetchall()
        resp_by_num = {r[1]: {"es_negativo": bool(r[2]), "respuesta": r[3], "respuesta_proc": r[4]} for r in rows}

        # 1) inconsistency: necesita tabla inconsistency_pairs(item_a, item_b)
        incons = 0
        try:
            q2 = text("SELECT item_a, item_b FROM inconsistency_pairs;")
            pairs = db.execute(q2).fetchall()
            for a,b in pairs:
                if a in resp_by_num and b in resp_by_num:
                    ra = resp_by_num[a]["respuesta"]
                    rb = resp_by_num[b]["respuesta"]
                    if ra is None or rb is None: 
                        continue
                    incons += abs(float(ra) - float(rb))
        except Exception:
            # si no existe la tabla, no calculamos y dejamos incons = 0
            pairs = []
            incons = 0

        # 2) impresion positiva: contar respuestas = 5 (y respuestas = 1 para ítems negativos)
        impres = 0
        for num, val in resp_by_num.items():
            if val["respuesta"] is None:
                continue
            if val["es_negativo"]:
                if int(val["respuesta"]) == 1:
                    impres += 1
            else:
                if int(val["respuesta"]) == 5:
                    impres += 1

        # 3) involucramiento: contar respuestas == 3
        involucr = sum(1 for v in resp_by_num.values() if v["respuesta"] == 3)

        # umbrales según manual
        inval_incons = incons >= 5
        inval_impres = impres >= 83
        inval_invol = involucr >= 41
        valido = not (inval_incons or inval_impres or inval_invol)

        return {
            "inconsistencia": int(incons),
            "impresion_positiva": int(impres),
            "involucramiento": int(involucr),
            "valido": bool(valido),
            "inval_incons": bool(inval_incons),
            "inval_impres": bool(inval_impres),
            "inval_invol": bool(inval_invol),
            "pairs_used": len(pairs) if pairs else 0
        }
    finally:
        db.close()


def compute_scores_and_store(evaluation_id, author="system"):
    """
    1) Calcula PD por competencia (suma de respuesta_proc)
    2) Calcula puntaje por metacompetencia (suma de PD de sus competencias)
    3) Mapea a percentiles (si hay tabla por competencia en data/percentiles/)
    4) Determina nivel y una interpretación simple
    5) Inserta en scores_competencias y scores_metacompetencias
    6) Actualiza evaluations (puntaje_global = suma metacompetencias, percentil_global = promedio percentiles)
    7) Devuelve un summary dict
    """
    db = SessionLocal()
    try:
        # consultar PD por competencia
        q = text("""
            SELECT c.id AS competencia_id, c.nombre AS competencia_nombre,
                   m.id AS metacom_id, m.nombre AS metacom_nombre,
                   COUNT(i.id) AS n_items,
                   COALESCE(SUM(r.respuesta_proc),0) AS pd_sum
            FROM competencias c
            JOIN items i ON i.competencia_id = c.id
            LEFT JOIN responses r ON r.item_id = i.id AND r.evaluation_id = :ev
            JOIN metacompetencias m ON c.metacompetencia_id = m.id
            GROUP BY c.id, c.nombre, m.id, m.nombre
            ORDER BY c.id;
        """)
        rows = db.execute(q, {"ev": evaluation_id}).fetchall()

        competencia_results = OrderedDict()
        metacom_scores = defaultdict(float)
        metacom_counts = defaultdict(int)
        percentiles_list = []

        for row in rows:
            comp_id = int(row[0])
            comp_name = row[1]
            meta_id = int(row[2])
            meta_name = row[3]
            n_items = int(row[4])
            pd_sum = float(row[5]) if row[5] is not None else 0.0

            # intentar cargar tabla percentil por nombre de competencia
            table = _load_percentile_table(comp_name)
            pct = None
            if table:
                pct = _map_pd_to_percentil_from_table(pd_sum, table)
            else:
                pct = _pd_to_percentil_fallback(pd_sum, n_items)

            nivel = _percentil_to_nivel(pct)
            interp = _load_interpretation(comp_name, nivel)

            competencia_results[comp_id] = {
                "competencia_nombre": comp_name,
                "competencia_id": comp_id,
                "metacompetencia_id": meta_id,
                "metacompetencia_nombre": meta_name,
                "n_items": n_items,
                "pd_sum": pd_sum,
                "percentil": round(float(pct),2),
                "nivel": nivel,
                "interpretacion": interp
            }

            # acumular en metacompetencia
            metacom_scores[meta_id] += pd_sum
            metacom_counts[meta_id] += 1
            percentiles_list.append(pct)

        # insertar/actualizar scores_competencias
        for comp in competencia_results.values():
            # borrar si hay registros previos (por seguridad) y luego insertar
            db.execute(text("DELETE FROM scores_competencias WHERE evaluation_id = :ev AND competencia_id = :cid"),
                       {"ev": evaluation_id, "cid": comp["competencia_id"]})
            db.execute(text("""
                INSERT INTO scores_competencias (evaluation_id, competencia_id, puntaje_pd, percentil, nivel, interpretacion)
                VALUES (:ev, :cid, :pd, :pct, :nivel, :interp)
            """), {
                "ev": evaluation_id,
                "cid": comp["competencia_id"],
                "pd": int(round(comp["pd_sum"])),
                "pct": int(round(comp["percentil"])),
                "nivel": comp["nivel"],
                "interp": comp["interpretacion"]
            })
        db.commit()

        # procesar metacompetencias: para percentil utilizamos fallback (lineal) porque tabla por meta raramente está
        metacom_results = {}
        for meta_id, total_pd in metacom_scores.items():
            # n_items_total para esa metacompetencia (sum n_items de sus competencias)
            q2 = text("""
                SELECT SUM(i_count) FROM (
                    SELECT COUNT(i.id) AS i_count
                    FROM competencias c JOIN items i ON i.competencia_id = c.id
                    WHERE c.metacompetencia_id = :mid
                    GROUP BY c.id
                ) t;
            """)
            n_items_meta = db.execute(q2, {"mid": meta_id}).scalar() or 0
            pct_meta = _pd_to_percentil_fallback(total_pd, n_items_meta if n_items_meta>0 else 1)
            nivel_meta = _percentil_to_nivel(pct_meta)
            interp_meta = _load_interpretation(f"METACOM_{meta_id}", nivel_meta)  # fallback generic

            # borrar previo e insertar
            db.execute(text("DELETE FROM scores_metacompetencias WHERE evaluation_id = :ev AND metacompetencia_id = :mid"),
                       {"ev": evaluation_id, "mid": meta_id})
            db.execute(text("""
                INSERT INTO scores_metacompetencias (evaluation_id, metacompetencia_id, puntaje_pd, percentil, nivel, interpretacion)
                VALUES (:ev, :mid, :pd, :pct, :nivel, :interp)
            """), {
                "ev": evaluation_id,
                "mid": meta_id,
                "pd": int(round(total_pd)),
                "pct": int(round(pct_meta)),
                "nivel": nivel_meta,
                "interp": interp_meta
            })
            metacom_results[meta_id] = {
                "metacompetencia_id": meta_id,
                "puntaje_pd": total_pd,
                "percentil": round(float(pct_meta),2),
                "nivel": nivel_meta,
                "interpretacion": interp_meta
            }

        db.commit()

        # calcular puntaje global y percentil global (promedio de percentiles de metacompetencias)
        percentiles_meta = [v["percentil"] for v in metacom_results.values() if v.get("percentil") is not None]
        percentil_global = round(float(sum(percentiles_meta)/len(percentiles_meta)),2) if percentiles_meta else None
        puntaje_global = int(round(sum(v["puntaje_pd"] for v in metacom_results.values())))

        # calcular índices de validez
        indices = compute_indices(evaluation_id)

        # actualizar tabla evaluations
        db.execute(text("""
            UPDATE evaluations
            SET indice_inconsistencia = :inc,
                indice_impresion = :imp,
                indice_involucramiento = :inv,
                valido = :val,
                puntaje_global = :pg,
                percentil_global = :pglob
            WHERE id = :ev
        """), {
            "inc": indices["inconsistencia"],
            "imp": indices["impresion_positiva"],
            "inv": indices["involucramiento"],
            "val": indices["valido"],
            "pg": puntaje_global,
            "pglob": percentil_global,
            "ev": evaluation_id
        })
        db.commit()

        # devolución resumen
        summary = {
            "evaluation_id": evaluation_id,
            "validez": indices,
            "competencias": competencia_results,
            "metacompetencias": metacom_results,
            "puntaje_global": puntaje_global,
            "percentil_global": percentil_global
        }
        return summary

    finally:
        db.close()
