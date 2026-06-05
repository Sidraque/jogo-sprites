"""Persistencia do melhor tempo (recorde) em um arquivo JSON."""
import json

import config


def carregar():
    """Le o melhor tempo salvo. Retorna None se nao houver recorde."""
    try:
        with open(config.ARQ_RECORDE, encoding="utf-8") as arquivo:
            dados = json.load(arquivo)
        return dados.get("melhor_tempo")
    except (OSError, ValueError):
        return None


def salvar(tempo):
    try:
        with open(config.ARQ_RECORDE, "w", encoding="utf-8") as arquivo:
            json.dump({"melhor_tempo": tempo}, arquivo)
    except OSError:
        pass
