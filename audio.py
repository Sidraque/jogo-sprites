"""Audio do jogo. Degrada com elegancia: sem dispositivo de som, o jogo
continua funcionando normalmente, apenas sem audio."""
import pygame

import config

_disponivel = False
_sons = {}


def carregar():
    global _disponivel
    try:
        pygame.mixer.init()
        _sons["pulo"] = pygame.mixer.Sound(config.ARQ_SOM_PULO)
        _sons["moeda"] = pygame.mixer.Sound(config.ARQ_SOM_MOEDA)
        _sons["dano"] = pygame.mixer.Sound(config.ARQ_SOM_DANO)
        _sons["pisao"] = pygame.mixer.Sound(config.ARQ_SOM_PISAO)
        _sons["fanfarra"] = pygame.mixer.Sound(config.ARQ_FANFARRA)
        _sons["pulo"].set_volume(0.5)
        _sons["moeda"].set_volume(0.6)
        _sons["dano"].set_volume(0.6)
        _sons["pisao"].set_volume(0.6)
        _sons["fanfarra"].set_volume(0.55)
        _disponivel = True
    except pygame.error:
        _disponivel = False


def _tocar(nome):
    if _disponivel and nome in _sons:
        _sons[nome].play()


def tocar_pulo():
    _tocar("pulo")


def tocar_moeda():
    _tocar("moeda")


def tocar_dano():
    _tocar("dano")


def tocar_pisao():
    _tocar("pisao")


def tocar_fanfarra():
    _tocar("fanfarra")


def iniciar_musica():
    if not _disponivel:
        return
    try:
        pygame.mixer.music.load(config.ARQ_MUSICA)
        pygame.mixer.music.set_volume(0.35)
        pygame.mixer.music.play(-1)
    except pygame.error:
        pass


def parar_musica():
    if _disponivel:
        pygame.mixer.music.stop()
