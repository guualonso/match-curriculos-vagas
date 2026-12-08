import numpy as np

from avaliar_comparativo import AMOSTRA, GABARITO, carregar, metricas
from src.extraction.skills_extractor import extrator
from src.matching.semantic_matcher import MODELO_BASE, _carregar_modelo, _resolver_modelo


def com_skills(texto):
    habilidades = extrator.extrair_lista(texto)
    texto = " ".join(texto.split())
    return f"Skills: {', '.join(habilidades)}. {texto}" if habilidades else texto


def scores(modelo, curriculos, vagas):
    a = modelo.encode(curriculos, batch_size=32, normalize_embeddings=True, show_progress_bar=False)
    b = modelo.encode(vagas, batch_size=32, normalize_embeddings=True, show_progress_bar=False)
    return np.clip((a * b).sum(axis=1), 0, 1)


def main():
    df = carregar(AMOSTRA, GABARITO)
    y = df["label"].values
    curriculos = [" ".join(t.split()) for t in df["cv"]]
    vagas = [" ".join(t.split()) for t in df["vaga"]]
    curriculos_skills = [com_skills(t) for t in df["cv"]]
    vagas_skills = [com_skills(t) for t in df["vaga"]]

    for nome, caminho in (("SBERT ajustado", _resolver_modelo(True)), ("SBERT sem ajuste", MODELO_BASE)):
        modelo = _carregar_modelo(caminho)
        metricas(f"{nome} | texto original", y, scores(modelo, curriculos, vagas))
        metricas(f"{nome} | skills no início da vaga", y, scores(modelo, curriculos, vagas_skills))
        metricas(f"{nome} | skills no início dos dois", y, scores(modelo, curriculos_skills, vagas_skills))


if __name__ == "__main__":
    main()
