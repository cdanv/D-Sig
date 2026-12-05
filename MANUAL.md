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
potencial* — e um GAMA em eixo ou gatilho deveria ter as condições do eixo ou do gatilho.
Hoje não tem (§3.6), e é o item que a seção do GAMA vai resolver.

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
