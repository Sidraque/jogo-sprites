"""Personagem jogavel: um sprite animado controlado pelo teclado."""
import pygame

import config
from animacao import Animacao, cortar_folha

# A hitbox e menor que o frame: o robo desenhado ocupa so parte dos 96px
# (64 x 1.5), entao usamos margens transparentes para colisoes precisas.
_MARGEM_TOPO = round(7 * config.ESCALA_PERSONAGEM)
_MARGEM_BASE = round(2 * config.ESCALA_PERSONAGEM)
_LARGURA_HITBOX = round(28 * config.ESCALA_PERSONAGEM)
# Folga vertical para nao "atravessar" plataformas em quedas rapidas.
_TOLERANCIA_POUSO = 12


class Jogador(pygame.sprite.Sprite):
    """Robo controlavel que anda, fica parado e pula entre plataformas.

    As colisoes usam a hitbox; o desenho usa o frame completo (self.rect).
    """

    def __init__(self, folha):
        super().__init__()

        quadros = cortar_folha(folha, config.TAMANHO_FRAME,
                               config.TAMANHO_FRAME)
        if config.ESCALA_PERSONAGEM != 1:
            lado = round(config.TAMANHO_FRAME * config.ESCALA_PERSONAGEM)
            quadros = [pygame.transform.smoothscale(q, (lado, lado))
                       for q in quadros]

        n_p, n_a, n_pu = (config.QUADROS_PARADO, config.QUADROS_ANDAR,
                          config.QUADROS_PULO)
        self._animacoes = {
            "parado": Animacao(quadros[:n_p], config.DURACAO_PARADO),
            "andando": Animacao(quadros[n_p:n_p + n_a], config.DURACAO_ANDAR),
            "pulando": Animacao(quadros[n_p + n_a:n_p + n_a + n_pu], 1000),
            "caindo": Animacao(quadros[n_p + n_a + n_pu:], 1000),
        }

        self.image = self._animacoes["parado"].quadro_atual
        self.rect = self.image.get_rect()
        altura_hitbox = self.rect.height - _MARGEM_TOPO - _MARGEM_BASE
        self.hitbox = pygame.Rect(0, 0, _LARGURA_HITBOX, altura_hitbox)

        self.reiniciar()

    def reiniciar(self):
        self.estado = "parado"
        self.virado_esquerda = False
        self.no_chao = True
        self.acabou_de_pular = False
        self.acabou_de_pousar = False
        self.tempo_invulneravel = 0.0
        self.plataforma_atual = None
        self.vel_x = 0.0
        self.vel_y = 0.0
        self.hitbox.midbottom = (config.INICIO_X, config.CHAO_Y)
        # Posicao guardada como float para uma fisica suave.
        self._x = float(self.hitbox.x)
        self._y = float(self.hitbox.y)
        for animacao in self._animacoes.values():
            animacao.reiniciar()
        self._sincronizar_rect()

    def _sincronizar_rect(self):
        self.hitbox.x = round(self._x)
        self.hitbox.y = round(self._y)
        self.rect.midbottom = (self.hitbox.centerx,
                               self.hitbox.bottom + _MARGEM_BASE)

    def processar_teclas(self, teclas):
        self.acabou_de_pular = False

        mover_esq = teclas[pygame.K_LEFT] or teclas[pygame.K_a]
        mover_dir = teclas[pygame.K_RIGHT] or teclas[pygame.K_d]

        self.vel_x = 0.0
        if mover_esq and not mover_dir:
            self.vel_x = -config.VELOCIDADE
            self.virado_esquerda = True
        elif mover_dir and not mover_esq:
            self.vel_x = config.VELOCIDADE
            self.virado_esquerda = False

        pular = (teclas[pygame.K_UP] or teclas[pygame.K_w]
                 or teclas[pygame.K_SPACE])
        if pular and self.no_chao:
            self.vel_y = config.FORCA_PULO
            self.no_chao = False
            self.acabou_de_pular = True

    @property
    def invulneravel(self):
        return self.tempo_invulneravel > 0

    def levar_dano(self):
        """Aplica dano e retorna True; sem efeito enquanto invulneravel."""
        if self.tempo_invulneravel > 0:
            return False
        self.tempo_invulneravel = config.DURACAO_INVULNERAVEL
        self.vel_y = config.FORCA_PULO * 0.45  # solavanco para cima
        self.no_chao = False
        return True

    def quicar(self):
        """Salto apos pisar na cabeca de um inimigo."""
        self.vel_y = config.FORCA_PULO * 0.65
        self.no_chao = False

    def aplicar_fisica(self, dt, plataformas):
        self.vel_y = min(self.vel_y + config.GRAVIDADE * dt,
                         config.VEL_MAX_QUEDA)

        # Carona: acompanha a plataforma onde estava apoiado.
        if self.plataforma_atual is not None:
            self._x += self.plataforma_atual.dx
            self._y += self.plataforma_atual.dy

        self._x += self.vel_x * dt
        self._x = max(0.0, min(self._x, config.LARGURA - self.hitbox.width))

        estava_no_ar = not self.no_chao
        pe_antes = self._y + self.hitbox.height
        self._y += self.vel_y * dt
        pe_depois = self._y + self.hitbox.height
        self.no_chao = False
        self.plataforma_atual = None

        if pe_depois >= config.CHAO_Y:
            self._y = config.CHAO_Y - self.hitbox.height
            self.vel_y = 0.0
            self.no_chao = True
        elif self.vel_y >= 0:
            # So pousa numa plataforma quando esta caindo e vindo de cima.
            esquerda = self._x
            direita = self._x + self.hitbox.width
            for plataforma in plataformas:
                topo = plataforma.rect.top
                if (pe_antes <= topo + _TOLERANCIA_POUSO
                        and pe_depois >= topo
                        and direita > plataforma.rect.left
                        and esquerda < plataforma.rect.right):
                    self._y = topo - self.hitbox.height
                    self.vel_y = 0.0
                    self.no_chao = True
                    self.plataforma_atual = plataforma
                    break

        self.acabou_de_pousar = estava_no_ar and self.no_chao
        self._sincronizar_rect()

    def _definir_estado(self):
        if not self.no_chao:
            novo = "pulando" if self.vel_y < 0 else "caindo"
        elif self.vel_x != 0:
            novo = "andando"
        else:
            novo = "parado"
        if novo != self.estado:
            self.estado = novo
            self._animacoes[novo].reiniciar()

    def atualizar_animacao(self, dt):
        animacao = self._animacoes[self.estado]
        animacao.atualizar(dt)
        quadro = animacao.quadro_atual
        if self.virado_esquerda:
            quadro = pygame.transform.flip(quadro, True, False)
        self.image = quadro

    def update(self, dt, teclas, plataformas):
        self.tempo_invulneravel = max(0.0, self.tempo_invulneravel - dt)
        self.processar_teclas(teclas)
        self.aplicar_fisica(dt, plataformas)
        self._definir_estado()
        self.atualizar_animacao(dt)
