"""Sistema simples de particulas para efeitos visuais."""
import random

import pygame

import config

_GRAVIDADE_PARTICULA = 520.0


class Particula(pygame.sprite.Sprite):
    """Pequeno circulo que se move, encolhe e desaparece com o tempo."""

    def __init__(self, x, y, cor, vel_x, vel_y, vida, raio):
        super().__init__()
        self.cor = cor
        self._x = float(x)
        self._y = float(y)
        self.vel_x = vel_x
        self.vel_y = vel_y
        self.vida = vida
        self.vida_total = vida
        self.raio = raio
        self._redesenhar()

    def _redesenhar(self):
        fracao = max(0.0, self.vida / self.vida_total)
        r = max(1, round(self.raio * fracao))
        self.image = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        pygame.draw.circle(self.image, self.cor, (r, r), r)
        self.rect = self.image.get_rect(center=(round(self._x),
                                                round(self._y)))

    def update(self, dt):
        self.vida -= dt
        if self.vida <= 0:
            self.kill()
            return
        self.vel_y += _GRAVIDADE_PARTICULA * dt
        self._x += self.vel_x * dt
        self._y += self.vel_y * dt
        self._redesenhar()


def brilho(grupo, x, y):
    """Estouro de faiscas douradas (ao coletar uma moeda)."""
    for _ in range(12):
        angulo = random.uniform(0, 2 * 3.14159)
        velocidade = random.uniform(60, 180)
        direcao = pygame.math.Vector2(1, 0).rotate_rad(angulo)
        grupo.add(Particula(
            x, y, config.COR_DESTAQUE,
            velocidade * direcao.x, velocidade * direcao.y,
            random.uniform(0.35, 0.6), random.randint(3, 5)))


def poeira(grupo, x, y):
    """Nuvem de poeira (ao pular ou pousar)."""
    for _ in range(7):
        grupo.add(Particula(
            x + random.randint(-8, 8), y, config.COR_POEIRA,
            random.uniform(-70, 70), random.uniform(-40, -5),
            random.uniform(0.25, 0.45), random.randint(3, 5)))


def estouro(grupo, x, y, cor):
    """Estouro colorido (ao derrotar um inimigo)."""
    for _ in range(16):
        angulo = random.uniform(0, 2 * 3.14159)
        velocidade = random.uniform(70, 220)
        direcao = pygame.math.Vector2(1, 0).rotate_rad(angulo)
        grupo.add(Particula(
            x, y, cor, velocidade * direcao.x, velocidade * direcao.y,
            random.uniform(0.4, 0.7), random.randint(3, 6)))
