"""Classificação única usada no terminal e na API.

Min-Max é relativo aos controladores aprovados; índices constantes recebem zero.
Os bloqueados preservam score convencional 1.0, exibido separadamente do status.
"""
import numpy as np


def avaliar_ranking(pids, indices, pesos, limite_overshoot, limite_esforco,
                    faixa_operacional, limites_mv):
    if len(pids) != len(indices):
        raise ValueError("Um conjunto de indicadores é necessário para cada PID.")
    if len({p["id"] for p in pids}) != len(pids):
        raise ValueError("Os identificadores dos PIDs devem ser únicos.")

    # Primeiro verifico os limites; um PID reprovado não concorre ao ranking.
    def situacao(r):
        if r.get("status_simulacao") == "instavel":
            return "Instável"
        if r["Overshoot_Seguranca"] > limite_overshoot:
            return "Bloq. (Overshoot)"
        if r["Esforco_Maximo"] > limite_esforco:
            return "Bloq. (Esforço)"
        if r["PV_Max"] > faixa_operacional[1] or r["PV_Min"] < faixa_operacional[0]:
            return "Bloq. (Faixa Op.)"
        if r["MV_Max"] > limites_mv[1] or r["MV_Min"] < limites_mv[0]:
            return "Bloq. (Saturação)"
        return "Aprovado"

    situacoes = [situacao(r) for r in indices]
    aprovados = [i for i, status in enumerate(situacoes) if status == "Aprovado"]
    normalizados = []
    ranking = []
    for pid, res, status in zip(pids, indices, situacoes):
        if status != "Aprovado":
            valores = {k: 1.0 for k in pesos}
            score = 1.0
        else:
            valores = {}
            # Normalização Min-Max de cada índice, usando só os PIDs aprovados.
            for nome in pesos:
                amostra = np.asarray([indices[j][nome] for j in aprovados], dtype=float)
                minimo, maximo = np.min(amostra), np.max(amostra)
                escala = max(abs(minimo), abs(maximo), 1.0)
                valores[nome] = (0.0 if np.isclose(maximo, minimo, rtol=1e-12,
                                                  atol=1e-14 * escala) else
                                 float(np.clip((res[nome]-minimo)/(maximo-minimo), 0.0, 1.0)))
            # Score J: soma dos índices normalizados multiplicados pelos pesos.
            score = float(sum(valores[nome] * pesos[nome] for nome in pesos))
        normalizados.append(valores)
        ranking.append({**pid, "score": score, "status": status})
    # Ordeno os aprovados do menor para o maior Score.
    ranking.sort(key=lambda r: (r["status"] != "Aprovado", r["score"]))
    return ranking, normalizados
