# D-Sig — manual de funções e regras

Este é o manual do projeto: o que cada função faz, em que condições, e em quantos
milissegundos. É escrito seção por seção, na ordem em que o sinal atravessa o motor —
**DOMÍNIO → ALFA → BETA → GAMA → DELTA → ZETA → menus e tela → persistência** — e cada
seção se fecha quando as três colunas abaixo concordam, ou quando a divergência entre elas
está registrada.

| coluna | de onde vem |
|---|---|
| **o que se espera** | do Daniel. É a intenção, e é a única que não se extrai do código |
| **o que o código faz** | lido no `ferramentas/D-Sig.fonte.gpc`, com a função citada |
| **o que o banco mede** | `ferramentas/medir.py`, em milissegundos, no script publicado |

**A regra deste arquivo: afirmação que nada confere é opinião.** Cada linha daqui ou sai de
uma bateria do `medir.py`, ou de uma verificação do portão, ou está marcada como *em
aberto*. Para repetir a seção 1:

```bash
cd ferramentas && python3 medir.py dominio
```

É o mesmo arquivo nas duas linhas do projeto. Onde um número difere, está dito qual é qual.

---

## 1. DOMÍNIO (PL_HAB)

### 1.1 O que é

**Quatro controles diferentes, mais o nativo.** Um domínio pode ser um jogo — o script de
corrida usa os quatro para quatro jogos — ou quatro situações do mesmo jogo: em GTA, D1 a
pé, D2 no veículo, D3 e D4 para pescar ou andar de bicicleta.

É por isso que **não existe entrelaçamento de condição, função ou resposta entre
domínios**: cada um é um controle inteiro, e não uma camada sobre os outros.

Chamar um domínio o ativa. Chamar outro derruba o ativo e assume. Chamar o domínio ativo
o desliga, e aí o controle fica **como controle sem script**. São quatro controles
configurados e um nativo.

### 1.2 Onde mora

| | |
|---|---|
| no MOD | `SPVAR_A` bits 1-4 — um bit por domínio, independentes |
| no motor | `CurrentMode` (0 a 4), um só, global |
| quem troca | `Ler_Dominios` → `Dom_Duplo` / `Dom_Segurar` → `Switch_Mode` |

Os quatro bits são independentes: **um MOD pode existir em mais de um domínio**, e não há
"todos" implícito — MOD sem bit nenhum não existe em lugar nenhum.

### 1.3 As condições

Um MOD só roda se **as três** valerem (`Run_Instance_v3`, e as três guardas de
`Rodar_Mods`):

1. há domínio ativo — `CurrentMode > 0`;
2. o bit daquele domínio está marcado no MOD;
3. os dois menus estão fechados.

**Medido:** MOD sem domínio nenhum nunca responde, nos quatro. MOD só no D4 responde no D4
e fica **calado** nos outros três — calado, não lento: não há degradação, há ausência.

### 1.4 O comportamento

**O aparelho liga sem domínio nenhum.** `CurrentMode` nasce 0, e nesse estado o controle é
nativo — medido: o destino de um MOD não é escrito, e o `CIRCLE` físico, o dedo no touchpad
e o `SHARE` chegam ao jogo inteiros. **O estado padrão é o controle sem script**, não o D1.

**O domínio liga mais do que os MODs.** Com um domínio ativo, duas utilidades globais
entram em cena sem que nenhum MOD peça:

| utilidade | nasce | o que faz |
|---|---|---|
| `SharTho_Enabled` | **ligada** | o `SHARE` deixa de chegar ao jogo e vira um toque curto no touchpad |
| `FingOff_Enabled` | **desligada** | anularia o dedo apoiado no touchpad (toque e as duas coordenadas) |

As duas se alternam no menu de status. (O comentário do código dizia que a segunda "nasce
ligado"; a declaração diz `FALSE` e o banco confirmou o código. O comentário foi
corrigido.)

**A troca é um reset, não um filtro.** O `Switch_Mode` chama `Reset_Perfil`, que zera o
estado de execução, **trava toda instância até ela passar por repouso** (`Ent_Trava`),
perde as janelas de HOLD e **para as saídas com duração** — toque, vibração, pisca — para
que nada do domínio velho chegue no novo.

Três consequências medidas:

- **O estado não atravessa a troca**, nem num MOD que existe nos dois lados: ligado no D1,
  indo ao D2 e voltando ao D1, ele volta desligado. É a prova do "não há entrelaçamento".
- **Um destino travado é solto na troca**, em 10 ms. Nada fica preso.
- **Um gatilho já segurado na hora da troca não conta.** Precisa soltar e apertar de novo —
  e é isto que impede o próprio `L1` do gesto de troca de disparar um MOD que o use como
  gatilho. O app avisa quando essa colisão existe na configuração.

**Sem domínio o menu de status não abre** (`Menu_Disponivel`). O caminho de volta à
configuração passa por ligar um domínio primeiro.

### 1.5 Os gestos, e a resposta

| domínio | gesto | tempo |
|---|---|---|
| **D1** | `L1` segurado + **duplo clique** no `L3` | janela de **250 ms** (`TIME_SHORT_PRESS`) |
| **D2** | `R1` segurado + duplo clique no `R3` | idem |
| **D3** | `L1` + `L3` **segurados** | **500 ms** (`TIME_HOLD`) |
| **D4** | `R1` + `R3` segurados | idem |

Medido: um clique só não troca nada; duplo clique com 50 ms de pausa troca; com 300 ms de
pausa não troca (a janela é 250); segurar 600 ms cai no D3.

A troca em si responde no mesmo quadro do gesto, e a cor da barra de luz é o indicador
permanente de qual domínio está ativo — azul, vermelho, verde e rosa fracos para D1 a D4,
**apagada quando não há domínio** (`update_leds`).

**O gesto não é consumido:** medido, o jogo recebe o `L1` e os dois cliques do `L3` junto
com a troca. Nada é roubado do controle — e nada é escondido dele.

### 1.6 Em aberto

Três itens que o estudo encontrou e que dependem de decisão, não de medição:

1. **A colisão D1 / D3.** Um duplo clique cujo **segundo aperto não é solto** dispara os
   dois: medido, D1 em 160 ms e D3 em 710 ms. Quem demora meio segundo para soltar troca de
   domínio duas vezes, leva dois resets e para no domínio errado. O mesmo vale para D2/D4.
2. **Duas janelas de duplo clique que não batem:** 250 ms para trocar de domínio e 300 ms
   para o gatilho 2CLK de um MOD. A mão é a mesma. Pela regra 4 do
   [`COMPORTAMENTO.md`](COMPORTAMENTO.md) — tempo que descreve o corpo é global — deveria
   ser um número só, configurável.
3. **D1 e D2 exigem duplo clique; D3 e D4 exigem segurar.** Quem não consegue duplo clique
   perde dois dos quatro domínios, e perde justamente os dois primeiros.
