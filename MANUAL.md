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

---

## 2. ALFA (a fonte)

Para repetir esta seção: `cd ferramentas && python3 medir.py alfa`. Medida nas duas
linhas, **as 64 linhas de saída são idênticas**.

### 2.1 O que é

**ALFA é a fonte do sinal** — de onde vem o que o MOD vai responder. São 23 opções (`---`,
touch, os quatro eixos, os dois gatilhos, os botões) mais o campo **ATIVO/PASSIVO**.

O ALFA pode estar vazio, e aí a fonte é outra. **São três casos, e só três:**

| caso | quem é a fonte | medido |
|---|---|---|
| tem ALFA | o eixo/gatilho/botão escolhido | `LY=70 → RY=70`, no mesmo quadro |
| sem ALFA, com GAMA que liga | **o GAMA** | HOLD no CIRCLE → o destino espelha o botão |
| sem ALFA e sem GAMA que liga | **o DELTA do alvo do ZETA ASSOC** | sobe 10 ms após o anfitrião |

Em **todos os três**, o BETA é o condicionador da resposta do DELTA (§2.5).

### 2.2 Onde mora

| | |
|---|---|
| a fonte | `SPVAR_A`, lida por `Get_Fonte_Tipo` / `Get_Fonte_Num` |
| ATIVO/PASSIVO | `SPVAR_A` bit `SHIFT_FONTE_PASSIVO = 10` |
| o DELAY | 2 bits em `SHIFT_DELAY` — 4 valores: OFF, 300, 700, 1200 ms |
| quem lê | `Run_Instance_v3`, e `Suprime_Fonte` / `Suprime_Gatilhos` para o PASSIVO |

### 2.3 O órfão

Um MOD **sem ALFA e sem GAMA que ligue** não tem como subir por conta própria. Ele é
adotado pelo alvo do seu **ZETA ASSOC**, e é obrigatório ter um: medido, o mesmo MOD sem
relação nenhuma **nunca sobe**.

`Adotar_Orfao(m)` tem quatro guardas, nesta ordem, e a terceira é a que responde:

```c
if(Get_Fonte_Tipo(m) != FONTE_NENHUMA) return;   // tem ALFA: não é órfão
if(Tem_Gatilho_Estado(m)) return;                // tem GAMA que liga: não é órfão
Work_A = Get_F1_Assoc(m);  if(!Work_A) return;   // SÓ o ASSOC adota
Work_A = Work_A & Mod_Apto;                      // e o alvo tem de estar no domínio ativo
```

Medido, com um MOD órfão apontado para um anfitrião:

| relação ZETA no órfão | o órfão sobe? |
|---|---|
| **ASSOC** | sim, 10 ms depois do anfitrião |
| EXCL | não |
| BLOQ | não |
| nenhuma | não |

**Os 10 ms não são atraso de adoção: é a volta.** O órfão segue a *resposta* do alvo
(`Bloq_Snap_Resp`), não a ativação dele, e a resposta do quadro só fica pronta no fim do
`Run_Pipeline`. Ele sobe na **borda** dessa resposta — de pé neste quadro e não no
anterior.

**"Sem GAMA" quer dizer "sem GAMA que LIGUE".** Um gatilho marcado FINALIZA não liga nada
(`Gatilho_Alterna_G` devolve 0), logo não conta como gatilho de estado, e o MOD volta a ser
órfão. Medido:

| MOD com TOGGLE no SQUARE | ligado pelo próprio botão | adotado pelo ASSOC |
|---|---|---|
| modo **ALTERNA** | sim (alterna a cada batida) | **não** |
| modo **FINALIZA** | **nunca sobe** | **sim**, 10 ms após o anfitrião |

É o MOD_03 do futebol, que ficava inerte antes da v7a — o gatilho não ligava por ser
FINALIZA e o ASSOC não o adotava por ele "ter GAMA".

### 2.4 ATIVO / PASSIVO

O campo não fala do MOD: fala da **fonte**. ATIVO = presença física, o sinal da fonte chega
ao jogo. PASSIVO = sinal suprimido.

| configuração | o que chega ao jogo | medido |
|---|---|---|
| gatilho L2, ATIVO | o L2 **e** a resposta | `L2=80` e `RY=80` |
| gatilho L2, PASSIVO | só a resposta | **o L2 não aparece**, `RY=80` |
| botão CROSS, ATIVO | o CROSS e a resposta | `CR=100` e `RY=100` |
| botão CROSS, PASSIVO | só a resposta | **o CROSS não aparece** |
| **sem ALFA**, ATIVO | o botão do GAMA e a resposta | `CI=100` e `SQ=100` |
| **sem ALFA**, PASSIVO | só a resposta | **o CIRCLE não aparece** |

As duas últimas linhas são a parte que mais se esquece: **com a fonte em `---` o campo
continua valendo, e é ele que decide se os botões do GAMA chegam ao jogo.**
`Suprime_Gatilhos(num)` zera os cinco — BLOK, 2CLK, TOGGLE, HOLD e AFTER —, e é chamada em
três pontos do `Run_Instance_v3`, incluindo **dentro da trava de entrada**: travada, a
instância não detecta nem responde, mas ainda suprime, senão o botão vazaria para o jogo
justamente quando o MOD está em silêncio.

**A fonte que é também o destino.** Medido com ALFA L2, destino L2, THR_IN 50, MULT x1.5:

| entrada no L2 | ATIVO | PASSIVO |
|---|---|---|
| 30 (fora da zona) | **30** — passa cru | **0** — suprimido |
| 80 (dentro) | 100 (80 × 1,5 saturado) | 100 |

