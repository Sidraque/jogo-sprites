"""Jogo de Sprites Animados -- ponto de entrada do programa.

Um robo controlado pelo teclado percorre varias fases, pula entre plataformas,
coleta moedas e enfrenta inimigos. Tem menu inicial, sistema de vidas,
cronometro com recorde, efeitos de particulas e telas de vitoria e derrota.
Os assets (imagens e sons) sao gerados na primeira execucao.
"""
import os
import sys

import pygame

import audio
import config
import efeitos
import recorde
from animacao import cortar_folha
from entidades import Coletavel, Inimigo, Plataforma, PlataformaMovel
from gerar_sons import gerar_todos_sons
from gerar_sprites import gerar_todos_assets
from personagem import Jogador


def garantir_assets():
    """Gera as imagens e os sons do jogo caso ainda nao existam."""
    imagens = (config.ARQ_SPRITESHEET, config.ARQ_CEU, config.ARQ_NUVENS,
               config.ARQ_MOEDA, config.ARQ_INIMIGO)
    if not all(os.path.exists(p) for p in imagens):
        print("Imagens nao encontradas -- gerando com Pillow...")
        gerar_todos_assets()

    sons = (config.ARQ_SOM_PULO, config.ARQ_SOM_MOEDA, config.ARQ_SOM_DANO,
            config.ARQ_SOM_PISAO, config.ARQ_FANFARRA, config.ARQ_MUSICA)
    if not all(os.path.exists(p) for p in sons):
        print("Sons nao encontrados -- gerando...")
        gerar_todos_sons()


def formatar_tempo(segundos):
    """Converte segundos em uma string no formato M:SS."""
    total = int(segundos)
    return f"{total // 60}:{total % 60:02d}"


def _colide_hitbox(jogador, moeda):
    return jogador.hitbox.colliderect(moeda.rect)


