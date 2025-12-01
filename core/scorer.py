# core/scorer.py
from core.database import db
from models.item import Item
from models.evaluation import Evaluation
from models-response import Response

def score_evaluation(subject_id, responses_raw):
    """
    Guarda evaluación, procesa respuestas y retorna resultados.
    """

    eval_id = db.insert_evaluation(subject_id)

    for numero, respuesta in responses_raw.items():
        item = db.get_item_by_numero(numero)
        inv = (6 - respuesta) if item.es_negativo else respuesta

        db.insert_response(eval_id, item.id, respuesta, inv)

    # luego cálculo de PD, percentiles, índices etc.
    resultados = db.compute_scores(eval_id)

    return resultados