É a frase "fora da subordinação o sinal passa normalmente", medida. E ela é exata por um
motivo mecânico: **fora da zona nenhum DELTA escreve naquele botão**, e o que não se
escreve fica sendo o físico. Em PASSIVO a supressão escreve 0, então fora da zona não chega
nada.

### 2.5 O BETA condiciona os três casos

Medido, com a mesma entrada e três MULTs:

| | x0.5 | x1.0 | x1.9 |
|---|---|---|---|
| com ALFA (LY em 50) | 25 | 50 | 95 |
| sem ALFA (o GAMA é a fonte) | 50 | 100 | 100 |
| órfão adotado por ASSOC | 50 | 100 | 100 |

As duas últimas linhas dizem uma coisa que a tela não diz: **sem fonte não há valor a
multiplicar, e o MULT passa a ser a amplitude.** Então x1.0 e x1.9 saem iguais — ambos
saturam em 100 — e quem configura x1.9 num MOD sem ALFA não está pedindo nada que o x1.0 já
não faça. O DIR continua valendo normalmente: medido, o órfão com DIR negativo sai −100.

### 2.6 O DELAY

**O DELAY é o atraso da resposta do DELTA, contado do momento em que a fonte sobe.**
Confirmado, e com o mesmo erro em todos os casos:

| | tela | medido | erro |
|---|---|---|---|
| com ALFA | 300 ms | 290 ms | **−10 ms** |
| com ALFA | 700 ms | 690 ms | −10 ms |
| com ALFA | 1200 ms | 1190 ms | −10 ms |
| sem ALFA (GAMA é a fonte) | 300 ms | 290 ms | −10 ms |
| sem ALFA | 700 ms | 690 ms | −10 ms |

Os −10 ms são o **item 2 do plano** do [`COMPORTAMENTO.md`](COMPORTAMENTO.md), e a causa é
uma linha: `Delay_Passou` arma com `Set_Dly(...)` e no **mesmo quadro** faz
`Work_N - get_rtime()`, então o prazo nasce com um quadro já andado. É a regra 1 — *um
prazo não conta o quadro em que arma* — aplicada ao contrário.

Três coisas que o DELAY **não** faz, e que valem estar escritas:

1. **Não atrasa a descida.** Medido com TOGGLE + DELAY 300 ms e duas batidas: sobe em
   290 ms, cai em 520 ms — no quadro da segunda batida, sem atraso nenhum.
2. **Com ALFA, exige a fonte de pé até o prazo.** Toque de 80 ms com DELAY 300 ms: a
   resposta **nunca sobe**. Solte antes e o prazo morre.
