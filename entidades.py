"""Entidades do cenario: plataformas, moedas coletaveis e inimigos."""
import pygame

import config
from animacao import Animacao


class Plataforma(pygame.sprite.Sprite):
    """Bloco solido sobre o qual o personagem pode pousar."""

    def __init__(self, x, y, largura, altura):
        super().__init__()
        self.image = pygame.Surface((largura, altura), pygame.SRCALPHA)
        corpo = pygame.Rect(0, 0, largura, altura)
        pygame.draw.rect(self.image, config.COR_PLATAFORMA, corpo,
                         border_radius=6)
        pygame.draw.rect(self.image, config.COR_PLATAFORMA_TOPO,
                         pygame.Rect(0, 0, largura, 9), border_radius=6)
        pygame.draw.rect(self.image, config.COR_PLATAFORMA_BORDA, corpo,
                         width=2, border_radius=6)
        self.rect = self.image.get_rect(topleft=(x, y))
        # Deslocamento do ultimo quadro; sempre zero em plataformas fixas.
        self.dx = 0
        self.dy = 0


class PlataformaMovel(Plataforma):
    """Plataforma que vai e volta numa trajetoria horizontal ou vertical."""

    def __init__(self, x, y, largura, altura, eixo, alcance, velocidade):
        super().__init__(x, y, largura, altura)
        self.eixo = eixo  # "h" (horizontal) ou "v" (vertical)
        self.alcance = alcance
        self.velocidade = velocidade
        self._origem = x if eixo == "h" else y
        self._desloc = 0.0
        self._sentido = 1

    def update(self, dt):
        ant_x, ant_y = self.rect.x, self.rect.y
        self._desloc += self.velocidade * self._sentido * dt
        if self._desloc >= self.alcance:
            self._desloc, self._sentido = float(self.alcance), -1
        elif self._desloc <= 0:
            self._desloc, self._sentido = 0.0, 1

        if self.eixo == "h":
            self.rect.x = round(self._origem + self._desloc)
        else:
            self.rect.y = round(self._origem - self._desloc)

        self.dx = self.rect.x - ant_x
        self.dy = self.rect.y - ant_y


class Coletavel(pygame.sprite.Sprite):
    """Moeda animada que gira no lugar e pode ser coletada pelo jogador."""

    def __init__(self, x, y, quadros):
        super().__init__()
        self.animacao = Animacao(quadros, config.DURACAO_MOEDA)
        self.image = self.animacao.quadro_atual
        self.rect = self.image.get_rect(center=(x, y))

    def update(self, dt):
        self.animacao.atualizar(dt)
        self.image = self.animacao.quadro_atual


class Inimigo(pygame.sprite.Sprite):
    """Inimigo que patrulha de um lado para o outro sobre uma superficie."""

    def __init__(self, x_min, x_max, y_superficie, quadros):
        super().__init__()
        self.animacao = Animacao(quadros, config.DURACAO_INIMIGO)
        self.x_min = x_min
        self.x_max = x_max
        self.direcao = 1

        self.image = quadros[0]
        self.rect = self.image.get_rect()
        self.rect.left = x_min
        self.rect.bottom = y_superficie + 3
        self._x = float(self.rect.x)

    def update(self, dt):
        self._x += config.VELOCIDADE_INIMIGO * self.direcao * dt
        if self._x <= self.x_min:
            self._x = float(self.x_min)
            self.direcao = 1
        elif self._x + self.rect.width >= self.x_max:
            self._x = float(self.x_max - self.rect.width)
            self.direcao = -1
        self.rect.x = round(self._x)

        self.animacao.atualizar(dt)
        quadro = self.animacao.quadro_atual
        if self.direcao < 0:
            quadro = pygame.transform.flip(quadro, True, False)
        self.image = quadro
