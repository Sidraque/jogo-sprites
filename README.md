# Jogo de Sprites Animados

Jogo de plataforma 2D feito em **Python + Pygame**. Um robô controlado pelo
teclado percorre **3 fases**, pula entre plataformas, coleta moedas e enfrenta
inimigos. O jogo tem **menu inicial**, **sistema de vidas**, **cronômetro com
recorde**, **efeitos de partículas**, **som e música**, e telas de **vitória**
e de **derrota**.

Todos os recursos — sprites do robô, da moeda e do inimigo, o cenário, os
efeitos sonoros e a música — são **gerados proceduralmente por código** (Pillow
para as imagens e a biblioteca padrão para o áudio). O projeto não depende de
nenhum arquivo de imagem ou som externo.

## Requisitos

- Python 3.8 ou superior
- [Pygame](https://www.pygame.org/) — interface gráfica, áudio e loop do jogo
- [Pillow](https://python-pillow.org/) — geração das imagens

## Instalação

```bash
cd jogo-sprites
python3 -m pip install -r requirements.txt
```

> **Atenção:** use `python3 -m pip` (ou `pip3`), e não apenas `pip`. Em muitas
> máquinas o comando `pip` aponta para o Python 2, onde o Pygame não funciona.

## Como executar

```bash
python3 main.py
```

Na primeira execução os arquivos de imagem e som são gerados automaticamente
dentro da pasta `assets/`. Para gerá-los manualmente:

```bash
python3 gerar_sprites.py   # imagens
python3 gerar_sons.py      # áudio
```

## Controles

| Tecla                         | Ação                                  |
|-------------------------------|---------------------------------------|
| `Espaço`                      | Começar o jogo (no menu)              |
| Seta ← / →  ou  `A` / `D`     | Mover o personagem                    |
| Seta ↑ , `W`  ou  `Espaço`    | Pular                                 |
| `R`                           | Jogar de novo (na vitória ou derrota) |
| `Esc`                         | Sair do jogo                          |

## Objetivo

Colete **todas as moedas** de cada fase para avançar. Use as plataformas para
alcançá-las. **Pule sobre os inimigos** para derrotá-los — encostar neles de
lado custa uma vida. Ao perder todas as vidas, é fim de jogo. Ao concluir as
3 fases, seu tempo total é comparado ao recorde salvo em `recorde.json`.

## Estrutura dos arquivos

| Arquivo            | Responsabilidade                                          |
|--------------------|-----------------------------------------------------------|
| `config.py`        | Constantes: tela, física, fases, inimigos, cores.         |
| `gerar_sprites.py` | Gera robô, fundo, moeda e inimigo com Pillow.             |
| `gerar_sons.py`    | Gera os efeitos sonoros e a música (biblioteca padrão).   |
| `animacao.py`      | Fatia spritesheets e cicla quadros (classe `Animacao`).   |
| `personagem.py`    | Classe `Jogador`: física, colisões, estados, dano.        |
| `entidades.py`     | Classes `Plataforma`, `Coletavel` e `Inimigo`.            |
| `efeitos.py`       | Sistema de partículas (brilho, poeira, estouro).          |
| `audio.py`         | Carrega e toca os sons e a música.                        |
| `recorde.py`       | Salva e lê o melhor tempo em `recorde.json`.              |
| `main.py`          | Loop do jogo, estados, fases e HUD.                       |
| `teste_fumaca.py`  | Teste automático headless da lógica do jogo.              |
| `assets/`          | Imagens e sons gerados (criados na 1ª execução).          |

## Teste automático

Um teste de fumaça valida a lógica do jogo sem abrir janela (usa o driver de
vídeo "dummy" do SDL):

```bash
python3 teste_fumaca.py
```

Verifica a geração dos assets, o fatiamento dos spritesheets, o movimento, o
pulo (com estado de queda), o pouso em plataformas, a coleta de moedas, a
patrulha dos inimigos, o dano e a invulnerabilidade, as partículas, o recorde e
os limites da tela.