3. **Sem ALFA, não exige nada de pé.** O mesmo DELAY 300 ms num TOGGLE sobe em 290 ms
   depois de um toque de 20 ms — porque ali quem está de pé é o *estado* que o gatilho
   ligou, não o dedo. É a observação do modelo ("o GAMA assume a fonte com as condições
   Modo e Delay"), e a diferença entre os dois casos é consequência, não escolha.

### 2.7 Em aberto

1. **x1.9 e x1.0 são indistinguíveis sem ALFA** (§2.5). Ou a tela avisa, ou o campo some
   quando não há fonte — hoje ele aceita uma configuração que não tem efeito.
2. **O −10 ms do DELAY** (§2.6). Item 2 do plano, ainda sem decisão.
3. **O ATIVO/PASSIVO num MOD sem ALFA fala do GAMA**, mas na tela ele continua no bloco da
   fonte, que está vazia. É a configuração mais útil do campo e a mais escondida.

---

## 3. BETA (as condições)

Para repetir esta seção: `cd ferramentas && python3 medir.py beta`. Medida nas duas linhas,
saída idêntica.

### 3.1 O que é

**O BETA são as condições que a fonte estabelece para o DELTA.** Ele não descreve o MOD nem
a resposta: descreve **a fonte**, e é por isso que ele existe em todos os casos em que
existe uma fonte — com ALFA, sem ALFA, e no órfão.

A regra que organiza a seção inteira, e que é a decisão do Daniel:

> **ALFA e GAMA são absolutamente a mesma coisa.** Só deixam de ser a mesma coisa quando
> estão atuando juntas.

Os dois são fonte de sinal. O BETA condiciona **a fonte**, não o campo da tela em que ela
foi configurada. Daí a consequência direta: *mesmo não tendo ALFA, os GAMAs herdam esse
potencial* — e um GAMA em eixo ou gatilho tem as condições do eixo ou do gatilho. Até a
1.0.11/1.0.33 não tinha (§3.6).

O Daniel depois precisou o "absolutamente", e a precisão é o que abre a seção 4: *"preciso
assumir que não é exatamente por absolutamente, mas por princípios bem comuns"*. Os
princípios comuns estão em §4.1; o que não é comum — **o ALFA dá sinal na entrada, o GAMA na
borda** — está em §4.4.

### 3.2 Onde mora

| | |
|---|---|
| MULT e DIR | `SHIFT_COND_PACK`, 6 bits, empacotados: `pack = MULT * 3 + DIR` (0..56) |
| THR_IN e THR_OUT | `SHIFT_COND_THR = 6`, 9 bits: `pack = THR_IN * 20 + THR_OUT` |
| quem aplica a zona | `Zona_Ativa_Fonte(num)` |
| quem aplica o ganho | o DELTA, por categoria de destino |

O empacotamento é o que mantém o registro em 96 bits. **Não há bit livre**, e qualquer campo
novo no BETA sai de outro.

### 3.3 Os quatro campos, medidos

Entrada no `LY`, destino `RY`, DIRECT. A tabela é o que sai para o jogo:

| entrada | 0 | 10 | 25 | 50 | 75 | 100 | −50 | −100 |
|---|---|---|---|---|---|---|---|---|
| **MULT x0.1** | 0 | 1 | 2 | 5 | 7 | 10 | −5 | −10 |
| x0.5 | 0 | 5 | 12 | 25 | 37 | 50 | −25 | −50 |
| x1.0 | 0 | 10 | 25 | 50 | 75 | 100 | −50 | −100 |
| x1.9 | 0 | 19 | 47 | 95 | 100 | 100 | −95 | −100 |
| **THR ≥ 5** | 0 | 10 | 25 | 50 | 75 | 100 | −50 | −100 |
| ≥ 20 | 0 | **0** | 25 | 50 | 75 | 100 | −50 | −100 |
| ≥ 50 | 0 | **0** | **0** | 50 | 75 | 100 | −50 | −100 |
| **20 a 60** | 0 | 0 | 25 | 50 | **0** | **0** | −50 | **0** |
| **DIR NEG** | 0 | 0 | 0 | 0 | 0 | 0 | −50 | −100 |
| ABS | 0 | 10 | 25 | 50 | 75 | 100 | −50 | −100 |
| POS | 0 | 10 | 25 | 50 | 75 | 100 | **0** | **0** |

Três coisas que a tabela diz e a tela não:

1. **O ganho satura em ±100.** x1.9 em 75 sai 100, igual a x1.0 em 100. O limite é do eixo,
   não do MULT.
2. **O threshold compara o módulo.** `abs(Work_A)` — por isso `≥ 50` deixa passar −50 e
   −100 na linha do DIR ABS.
3. **A janela se inverte.** Com `THR_IN > THR_OUT` ela vira uma janela de *exclusão*: ativa
   fora da faixa em vez de dentro. É comportamento do `Zona_Ativa_Fonte`, não acidente — o
   terceiro ramo do `if` existe para isso.

### 3.4 Por categoria de fonte

| categoria | MULT | THR_IN | THR_OUT | DIR | quem |
|---|---|---|---|---|---|
| **eixo** | sim | sim | sim | **sim** | `TOUCH_X`, `TOUCH_Y`, `LX`, `LY`, `RX`, `RY` |
| **gatilho** | sim | sim | sim | não | `L2`, `R2` |
| **botão** | — | — | — | — | os 16 digitais: a zona é "apertado" |
| **sem fonte** | sim (amplitude) | — | — | sim (sinal) | `---` |

Na **1.0.10** (**1.0.32** na linha antiga) os eixos do touchpad entraram no `CAT_EIXO`, por
decisão sua nesta análise. Antes havia uma categoria `CAT_TOUCH` que lhes dava só o MULT, e
ela nunca descreveu o motor: o `THR_IN` e o `THR_OUT` **sempre** funcionaram no touch —
eles caem no ramo comum do `Zona_Ativa_Fonte`, não no de botão. O único campo que de fato
faltava era o `DIR`. Medido depois da mudança, as quatro linhas de `TOUCH_X` ficaram
**idênticas** às de `LY`.

`L2` e `R2` ficam sem o DIR de propósito, e o motivo está no código: gatilho nunca é
negativo.

### 3.5 Sem fonte: o MULT é amplitude e o DIR é sinal

Quando não há valor a multiplicar, **o DELTA assume a multiplicação e a direção para si**.
Medido:

| | x0.5 | x1.0 | x1.9 |
|---|---|---|---|
| com ALFA (`LY` em 50) | 25 | 50 | 95 |
| sem ALFA (o GAMA é a fonte) | 50 | 100 | 100 |
| órfão adotado por ASSOC | 50 | 100 | 100 |

E o DIR do órfão sai como sinal: `−100` com DIR NEG, `100` com POS. O THR_IN e o THR_OUT
não aparecem na tela nesse caso, e a razão é exata: eles comparam a fonte com uma janela, e
ali não há fonte a comparar.

### 3.6 A mesma fonte nos dois campos

**Consertado na 1.0.11** (1.0.33 na linha antiga). O que segue é o que havia antes, porque
é o que explica a mudança — e o quadro final está no fim da seção.

Até a 1.0.10, um GAMA em `L2` ou `R2` **não** tinha o BETA que um ALFA em `L2`/`R2` tem, e
os três campos divergiam de três maneiras diferentes. Medido, com o mesmo BETA escrito nos
dois casos:

| campo escrito | como **ALFA** em L2 | como **GAMA** em L2 |
|---|---|---|
| **MULT x0.5**, L2 em 20 / 50 / 100 | 10 / 25 / 50 — **ganho** sobre o valor | 50 / 50 / 50 — **amplitude** fixa |
| **THR_IN 50**, L2 em 5 | não responde | **liga** (e liga até com L2 = 1) |
| **janela 20 a 60**, L2 em 80 | sai da zona, a resposta cai | fica ligado |
| o que o app oferece | categoria `gatilho`: MULT, THR_IN, THR_OUT | categoria `nenhuma`: MULT e SINAL |

A causa é uma só: **o gatilho não enxerga a força, só o zero/não-zero.** `event_press` no
GPC é *"valor diferente de zero e antes era zero"*. Confirmado por um segundo caminho: um
GAMA HOLD de 300 ms no L2 sobe no **mesmo instante** com o L2 em 5 e com o L2 em 80.

E o `THR_IN` está **gravado no registro** (`tin = 10`) mesmo no caso do GAMA — o dado existe
e ninguém o lê. **Um toque de 1% no L2 liga o MOD hoje.**

**Mas isso vale só quando o GAMA É a fonte.** Com ALFA e GAMA no mesmo `L2`, atuando juntas,
o THR_IN volta a valer:

| ALFA L2 com THR_IN 50, GAMA TOGGLE no mesmo L2 | |
|---|---|
| L2 = 5 | nada |
| L2 = 30 | nada |
| L2 = 80 | responde, 80 |

O motivo está no `Gatilho_Alterna_G`: havendo fonte, o gatilho **só finaliza** — quem liga é
a zona do ALFA, e a zona obedece ao BETA. É a frase do Daniel medida nos dois sentidos: ALFA
e GAMA são a mesma coisa, e só deixam de ser quando atuam juntas.

#### O que a 1.0.11 mudou

Pela regra de §3.1 a divergência era uma assimetria, não uma escolha. O gatilho analógico
passou a **ser** a fonte quando não há ALFA, e a obedecer à mesma zona. Medido depois:

| GAMA TOGGLE em L2, sem ALFA, `THR_IN 50` | antes | depois |
|---|---|---|
| L2 = 1 | liga | **não liga** |
| L2 = 20 | liga | **não liga** |
| L2 = 45 | liga | **não liga** |
| L2 = 50 | liga | liga |
| L2 = 80 | liga | liga |

E o `THR_OUT` passou a fechar a janela: com `20 a 60`, o L2 em 10 não liga, em 40 liga, em
80 não liga.

Três invariantes que a mudança **não** podia tocar, e não tocou:

1. **Com ALFA, nada muda** — o BETA é do ALFA e o gatilho só finaliza. Medido: `L2 = 5` e
   `30` não fazem nada, `80` responde, igual a antes.
2. **Gatilho digital ignora o limiar.** Um `THR_IN 50` num GAMA no CIRCLE não impede nada —
   botão não tem força.
3. **Um MOD com gatilhos nos dois analógicos** funciona com os dois independentes. É por
   isso que as máscaras de borda são duas: o MOD_07 do GPs e Rally e o MOD_11 do GTA VI
   fazem isso hoje.

Como se consertou, em três pontos de passagem: `Gat_Zona_Abrir(num)` no **alto** do
`Run_Instance_v3` (antes de qualquer retorno antecipado, senão um retorno pelo `Ent_Trava`
deixaria a borda velha de pé); `G_Ler` devolvendo 0 fora da zona; e `G_Press` usando a
**borda da zona** em lugar da borda física, porque `event_press` dispara em "valor ≠ 0" e o
que interessa é "entrou na zona". Custo: nove inteiros, nenhum por MOD, menos os dois que
saíram — saldo de sete. E a regra da zona passou a existir **uma vez** (`Zona_Thr`), usada
pela fonte e pelos gatilhos.

O `MULT` continua sendo **amplitude** no caso sem ALFA, não ganho: os 6 MODs da biblioteca
afetados são todos `STATIC x1.0`, e virar ganho faria a resposta seguir a força — um STATIC
deixaria de ser estático. É também o que o modelo do Daniel diz do caso sem fonte.

#### O limite que ficou, por decisão

**O relógio do HOLD começa no toque físico, não na zona.** Medido, HOLD em L2 com `APÓS
50 ms` e `THR_IN 50`:

| | |
|---|---|
| aperta direto em 80 | liga em 50 ms — correto |
| descansa em 20 por 500 ms, depois 80 | **liga em 500 ms**, no quadro em que a zona abriu |

O limiar impediu o disparo enquanto a força era baixa, mas não reiniciou o relógio quando
ela subiu: `get_ptime` conta desde o toque leve. Para uma mão que descansa no gatilho antes
de apertar, o HOLD vira instantâneo.

Consertar custaria **30 inteiros** — um por MOD, e só um, porque o `G_Ptime` é usado apenas
pelo HOLD e um MOD tem um HOLD só — mais um par de árvores `Get_`/`Set_`, levando a linha
RAM de 634 para cerca de 664 das 1.024 variáveis.

> **Decisão do Daniel, 05/12/2026: fica como está.** Medido o custo contra o benefício, não
> paga. É um limite conhecido, escrito, e não um defeito esquecido.

O que existe sem gastar nada, para quem precisar: os outros quatro gatilhos — **BLOK, 2CLK,
TOGGLE e AFTER** — ficaram inteiramente protegidos pela zona. Conferido no código, não
suposto: `G_Ptime` é chamado só pelo `Gatilho_HPHOLD_v3`, e `Ptime_Btn` só pelo `G_Ptime`.
Um MOD onde o descanso no gatilho incomoda pode trocar o HOLD por um TOGGLE com `THR_IN`,
ou levar o HOLD para um botão digital. A limitação é do HOLD analógico, e só dele.

E no **AFTER**, que conta da soltura, **sair da zona passou a ser a soltura.** Medido, AFTER
em L2 com `THR_IN 50` e 500 ms:

| | |
|---|---|
| sobe a 80, solta de vez em 60 ms | liga em 560 ms |
| sobe a 80, **cai para 20** em 60 ms — o dedo continua no gatilho | liga em 560 ms |
| só 20, nunca entra na zona | **não liga** |

As duas primeiras linhas são o que se quer: aliviar a força vale como soltar. A terceira
também: quem nunca entrou na zona não arma nada, porque não houve soltura de nada.

### 3.7 O repouso — uma condição de zona que não é campo nenhum

Duas condições governam a zona sem aparecer em campo algum do BETA.

**O domínio é inviolável, e isso vale para o PASSIVO.** MOD só no D1, fonte `L2` em PASSIVO:

| | o L2 que chega ao jogo | a resposta |
|---|---|---|
| sem domínio nenhum | **80** — chega inteiro | não sobe |
| com o D2 ativo | **80** — chega inteiro | não sobe |
| com o D1 ativo | 0 — suprimido | 80 |

Fora do seu domínio o MOD **não suprime, não responde, não existe**. O `Rodar_Mods` tem uma
linha para isso: `if(CurrentMode == 0 || MenuLevel > 0 || MenuDin > 0) return;`

**E depois de uma troca, nada opera até passar por repouso** (`Ent_Trava`, v3z1): fonte fora
da zona e nenhum botão de gatilho apertado. Medido com a fonte **já de pé** no instante da
troca: o `L2` sai suprimido e a resposta **não sobe** — a instância travada ainda suprime,
senão o botão vazaria para o jogo, mas não detecta nem responde. Soltar e apertar de novo a
libera.

### 3.8 Em aberto

1. **`THR_IN = 0` cala o MOD** em eixo e em gatilho, e não é o que o app promete. A zona
   fica ativa desde o boot, o `Religa_Fonte` só religa na **borda** de entrada, e sem borda
   as respostas nunca voltam. Botão escapa porque a zona dele é "apertado". É o item 1 do
   plano do [`COMPORTAMENTO.md`](COMPORTAMENTO.md), e 0 dos 140 MODs da biblioteca o usa.
2. ~~O relógio do HOLD na zona~~ — **decidido em 05/12/2026: fica como está** (§3.6). Os
   outros quatro gatilhos estão protegidos; a limitação é do HOLD analógico.
3. **O x1.9 sem ALFA não se distingue do x1.0** (§3.5): ambos saturam em 100.
4. **A saturação não avisa.** Medido, o ponto em que a saída trava em 100: entrada **53**
   no x1.9, **67** no x1.5, **100** no x1.0. No x1.9, 48 dos 100 valores de entrada saem
   iguais — e a tela não diz onde isso começa.

---

## 4. GAMA (os gatilhos)

Para repetir esta seção: `cd ferramentas && python3 medir.py gama`. Medida nas duas linhas,
saída idêntica.

### 4.1 O que é

**O GAMA é o acionamento por comportamento.** Onde o ALFA é um valor que entra numa zona, o
GAMA é um *gesto* — um duplo-clique, um toque, uma segurada, uma soltura.

O modelo do Daniel, nas palavras dele, e é o que organiza toda a seção:

> Quando digo que GAMA e ALFA são absolutamente a mesma coisa, preciso assumir que não é
> exatamente por *absolutamente*, mas por **princípios bem comuns**.

E os princípios comuns são dois, enunciados por ele assim:

1. **Quando só se tem ALFA, as condições — MODO, DELAY e BETA — são integralmente do ALFA.
   Quando só se tem GAMA, as mesmas três são do GAMA.** Sozinho, cada um *é* a fonte.
2. **Quando os dois estão no mesmo MOD, eles param de ser a mesma coisa:** o GAMA vira uma
   **chave** de ativação/desativação do ALFA (modo ALTERNA) ou um **finalizador** (modo
   FINALIZA), e MODO, DELAY e BETA passam a ser **só do ALFA**.

Nove afirmações saíram desse modelo e foram medidas uma por uma. Oito batiam com o código
na primeira medição. Duas não batiam e foram corrigidas: a 9 na 1.0.12/1.0.34 e a 4 na
1.0.13/1.0.35.

| | afirmação | estado |
|---|---|---|
| 1 | só ALFA: MODO, DELAY e BETA são do ALFA | confere (§2.4, §2.6, §3) |
| 2 | só GAMA: os mesmos três são do GAMA | confere (§4.5) |
| 3 | ALFA dá sinal **na entrada**; GAMA **na borda** — exceto HOLD APÓS e BLOK | confere (§4.4) |
| 4 | juntos: o GAMA é **chave** do ALFA em ALTERNA | **corrigido na 1.0.13/1.0.35** (§4.6) |
| 5 | juntos: MODO, DELAY e BETA só se aplicam ao ALFA | confere (§4.6) |
| 6 | só GAMA: ele **é** a fonte | confere (§4.5) |
| 7 | só GAMA: vários GAMAs como finalizadores no mesmo MOD | confere (§4.7) |
| 8 | só GAMA: o DELTA responde **de imediato** à borda que liga | confere (§4.3) |
| 9 | GAMA marcado só para finalizar deve **só** finalizar | **corrigido na 1.0.12/1.0.34** (§4.6) |

### 4.2 Onde mora

| | |
|---|---|
| o botão de cada gatilho | `SHIFT_GAT_*` no registro de 96 bits, 5 bits cada (0 = nenhum, 1–16 = botão + 1) |
| o tempo do HOLD e o modo APÓS/ATÉ | no registro, com a tabela `THOLD` |
| o tempo do AFTER | `SHIFT_AFTER_TMP`, 3 bits |
| **o modo ALTERNA/FINALIZA** | **fora do registro:** bits 0–3 da palavra `Fin_nn`, semeada por `Zeta_Fin()` |
| **o VE** | **fora do registro:** bits 4–7 da mesma palavra (`SHIFT_VE`) |
| **o botão do BLOK** | **fora do registro:** semeado por `Zeta_Blk()` |
| quem decide ALTERNA x FINALIZA | `Gatilho_Alterna_G(num, g)` |
| quem conta se o MOD tem chave | `Tem_Gatilho_Estado(num)` |
| quem vira a chave | `Toggle_Inst(num)` → `Inst_Ativa` |
| quem desliga e suprime | `Resp_Off_Desligar(num)` |
| quem religa pelo ALFA | `Religa_Fonte(num)` |

Três coisas do GAMA **não vivem nas três SPVARs** — o modo, o VE e o botão do BLOK — porque
`Zeta_Um` já usa os quatro parâmetros que o projeto se permite. Elas são reaplicadas a cada
boot pelo `Config_Zeta()`, e **um banco de medição que não as semeia mede ALTERNA onde a
tela diz FINALIZA**. Foi o que aconteceu aqui, e as ordens `F` e `L` do banco existem por
causa disso.

### 4.3 Os cinco gestos, medidos

O DELTA é STATIC para a subida ser inequívoca. **"0 ms" quer dizer no mesmo quadro do
gesto** — o quadro é de 10 ms.

**TOGGLE — na borda do aperto.** Um quadro basta; segurar não muda nada.

| aperto de | 10 ms | 20 ms | 40 ms | 1000 ms |
|---|---|---|---|---|
| sobe em | 0 ms | 0 ms | 0 ms | 0 ms |

**HOLD "APÓS" — N ms depois do aperto, e não dispara se soltar antes.** Erro zero em toda a
tabela:

| idx | 0 | 5 | 25 | 39 | 55 | 62 |
|---|---|---|---|---|---|---|
| pedido | 50 ms | 100 ms | 300 ms | 1000 ms | 2600 ms | 4000 ms |
| medido | 50 | 100 | 300 | 1000 | 2600 | 4000 |

Soltar em 300 ms um pedido de 350: **não dispara**.

**HOLD "ATÉ" — na soltura, se ela vier dentro do prazo.** Pedido de 350 ms:

| soltou em | 50 | 200 | 340 | 350 | 360 | 600 |
|---|---|---|---|---|---|---|
| sobe em | 50 | 200 | 340 | 350 | **não** | **não** |

**2CLK — na borda do segundo aperto, se ele vier dentro da janela.** Do primeiro aperto ao
segundo, o primeiro total que falha é **300 ms**. Esta é **a única janela de tempo do D-Sig
que não é configurável**: 300 ms escritos à mão no `BTN_FN_Duplo_v3`, menos um quadro de
contagem.

**AFTER — N ms depois da soltura, invariante à duração do aperto.** Erro zero nos oito:

| idx | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|---|
| pedido | 50 | 100 | 150 | 200 | 300 | 500 | 1000 | 2000 |
| da soltura | 50 | 100 | 150 | 200 | 300 | 500 | 1000 | 2000 |

Sobre a afirmação 8 — *a resposta do DELTA deve vir de imediato à borda do GAMA que liga, e
na entrada do HOLD APÓS*: confere, e as duas tabelas acima são a prova. O TOGGLE sobe no
**mesmo quadro** do aperto, e o HOLD APÓS sobe no quadro exato do prazo pedido, com erro
zero. Não há latência escondida entre o gesto e o DELTA.

### 4.4 Como o sinal é dado: o ALFA na entrada, o GAMA na borda

É aqui que ALFA e GAMA deixam de ser literalmente a mesma coisa, mesmo sozinhos. A
afirmação 3 do Daniel:

> Alfa sempre é na entrada, Gama sempre na borda, com exceção do HOLD APÓS e BLOCK.

| | como dá o sinal | consequência |
|---|---|---|
| **ALFA** | **entrada** (nível) | responde **enquanto** estiver na zona; sair da zona encerra |
| 2CLK, TOGGLE, AFTER | **borda** (o gesto) | um instante; o estado fica, o gesto não |
| **HOLD APÓS** | **entrada** | precisa continuar apertado até o prazo; soltar antes cancela |
| **BLOK** | **entrada** | vale **enquanto** estiver apertado, e só |

Medido, lado a lado com o mesmo destino:

```
SÓ ALFA (CIRCLE, DIRECT, apertado 150 ms):   sobe 0, cai 150     <- acompanha o dedo
SÓ GAMA (TOGGLE no CIRCLE, STATIC, 20 ms):   sobe 0              <- fica de pé
```

O ALFA acompanha o dedo; o GAMA registra o gesto e sai de cena. O estado que sobra é o
mesmo `Inst_Ativa` nos dois casos.

### 4.5 Sozinho, o GAMA é a fonte

Afirmações 2 e 6. Sem ALFA, **MODO, DELAY e BETA são condições do GAMA, como se ele fosse o
ALFA** — e as três foram medidas.

**O BETA.** Resolvido na 1.0.11/1.0.33 (§3.6): um GAMA em `L2` ou `R2` obedece ao `THR_IN` e
ao `THR_OUT`, e fora da zona não vê nada — nem nível, nem borda, nem tempo de aperto.

```
sem ALFA, TOGGLE no L2 com THR_IN 50:   L2 em 20 -> nada   |   L2 em 80 -> liga
```

**O DELAY.** Vale, e com o mesmo desvio de um quadro que o DELAY tem em qualquer lugar:

| idx | OFF | 300 ms | 700 ms |
|---|---|---|---|
| medido | 0 ms | 290 ms | 690 ms |

**O MODO (ATIVO/PASSIVO).** Vale, e é o que se espera: em PASSIVO o botão do gatilho **não
chega ao jogo**.

| | o `CIRCLE` chega ao jogo? |
|---|---|
| ATIVO | sim |
| PASSIVO | **não** — suprimido, e o MOD responde igual |

Quem faz isso é o `Suprime_Gatilhos(num)`, chamado **depois** da detecção e **antes de
qualquer return** — para valer com a instância ligada ou desligada.

E há a consequência que o Daniel também enunciou: *no caso de órfão somente o multiplicador
e o sinal passam a fazer sentido, mas é o próprio DELTA que assume a multiplicação e a
direção para si.* Está medido em §3.5.

### 4.6 Junto com o ALFA: chave ou finalizador

Afirmações 4, 5 e 9 — as duas que estavam erradas e a que as separa.

**A escolha da tela.** Cada um dos quatro gatilhos de estado tem um modo:

| modo | sem ALFA | com ALFA |
|---|---|---|
| **ALTERNA** (não marcado) | alterna o MOD — é o único caminho que existe para ligar | é **chave**: liga e desliga, e **mantém** |
| **FINALIZA** (marcado) | só desliga — e sem ALFA nada religa, logo o MOD nasce e morre inerte | só desliga, e **o ALFA religa** na próxima entrada |

Medido, `ALFA CIRCLE` (DIRECT → `SQUARE`) com o gatilho no `TRIANGLE`, e o `TRIANGLE` tocado
com o `CIRCLE` **solto** — onde só uma chave pode mudar algo:

```
CIRCLE 0-150 | TRIANGLE 200 | CIRCLE 300-450 | TRIANGLE 500 | CIRCLE 600-750

ALTERNA   0:100 150:0             600:100 750:0     <- o 2o CIRCLE não responde
FINALIZA  0:100 150:0  300:100 450:0  600:100 750:0 <- responde sempre
```

E com o ALFA **segurado**, que é onde o FINALIZA age, a diferença está na volta:

| gesto | ALTERNA | FINALIZA |
|---|---|---|
| 2CLK | corta 130, **mantém** | corta 130, o ALFA volta aos 390 |
| TOGGLE | corta 100, **mantém** | corta 100, o ALFA volta aos 370 |
| HOLD | corta 150, **mantém** | corta 150, o ALFA volta aos 470 |
| AFTER | corta 170, **mantém** | corta 170, o ALFA volta aos 570 |

**O nascimento.** Um MOD **com** ALFA nasce **ligado**, e nasce ligado também a cada troca
de domínio — regra `v3zc` do `Inicializar_Estado`, *"com fonte nasce LIGADA, sem fonte nasce
DESLIGADA"*. Sem isso, a chave obrigaria a armar o MOD antes de jogar, o que é exatamente o
contrário do propósito do projeto.

**O que estava errado, e por quê.** As duas correções são instrutivas porque nenhuma delas
foi um descuido: foram duas decisões certas produzindo um terceiro comportamento que nenhuma
das duas quis.

*A 9 (1.0.12/1.0.34).* O `Aplicar_RespOff_Inst` nunca foi um "desliga" — ele **sincroniza** a
supressão com o que o `Inst_Esta_Ativa` responde. E o `Tem_Gatilho_Estado` passou a
**descontar** os gatilhos marcados FINALIZA, com razão: um FINALIZA não liga nada, logo não
gata a instância. Só que, havendo ALFA, uma instância sem gatilho de estado é *sempre ativa*
— então o `Inst_Esta_Ativa` dizia "ativa" no mesmo quadro e a sincronização desfazia, uma
linha depois, o desligamento que o gatilho acabara de fazer. **Com ALFA, marcar FINALIZA
deixava os quatro gatilhos inteiramente inertes.** Na biblioteca era 1 MOD em 140: *Mad Max*
MOD 08, "Ajuste vertical da mira".

*A 4 (1.0.13/1.0.35).* Duas linhas, as duas no caminho do estado, e vieram em par porque
corrigir uma sozinha não resolvia. O `Gatilho_Alterna_G` dizia que havendo ALFA o gatilho
**nunca** alterna; e o `Religa_Fonte` remarcava o `Inst_Ativa` **incondicionalmente** na
borda de entrada do ALFA — então, mesmo com a primeira corrigida, a chave seria desfeita na
entrada seguinte. A linha passou a ser `if(!Tem_Gatilho_Estado(num)) Inst_Ativa = ...`:
tendo o MOD uma chave, o `Inst_Ativa` pertence a ela. Na biblioteca era 1 MOD em 140: *GPs
e Rally* MOD 06, "Freio de mão Rally", cujo duplo-clique no `R3` não fazia nada.

As duas correções custaram **zero variável**.

**MODO, DELAY e BETA passam a ser só do ALFA** (afirmação 5), e isso é por construção: o
`Gat_Zona_Abrir` só liga a zona dos gatilhos analógicos quando `Get_Fonte_Tipo(num) ==
FONTE_NENHUMA`. Medido, com o gatilho em FINALIZA para a leitura não se confundir:

| | |
|---|---|
| **com** ALFA: um `L2` em 20, **fora** da zona `THR_IN 50`, com a resposta de pé | **cortou** aos 100 ms |
| **sem** ALFA: o mesmo MOD, `L2` em 20 e depois em 80 | o 20 não fez nada; o 80 ligou aos 200 |

Com ALFA o gatilho **viu** um valor que o BETA teria barrado, porque ali o BETA é do ALFA.

**A ordem que sustenta tudo isso** está no `Run_Instance_v3`, e vale decorar:

```
1. perfil / gate de entrada (Ent_Trava)
2. Gat_Zona_Abrir                 <- a zona dos gatilhos analógicos, só sem ALFA
3. os quatro gatilhos de estado   <- mandam no Inst_Ativa
4. Suprime_Gatilhos (se PASSIVO)
5. Religa_Fonte                   <- o ALFA religa quem é FINALIZA, e só ele
6. Suprime_Fonte (se PASSIVO)
7. Inst_Esta_Ativa                <- a chave decide aqui
8. BLOQ / EXCL / ASSOC / BLOK
9. DELAY
10. o DELTA
```

Os gatilhos correm **antes** do `Inst_Esta_Ativa` — é por isso que mandam no estado. O
`Religa_Fonte` corre **entre** os dois — é por isso que o ALFA pode religar um FINALIZA sem
poder desfazer uma chave.

### 4.7 Vários gatilhos no mesmo MOD

Os cinco gatilhos **coexistem**: um MOD pode ter BLOK, 2CLK, TOGGLE, HOLD e AFTER ao mesmo
tempo, em botões diferentes.

**Os quatro de estado são quatro mãos na mesma chave.** Não são quatro estados: é um
`Inst_Ativa`, e cada gatilho configurado é mais uma forma de virá-lo. Medido, sem ALFA, com
TOGGLE no `CIRCLE` e HOLD "APÓS 50 ms" no `TRIANGLE`, os dois em ALTERNA:

```
0 ms    SQUARE = 100   <- o TOGGLE ligou
270 ms  SQUARE = 0     <- o HOLD desligou
570 ms  SQUARE = 100   <- o TOGGLE ligou de novo
```

**E é isso que dá a afirmação 7:** só GAMA, um gatilho liga e os outros finalizam, vários no
mesmo MOD. Medido, TOGGLE no `CIRCLE` em ALTERNA + HOLD no `TRIANGLE` em FINALIZA + 2CLK no
`L1` em FINALIZA:

```
0 ms    liga (TOGGLE)
270 ms  finaliza (HOLD)
540 ms  liga (TOGGLE)
800 ms  finaliza (2CLK)
```

Dois finalizadores diferentes derrubando o mesmo MOD, cada um com o seu gesto.

### 4.8 O BLOK, que não é chave nem finalizador

O BLOK é o quinto gatilho e o único que **não mexe no estado do MOD**. Ele para na porta da
resposta — `BTN_FN_Bloqueia_v3`, no passo 8 da ordem acima. É **contínuo e reversível**:

```
0 ms    SQUARE = 100   <- o ALFA (CIRCLE) subiu
100 ms  SQUARE = 0     <- o TRIANGLE do BLOK foi apertado
200 ms  SQUARE = 100   <- o TRIANGLE foi solto: VOLTOU
300 ms  SQUARE = 0     <- o CIRCLE foi solto
```

Enquanto apertado, a resposta cai; soltando, **volta sem precisar de novo acionamento do
ALFA**. Por isso ele não tem modo ALTERNA/FINALIZA e não entra no `Tem_Gatilho_Estado`: não
há estado para alternar.

O BLOK **suspende, não desmonta** — e isso foi uma correção (`v3zm`, achado do Daniel): antes
ele zerava a trava do ESTATC e a máquina do TURBO, e para o ESTATC isso era destrutivo, pois
a trava só é recriada quando a fonte **entra** na zona. Com o botão já solto ela nunca
voltava, e bloquear se comportava como finalizar — contra a definição de BLOQ. Hoje o TURBO
**congela e retoma de onde parou**.

### 4.9 O VE — o gatilho que enxerga o DELTA

Cada um dos quatro gatilhos de estado tem, além do botão, uma opção **VE**: com ela marcada,
o gatilho conta **o que outro MOD escreve naquele botão pelo DELTA**, e não só o dedo.

Medido. MOD 1: ALFA no `CIRCLE`, DIRECT → `SQUARE`. MOD 2: sem ALFA, TOGGLE no `SQUARE`,
STATIC → `TRIANGLE`.

| | o `TRIANGLE` do MOD 2 |
|---|---|
| sem VE | **não sobe** — é o comportamento de sempre |
| com VE | **sobe em 10 ms** |

O MOD 2 nunca viu um dedo: foi acionado pelo DELTA do MOD 1. **É o que permite encadear
MODs** — e dá um segundo DELTA a um acionamento que já existe, sem gastar botão nem gatilho.

Duas guardas, as duas no `Ve_Liga`: o botão tem de poder ser destino (0–13; `TOUCH` e
`SHARE` nenhum MOD escreve), e **não pode ser destino do próprio MOD** — então não há como
um MOD se acionar a si mesmo.

O VE vive nos bits 4–7 do `Fin_nn`, fora das três SPVARs, e **a chave não entra no
`modVazio()` nem é criada pela normalização**. Isso é de propósito: o selo é o hash do JSON
dos MODs, e uma chave nova em todo MOD mudaria o selo de todo jogo.

### 4.10 Em aberto

1. **A tela não explica o que o modo decide.** Agora que ALTERNA/FINALIZA importa nos dois
   casos, a assimetria ficou visível: **com** ALFA o modo decide *quem religa*; **sem** ALFA
   decide *se liga*. A tela oferece a mesma escolha com as mesmas palavras nos dois.
2. **A janela do 2CLK é o único tempo não configurável do D-Sig** — 300 ms à mão no
   `BTN_FN_Duplo_v3`. É o item 3 do plano do [`COMPORTAMENTO.md`](COMPORTAMENTO.md).
3. **O relógio do HOLD começa no toque físico, não na zona** — decidido em 05/12/2026 que
   fica como está (§3.6). Os outros quatro gatilhos estão protegidos pela zona.
4. **Sem ALFA e com o único gatilho em FINALIZA, o MOD é inerte** e só o ZETA ASSOC o
   adota. É coerente, mas a tela não avisa — e foi o MOD_03 do futebol.
5. **O DELAY não conta o quadro de armar** (290 ms onde a tabela diz 300). Vale em todo
   lugar, não só no GAMA; é o item 2 do plano do [`COMPORTAMENTO.md`](COMPORTAMENTO.md).
