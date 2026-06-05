"""Teste de fumaca headless: valida a logica do jogo sem abrir uma janela.

Usa o driver de video "dummy" do SDL para rodar sem display.

Execucao:  python3 teste_fumaca.py
"""
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

import config
import efeitos
import recorde
from animacao import cortar_folha
from entidades import Coletavel, Inimigo, Plataforma, PlataformaMovel
from gerar_sons import gerar_todos_sons
from gerar_sprites import gerar_todos_assets
from personagem import Jogador


class TeclasFalsas:
    """Imita pygame.key.get_pressed(): True so para as teclas dadas."""

    def __init__(self, pressionadas=()):
        self._pressionadas = set(pressionadas)

    def __getitem__(self, codigo):
        return codigo in self._pressionadas


def main():
    dt = 1.0 / config.FPS
    sem_plataformas = []

    # 1. Geracao de assets
    gerar_todos_assets()
    gerar_todos_sons()
    for caminho in (config.ARQ_SPRITESHEET, config.ARQ_CEU, config.ARQ_NUVENS,
                    config.ARQ_MOEDA, config.ARQ_INIMIGO, config.ARQ_SOM_PULO,
                    config.ARQ_SOM_MOEDA, config.ARQ_SOM_DANO,
                    config.ARQ_SOM_PISAO, config.ARQ_FANFARRA,
                    config.ARQ_MUSICA):
        assert os.path.exists(caminho), f"asset nao gerado: {caminho}"
    print("[OK] imagens e sons gerados")

    # 2. Configuracao das fases bem formada
    assert config.TOTAL_FASES == len(config.FASES) >= 1
    for fase in config.FASES:
        assert {"plataformas", "moedas", "inimigos"} <= set(fase)
    print(f"[OK] {config.TOTAL_FASES} fases configuradas")

    pygame.init()
    pygame.display.set_mode((config.LARGURA, config.ALTURA))
    folha = pygame.image.load(config.ARQ_SPRITESHEET).convert_alpha()
    folha_moeda = pygame.image.load(config.ARQ_MOEDA).convert_alpha()
    folha_inimigo = pygame.image.load(config.ARQ_INIMIGO).convert_alpha()

    jogador = Jogador(folha)
    grupo = pygame.sprite.GroupSingle(jogador)

    # 3. Spritesheets fatiados na quantidade certa de quadros
    total = sum(len(a.quadros) for a in jogador._animacoes.values())
    assert total == config.TOTAL_QUADROS, \
        f"esperado {config.TOTAL_QUADROS} quadros do robo, obtido {total}"
    quadros_moeda = cortar_folha(folha_moeda, config.TAMANHO_MOEDA,
                                 config.TAMANHO_MOEDA)
    quadros_inimigo = cortar_folha(folha_inimigo, config.TAMANHO_INIMIGO,
                                   config.TAMANHO_INIMIGO)
    assert len(quadros_moeda) == config.QUADROS_MOEDA
    assert len(quadros_inimigo) == config.QUADROS_INIMIGO
    print("[OK] spritesheets fatiados corretamente")

    # 4. Andar para os dois lados
    x_inicial = jogador.rect.x
    for _ in range(30):
        grupo.update(dt, TeclasFalsas([pygame.K_RIGHT]), sem_plataformas)
    assert jogador.rect.x > x_inicial and not jogador.virado_esquerda
    assert jogador.estado == "andando"
    x_antes = jogador.rect.x
    for _ in range(30):
        grupo.update(dt, TeclasFalsas([pygame.K_a]), sem_plataformas)
    assert jogador.rect.x < x_antes and jogador.virado_esquerda
    print("[OK] andar e virar de lado")

    # 5. Pular: sobe, passa pelo estado 'caindo' e volta ao chao
    jogador.reiniciar()
    grupo.update(dt, TeclasFalsas([pygame.K_SPACE]), sem_plataformas)
    assert jogador.acabou_de_pular, "a flag de pulo deveria estar ativa"
    assert jogador.estado == "pulando"
    viu_caindo = False
    for _ in range(200):
        grupo.update(dt, TeclasFalsas(), sem_plataformas)
        if jogador.estado == "caindo":
            viu_caindo = True
        if jogador.no_chao:
            break
    assert viu_caindo, "o estado 'caindo' nao apareceu durante a descida"
    assert jogador.no_chao, "personagem deveria ter retornado ao chao"
    print("[OK] pulo: sobe, cai e pousa")

    # 6. Pousar sobre uma plataforma
    plataforma = Plataforma(0, 300, config.LARGURA, 22)
    jogador.reiniciar()
    jogador._x, jogador._y = 360.0, float(300 - jogador.hitbox.height - 60)
    jogador.vel_y = 0.0
    for _ in range(180):
        grupo.update(dt, TeclasFalsas(), [plataforma])
        if jogador.no_chao:
            break
    assert jogador.no_chao and jogador.hitbox.bottom <= 302, \
        "personagem nao pousou sobre a plataforma"
    print("[OK] pousar sobre uma plataforma")

    # 6b. Plataforma movel carrega o jogador
    movel = PlataformaMovel(200, 300, 160, 20, "h", 120, 80)
    jogador.reiniciar()
    jogador._x = 240.0
    jogador._y = float(300 - jogador.hitbox.height)
    jogador.vel_y = 0.0
    for _ in range(5):
        movel.update(dt)
        grupo.update(dt, TeclasFalsas(), [movel])
    assert jogador.plataforma_atual is movel, \
        "o jogador nao reconheceu a plataforma movel"
    x_antes = jogador.hitbox.x
    for _ in range(30):
        movel.update(dt)
        grupo.update(dt, TeclasFalsas(), [movel])
    assert jogador.hitbox.x != x_antes, \
        "o jogador nao foi carregado pela plataforma movel"
    assert jogador.no_chao, "o jogador deveria continuar sobre a plataforma"
    print("[OK] plataforma movel carrega o jogador")

    # 7. Coletar uma moeda
    jogador.reiniciar()
    moeda = Coletavel(jogador.hitbox.centerx, jogador.hitbox.centery,
                      quadros_moeda)
    coletaveis = pygame.sprite.Group(moeda)
    coletadas = pygame.sprite.spritecollide(
        jogador, coletaveis, True,
        collided=lambda j, c: j.hitbox.colliderect(c.rect))
    assert len(coletadas) == 1 and len(coletaveis) == 0
    print("[OK] coletar uma moeda")

    # 8. Inimigo patrulha entre os limites e inverte a direcao
    inimigo = Inimigo(100, 300, config.CHAO_Y, quadros_inimigo)
    direcoes = set()
    for _ in range(260):
        inimigo.update(dt)
        direcoes.add(inimigo.direcao)
        assert inimigo.rect.left >= 100 and inimigo.rect.right <= 300
    assert direcoes == {1, -1}, "o inimigo nao inverteu a direcao"
    print("[OK] inimigo patrulha e inverte a direcao")

    # 9. Dano e invulnerabilidade
    jogador.reiniciar()
    assert not jogador.invulneravel
    assert jogador.levar_dano(), "o dano deveria ter sido aplicado"
    assert jogador.invulneravel
    assert not jogador.levar_dano(), "nao deveria sofrer dano invulneravel"
    quadros_espera = int(config.DURACAO_INVULNERAVEL / dt) + 5
    for _ in range(quadros_espera):
        grupo.update(dt, TeclasFalsas(), sem_plataformas)
    assert not jogador.invulneravel, "a invulnerabilidade nao terminou"
    print("[OK] dano e invulnerabilidade temporaria")

    # 10. Particulas surgem e desaparecem com o tempo
    particulas = pygame.sprite.Group()
    efeitos.brilho(particulas, 100, 100)
    assert len(particulas) > 0, "nenhuma particula foi criada"
    for _ in range(90):
        particulas.update(dt)
    assert len(particulas) == 0, "as particulas deveriam ter desaparecido"
    print("[OK] particulas surgem e desaparecem")

    # 11. Recorde: gravar e ler de volta
    anterior = recorde.carregar()
    recorde.salvar(123.45)
    assert recorde.carregar() == 123.45, "o recorde nao foi lido corretamente"
    if anterior is None:
        os.remove(config.ARQ_RECORDE)
    else:
        recorde.salvar(anterior)
    print("[OK] recorde gravado e lido")

    # 12. Respeitar o limite da tela
    jogador.reiniciar()
    for _ in range(600):
        grupo.update(dt, TeclasFalsas([pygame.K_RIGHT]), sem_plataformas)
    assert jogador.hitbox.right <= config.LARGURA, "passou da borda direita"
    print("[OK] respeita a borda da tela")

    pygame.quit()
    print("\nTodos os testes de fumaca passaram com sucesso.")


if __name__ == "__main__":
    main()