class Jogo:
    """Encapsula a janela, os recursos e o loop principal do jogo."""

    def __init__(self):
        pygame.init()
        pygame.display.set_caption(config.TITULO)
        self.tela = pygame.display.set_mode((config.LARGURA, config.ALTURA))
        self.relogio = pygame.time.Clock()

        self.fonte_grande = pygame.font.SysFont("Arial", 46, bold=True)
        self.fonte_media = pygame.font.SysFont("Arial", 24, bold=True)
        self.fonte_pequena = pygame.font.SysFont("Arial", 18, bold=True)

        self.ceu = pygame.image.load(config.ARQ_CEU).convert()
        self.nuvens = pygame.image.load(config.ARQ_NUVENS).convert_alpha()
        self._nuvens_x = 0.0
        folha = pygame.image.load(config.ARQ_SPRITESHEET).convert_alpha()
        folha_moeda = pygame.image.load(config.ARQ_MOEDA).convert_alpha()
        folha_inimigo = pygame.image.load(config.ARQ_INIMIGO).convert_alpha()
        self._quadros_moeda = cortar_folha(folha_moeda, config.TAMANHO_MOEDA,
                                           config.TAMANHO_MOEDA)
        self._quadros_inimigo = cortar_folha(folha_inimigo,
                                             config.TAMANHO_INIMIGO,
                                             config.TAMANHO_INIMIGO)

        self.jogador = Jogador(folha)
        self.grupo_jogador = pygame.sprite.GroupSingle(self.jogador)
        self.particulas = pygame.sprite.Group()

        audio.carregar()
        self.melhor_tempo = recorde.carregar()
        self.recorde_novo = False
        self.fase_atual = 0
        self.vidas = config.VIDAS_INICIAIS
        self.pontos = 0
        self.tempo = 0.0
        self._timer_transicao = 0.0
        self._carregar_fase(0)
        self.estado = config.ESTADO_MENU

    # --- Preparacao de fase ----------------------------------------------

    def _carregar_fase(self, indice):
        """Monta plataformas, moedas e inimigos da fase indicada."""
        fase = config.FASES[indice]
        estaticas = [Plataforma(*p) for p in fase["plataformas"]]
        moveis = [PlataformaMovel(*p)
                  for p in fase.get("plataformas_moveis", [])]
        self.plataformas = pygame.sprite.Group(*estaticas, *moveis)
        self.coletaveis = pygame.sprite.Group(
            *[Coletavel(x, y, self._quadros_moeda)
              for x, y in fase["moedas"]])
        self.inimigos = pygame.sprite.Group(
            *[Inimigo(x_min, x_max, y, self._quadros_inimigo)
              for x_min, x_max, y in fase["inimigos"]])
        self.particulas.empty()
        self.jogador.reiniciar()
        self._total_moedas_fase = len(fase["moedas"])

    def iniciar_jogo(self):
        """Comeca um novo jogo a partir da primeira fase."""
        self.fase_atual = 0
        self.vidas = config.VIDAS_INICIAIS
        self.pontos = 0
        self.tempo = 0.0
        self.recorde_novo = False
        self._carregar_fase(0)
        self.estado = config.ESTADO_JOGANDO
        audio.iniciar_musica()

    # --- Loop principal ---------------------------------------------------

    def executar(self):
        rodando = True
        while rodando:
            dt = min(self.relogio.tick(config.FPS) / 1000.0, 0.05)
            self._nuvens_x -= config.VEL_NUVENS * dt
            rodando = self._tratar_eventos()

            if self.estado == config.ESTADO_JOGANDO:
                self._atualizar_partida(dt)
            elif self.estado == config.ESTADO_FASE_CONCLUIDA:
                self._avancar_transicao(dt)
            else:
                self.coletaveis.update(dt)
                self.particulas.update(dt)

            self._desenhar()
            pygame.display.flip()

        pygame.quit()
        sys.exit()

    def _tratar_eventos(self):
        """Processa os eventos da janela. Retorna False para encerrar."""
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return False
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    return False
                if (evento.key == pygame.K_SPACE
                        and self.estado == config.ESTADO_MENU):
                    self.iniciar_jogo()
                if (evento.key == pygame.K_r and self.estado in (
                        config.ESTADO_VITORIA, config.ESTADO_GAME_OVER)):
                    self.iniciar_jogo()
        return True

    def _atualizar_partida(self, dt):
        self.tempo += dt
        teclas = pygame.key.get_pressed()
        self.plataformas.update(dt)
        self.grupo_jogador.update(dt, teclas, self.plataformas)
        self.coletaveis.update(dt)
        self.inimigos.update(dt)
        self.particulas.update(dt)

        if self.jogador.acabou_de_pular:
            audio.tocar_pulo()
            efeitos.poeira(self.particulas, self.jogador.hitbox.centerx,
                           self.jogador.hitbox.bottom)
        if self.jogador.acabou_de_pousar:
            efeitos.poeira(self.particulas, self.jogador.hitbox.centerx,
                           self.jogador.hitbox.bottom)

        self._colisao_moedas()
        self._colisao_inimigos()

        if self.estado == config.ESTADO_JOGANDO and len(self.coletaveis) == 0:
            self._proxima_fase()

    def _colisao_moedas(self):
        coletadas = pygame.sprite.spritecollide(
            self.jogador, self.coletaveis, True, collided=_colide_hitbox)
        for moeda in coletadas:
            self.pontos += config.PONTOS_POR_MOEDA
            efeitos.brilho(self.particulas, moeda.rect.centerx,
                           moeda.rect.centery)
        if coletadas:
            audio.tocar_moeda()

    def _colisao_inimigos(self):
        """Pisao por cima derrota o inimigo; contato lateral causa dano."""
        for inimigo in list(self.inimigos):
            if not self.jogador.hitbox.colliderect(inimigo.rect):
                continue
            pisada = (self.jogador.vel_y > 0
                      and self.jogador.hitbox.bottom <= inimigo.rect.centery)
            if pisada:
                inimigo.kill()
                self.jogador.quicar()
                self.pontos += config.PONTOS_INIMIGO
                efeitos.estouro(self.particulas, inimigo.rect.centerx,
                                inimigo.rect.centery, config.COR_INIMIGO)
                audio.tocar_pisao()
            elif self.jogador.levar_dano():
                self.vidas -= 1
                audio.tocar_dano()
                if self.vidas <= 0:
                    self.estado = config.ESTADO_GAME_OVER
                    audio.parar_musica()
                break

    def _proxima_fase(self):
        audio.tocar_fanfarra()
        if self.fase_atual + 1 < config.TOTAL_FASES:
            self.estado = config.ESTADO_FASE_CONCLUIDA
            self._timer_transicao = config.DURACAO_TRANSICAO
        else:
            self.estado = config.ESTADO_VITORIA
            audio.parar_musica()
            self._registrar_recorde()

    def _avancar_transicao(self, dt):
        self.coletaveis.update(dt)
        self.particulas.update(dt)
        self._timer_transicao -= dt
        if self._timer_transicao <= 0:
            self.fase_atual += 1
            self._carregar_fase(self.fase_atual)
            self.estado = config.ESTADO_JOGANDO

    def _registrar_recorde(self):
        self.recorde_novo = (self.melhor_tempo is None
                             or self.tempo < self.melhor_tempo)
        if self.recorde_novo:
            self.melhor_tempo = self.tempo
            recorde.salvar(self.tempo)

    # --- Desenho ----------------------------------------------------------

    def _jogador_oculto(self):
        """True quando o jogador deve piscar (oculto) por estar invulneravel."""
        return (self.jogador.invulneravel
                and int(self.jogador.tempo_invulneravel * 12) % 2 == 0)

    def _desenhar(self):
        self._desenhar_fundo()
        self._desenhar_chao()
        self.plataformas.draw(self.tela)
        self.coletaveis.draw(self.tela)
        self.inimigos.draw(self.tela)
        if not self._jogador_oculto():
            self.grupo_jogador.draw(self.tela)
        self.particulas.draw(self.tela)

        if self.estado == config.ESTADO_MENU:
            self._desenhar_menu()
        else:
            self._desenhar_hud()
            if self.estado == config.ESTADO_FASE_CONCLUIDA:
                self._desenhar_transicao()
            elif self.estado == config.ESTADO_VITORIA:
                self._desenhar_vitoria()
            elif self.estado == config.ESTADO_GAME_OVER:
                self._desenhar_game_over()

    def _desenhar_fundo(self):
        # Parallax: o ceu fica fixo e as nuvens rolam de forma continua.
        self.tela.blit(self.ceu, (0, 0))
        desloc = self.jogador.rect.centerx - config.LARGURA // 2
        base = (self._nuvens_x - desloc * config.FATOR_NUVENS) % config.LARGURA
        self.tela.blit(self.nuvens, (base - config.LARGURA, 0))
        self.tela.blit(self.nuvens, (base, 0))

    def _desenhar_chao(self):
        pygame.draw.rect(self.tela, config.COR_CHAO,
                         (0, config.CHAO_Y, config.LARGURA, config.ALTURA_CHAO))
        pygame.draw.rect(self.tela, config.COR_CHAO_BORDA,
                         (0, config.CHAO_Y, config.LARGURA, 6))

    def _texto(self, texto, fonte, cor, centro):
        imagem = fonte.render(texto, True, cor)
        self.tela.blit(imagem, imagem.get_rect(center=centro))

    def _cobrir_tela(self, alpha):
        """Camada escura semitransparente sobre a tela."""
        capa = pygame.Surface((config.LARGURA, config.ALTURA))
        capa.fill(config.COR_PAINEL)
        capa.set_alpha(alpha)
        self.tela.blit(capa, (0, 0))

    def _painel(self, largura, altura, centro):
        """Cartao arredondado para destacar texto sobre a cena."""
        painel = pygame.Surface((largura, altura), pygame.SRCALPHA)
        retangulo = painel.get_rect()
        pygame.draw.rect(painel, (*config.COR_PAINEL, 220), retangulo,
                         border_radius=18)
        pygame.draw.rect(painel, (*config.COR_DESTAQUE, 130), retangulo,
                         width=3, border_radius=18)
        self.tela.blit(painel, painel.get_rect(center=centro))

    def _desenhar_coracao(self, x, y):
        cor = config.COR_VIDA
        pygame.draw.circle(self.tela, cor, (x + 5, y + 5), 5)
        pygame.draw.circle(self.tela, cor, (x + 13, y + 5), 5)
        pygame.draw.polygon(self.tela, cor,
                            [(x, y + 6), (x + 18, y + 6), (x + 9, y + 17)])

    def _desenhar_hud(self):
        """Painel superior com fase, placar, moedas, tempo e vidas."""
        coletadas = self._total_moedas_fase - len(self.coletaveis)

        painel_e = pygame.Surface((212, 92), pygame.SRCALPHA)
        painel_e.fill((*config.COR_PAINEL, 190))
        self.tela.blit(painel_e, (10, 10))
        linhas = [
            (f"Fase: {self.fase_atual + 1}/{config.TOTAL_FASES}",
             config.COR_BRANCO),
            (f"Pontos: {self.pontos}", config.COR_BRANCO),
            (f"Moedas: {coletadas}/{self._total_moedas_fase}",
             config.COR_DESTAQUE),
        ]
        y = 18
        for texto, cor in linhas:
            self.tela.blit(self.fonte_pequena.render(texto, True, cor),
                           (22, y))
            y += 24

        painel_d = pygame.Surface((200, 70), pygame.SRCALPHA)
        painel_d.fill((*config.COR_PAINEL, 190))
        px = config.LARGURA - 210
        self.tela.blit(painel_d, (px, 10))
        tempo_txt = self.fonte_pequena.render(
            f"Tempo: {formatar_tempo(self.tempo)}", True, config.COR_BRANCO)
        self.tela.blit(tempo_txt, (px + 14, 19))
        for i in range(self.vidas):
            self._desenhar_coracao(px + 14 + i * 27, 46)

    def _desenhar_menu(self):
        self._cobrir_tela(120)
        cx = config.LARGURA // 2
        self._painel(680, 384, (cx, 252))
        self._texto(config.TITULO, self.fonte_grande, config.COR_DESTAQUE,
                    (cx, 120))
        self._texto("Pressione ESPACO para comecar", self.fonte_media,
                    config.COR_BRANCO, (cx, 188))
        instrucoes = [
            "Setas ou A / D : mover      Espaco / W : pular",
            "Pule sobre os inimigos para derrota-los",
            "Colete todas as moedas de cada fase para vencer",
            "Esc : sair",
        ]
        y = 248
        for linha in instrucoes:
            self._texto(linha, self.fonte_pequena, (222, 227, 236), (cx, y))
            y += 30
        if self.melhor_tempo is not None:
            self._texto(f"Melhor tempo: {formatar_tempo(self.melhor_tempo)}",
                        self.fonte_pequena, config.COR_DESTAQUE, (cx, y + 8))

    def _desenhar_transicao(self):
        self._cobrir_tela(140)
        cx, cy = config.LARGURA // 2, config.ALTURA // 2
        self._painel(470, 150, (cx, cy))
        self._texto(f"Fase {self.fase_atual + 1} concluida!",
                    self.fonte_media, config.COR_DESTAQUE, (cx, cy - 16))
        self._texto(f"Preparando a fase {self.fase_atual + 2}...",
                    self.fonte_pequena, config.COR_BRANCO, (cx, cy + 24))

    def _desenhar_vitoria(self):
        self._cobrir_tela(140)
        cx = config.LARGURA // 2
        self._painel(540, 280, (cx, 240))
        self._texto("VOCE VENCEU!", self.fonte_grande, config.COR_DESTAQUE,
                    (cx, 150))
        self._texto(f"Pontuacao: {self.pontos}", self.fonte_media,
                    config.COR_BRANCO, (cx, 210))
        self._texto(f"Tempo: {formatar_tempo(self.tempo)}", self.fonte_media,
                    config.COR_BRANCO, (cx, 248))
        if self.recorde_novo:
            self._texto("NOVO RECORDE!", self.fonte_pequena,
                        config.COR_DESTAQUE, (cx, 286))
        elif self.melhor_tempo is not None:
            self._texto(f"Melhor tempo: {formatar_tempo(self.melhor_tempo)}",
                        self.fonte_pequena, (222, 227, 236), (cx, 286))
        self._texto("Pressione R para jogar de novo", self.fonte_pequena,
                    (222, 227, 236), (cx, 322))

    def _desenhar_game_over(self):
        self._cobrir_tela(150)
        cx = config.LARGURA // 2
        self._painel(500, 220, (cx, 240))
        self._texto("FIM DE JOGO", self.fonte_grande, config.COR_GAME_OVER,
                    (cx, 185))
        self._texto(f"Pontuacao: {self.pontos}", self.fonte_media,
                    config.COR_BRANCO, (cx, 245))
        self._texto("Pressione R para tentar de novo", self.fonte_pequena,
                    (222, 227, 236), (cx, 292))


def main():
    garantir_assets()
    Jogo().executar()


if __name__ == "__main__":
    main()
