"""Gera os arquivos de audio do jogo de forma procedural, usando apenas a
biblioteca padrao (wave, math, array). Nenhum som externo e necessario.

Pode ser executado diretamente:  python3 gerar_sons.py
"""
import math
import os
import wave
from array import array

import config

TAXA = 44100  # amostras por segundo


def _salvar_wav(caminho, amostras):
    """Salva amostras (-1.0 a 1.0) como WAV mono 16 bits."""
    dados = array("h", (int(max(-1.0, min(1.0, a)) * 32767) for a in amostras))
    with wave.open(caminho, "w") as arquivo:
        arquivo.setnchannels(1)
        arquivo.setsampwidth(2)
        arquivo.setframerate(TAXA)
        arquivo.writeframes(dados.tobytes())


def _envelope(i, total, ataque=0.01, decaimento=0.05):
    """Fator de volume (0..1) com ataque e decaimento suaves (evita estalos)."""
    t = i / TAXA
    dur = total / TAXA
    if t < ataque:
        return t / ataque
    if t > dur - decaimento:
        return max(0.0, (dur - t) / decaimento)
    return 1.0


def _tom(freq, duracao, volume=0.5, harmonico=0.0):
    total = int(duracao * TAXA)
    amostras = []
    for i in range(total):
        t = i / TAXA
        onda = math.sin(2 * math.pi * freq * t)
        if harmonico:
            onda += harmonico * math.sin(2 * math.pi * 2 * freq * t)
        amostras.append(onda * volume * _envelope(i, total))
    return amostras


def gerar_som_pulo():
    total = int(0.18 * TAXA)
    amostras = []
    for i in range(total):
        t = i / TAXA
        freq = 300 + 600 * (i / total)
        onda = math.sin(2 * math.pi * freq * t)
        amostras.append(onda * 0.55 * _envelope(i, total, 0.005, 0.06))
    _salvar_wav(config.ARQ_SOM_PULO, amostras)
    return config.ARQ_SOM_PULO


def gerar_som_moeda():
    amostras = _tom(880, 0.07, 0.5, 0.3) + _tom(1320, 0.12, 0.5, 0.3)
    _salvar_wav(config.ARQ_SOM_MOEDA, amostras)
    return config.ARQ_SOM_MOEDA


def gerar_som_dano():
    total = int(0.32 * TAXA)
    amostras = []
    for i in range(total):
        t = i / TAXA
        freq = 420 - 280 * (i / total)
        onda = math.sin(2 * math.pi * freq * t)
        onda += 0.3 * math.sin(2 * math.pi * 2 * freq * t)
        amostras.append(onda * 0.5 * _envelope(i, total, 0.005, 0.1))
    _salvar_wav(config.ARQ_SOM_DANO, amostras)
    return config.ARQ_SOM_DANO


def gerar_som_pisao():
    total = int(0.12 * TAXA)
    amostras = []
    for i in range(total):
        t = i / TAXA
        freq = 220 - 130 * (i / total)
        onda = math.sin(2 * math.pi * freq * t)
        amostras.append(onda * 0.6 * _envelope(i, total, 0.003, 0.05))
    _salvar_wav(config.ARQ_SOM_PISAO, amostras)
    return config.ARQ_SOM_PISAO


def gerar_fanfarra():
    """Jingle curto de vitoria (fase concluida / jogo vencido)."""
    amostras = []
    for freq, duracao in [(523.25, 0.12), (659.25, 0.12),
                          (783.99, 0.12), (1046.50, 0.34)]:
        amostras.extend(_tom(freq, duracao, 0.4, 0.3))
    _salvar_wav(config.ARQ_FANFARRA, amostras)
    return config.ARQ_FANFARRA


def gerar_musica():
    """Melodia simples e alegre, pensada para tocar em loop."""
    notas = {
        "C": 261.63, "D": 293.66, "E": 329.63, "F": 349.23,
        "G": 392.00, "A": 440.00, "B": 493.88, "C5": 523.25, "-": 0.0,
    }
    melodia = [
        "E", "G", "A", "G", "E", "D", "C", "-",
        "E", "G", "C5", "A", "G", "E", "D", "-",
    ]
    duracao = 0.30
    amostras = []
    for nome in melodia:
        freq = notas[nome]
        if freq == 0.0:
            amostras.extend([0.0] * int(duracao * TAXA))
        else:
            amostras.extend(_tom(freq, duracao, 0.32, 0.25))
    _salvar_wav(config.ARQ_MUSICA, amostras)
    return config.ARQ_MUSICA


def gerar_todos_sons():
    os.makedirs(config.PASTA_ASSETS, exist_ok=True)
    return (gerar_som_pulo(), gerar_som_moeda(), gerar_som_dano(),
            gerar_som_pisao(), gerar_fanfarra(), gerar_musica())


if __name__ == "__main__":
    for caminho in gerar_todos_sons():
        print(f"Som gerado: {caminho}")
