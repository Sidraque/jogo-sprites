"""Fatiamento de spritesheets e ciclo de quadros de animacao."""
import pygame


def cortar_folha(folha, largura, altura):
    """Fatia um spritesheet horizontal numa lista de quadros independentes."""
    total = folha.get_width() // largura
    quadros = []
    for i in range(total):
        retangulo = pygame.Rect(i * largura, 0, largura, altura)
        quadros.append(folha.subsurface(retangulo).copy())
    return quadros


class Animacao:
    """Controla o ciclo de uma sequencia de quadros ao longo do tempo."""

    def __init__(self, quadros, duracao_quadro, repetir=True):
        self.quadros = quadros
        self.duracao_quadro = duracao_quadro
        self.repetir = repetir
        self.indice = 0
        self._tempo_acumulado = 0.0

    def atualizar(self, dt):
        if len(self.quadros) <= 1:
            return
        self._tempo_acumulado += dt * 1000.0
        while self._tempo_acumulado >= self.duracao_quadro:
            self._tempo_acumulado -= self.duracao_quadro
            self.indice += 1
            if self.indice >= len(self.quadros):
                self.indice = 0 if self.repetir else len(self.quadros) - 1

    def reiniciar(self):
        self.indice = 0
        self._tempo_acumulado = 0.0

    @property
    def quadro_atual(self):
        return self.quadros[self.indice]
