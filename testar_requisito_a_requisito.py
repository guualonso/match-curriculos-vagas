import re

import numpy as np

from avaliar_comparativo import AMOSTRA, GABARITO, carregar, metricas
from src.extraction.skills_extractor import extrator
from src.matching.semantic_matcher import MODELO_BASE, _carregar_modelo, _resolver_modelo


def frases_da_vaga(texto):
    partes = re.split(r"\n+|(?<=[.!?;])\s+", texto)
    return [p.strip() for p in partes if len(p.split()) >= 3]


def frases_do_curriculo(texto):
    partes = re.split(r"\s\|\s|\n+|(?<=[.!?;])\s+", texto)
    return [p.strip() for p in partes if p.strip() and p.strip() not in ("['N/A']", "N/A")]


def score_por_requisito(requisitos, trechos, vetor):
    similaridades = np.array([[float(vetor[r] @ vetor[t]) for t in trechos] for r in requisitos])
    return float(np.clip(similaridades.max(axis=1).mean(), 0, 1))


def main():
    df = carregar(AMOSTRA, GABARITO)
    y = df["label"].values

    requisitos_todos, requisitos_com_skills, trechos = [], [], []
    for cv, vaga in zip(df["cv"], df["vaga"]):
        frases = frases_da_vaga(vaga) or [vaga]
        com_skills = [f for f in frases if extrator.extrair_lista(f)]
        requisitos_todos.append(frases)
        requisitos_com_skills.append(com_skills or frases)
        trechos.append(frases_do_curriculo(cv) or [cv])

    textos_unicos = sorted({t for grupo in requisitos_todos + trechos for t in grupo})
    print(f"Frases distintas a codificar: {len(textos_unicos)} | "
          f"frases por vaga: {np.mean([len(r) for r in requisitos_todos]):.1f} "
          f"(com habilidades: {np.mean([len(r) for r in requisitos_com_skills]):.1f})")

    for nome, caminho in (("SBERT ajustado", _resolver_modelo(True)), ("SBERT sem ajuste", MODELO_BASE)):
        modelo = _carregar_modelo(caminho)
        vetores = modelo.encode(textos_unicos, batch_size=64, normalize_embeddings=True, show_progress_bar=True)
        vetor = dict(zip(textos_unicos, vetores))

        inteiros = modelo.encode([" ".join(t.split()) for t in list(df["cv"]) + list(df["vaga"])],
                                 batch_size=32, normalize_embeddings=True, show_progress_bar=False)
        n = len(df)
        original = np.clip((inteiros[:n] * inteiros[n:]).sum(axis=1), 0, 1)
        metricas(f"{nome} | texto original", y, original)

        todos = np.array([score_por_requisito(r, t, vetor) for r, t in zip(requisitos_todos, trechos)])
        metricas(f"{nome} | requisito a requisito (todas as frases)", y, todos)

        com_skills = np.array([score_por_requisito(r, t, vetor) for r, t in zip(requisitos_com_skills, trechos)])
        metricas(f"{nome} | requisito a requisito (frases com habilidades)", y, com_skills)


if __name__ == "__main__":
    main()
