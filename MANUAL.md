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

Dois itens que o estudo encontrou e que dependem de decisão, não de medição, mais um que já
foi resolvido e fica registrado:

1. **A colisão D1 / D3.** Um duplo clique cujo **segundo aperto não é solto** dispara os
   dois: medido, D1 em 160 ms e D3 em 710 ms. Quem demora meio segundo para soltar troca de
   domínio duas vezes, leva dois resets e para no domínio errado. O mesmo vale para D2/D4.
2. ~~Duas janelas de duplo clique que não batem~~ — **unificadas na 1.0.17/1.0.39.** Eram
   **três** números à mão, não dois: 250 ms para trocar de domínio, 250 no duplo-toque do
   touchpad e 300 no gatilho 2CLK de um MOD. A mão é a mesma nos três, e pela regra 4 do
   [`COMPORTAMENTO.md`](COMPORTAMENTO.md) — tempo que descreve o corpo é global — é um
   número do corpo. Hoje os três chamam o mesmo `Dc_Abrir()`, a janela tem sete valores
   (200 a 800 ms, padrão 300) e vem do app. Quem não consegue dois toques em 300 ms abre a
   janela em vez de perder o recurso.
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
`Suprime_Gatilhos(num)` percorre os cinco — BLOK, 2CLK, TOGGLE, HOLD e AFTER —, e é chamada
em três pontos do `Run_Instance_v3`, incluindo **dentro da trava de entrada**: travada, a
instância não detecta nem responde, mas ainda suprime, senão o botão vazaria para o jogo
justamente quando o MOD está em silêncio.

**O MODO por entrada (1.0.52).** Até a 1.0.51 esse campo era **um** interruptor para o MOD
inteiro: num MOD com três gatilhos, calava os três. Desde a 1.0.52 cada entrada tem a sua
**exceção**, no campo `· sinal cru` de cada GAMA, com as mesmas duas palavras do campo do
ALFA.

| onde mora | `Fin_NN` bits **10-14** (`SHIFT_SUP`), na ordem do `Gatilho_Idx`: 10=2CLK 11=TOGGLE 12=HOLD 13=AFTER 14=BLOK |
|---|---|
| quem lê | `Sup_Passa(num, g)`, consultada pelo `Suprime_Gatilhos` uma vez por entrada |
| polaridade | **invertida**: bit 1 = exceção (`ATIVO`), bit 0 = cala — que é o comportamento de sempre |
| custo | nenhuma variável nova, nenhum slot, nenhum bit do registro de 96 |

A polaridade invertida é o que faz a migração ser zero: o `Fin_NN` nasce em zero no boot,
então um MOD que ninguém editou se comporta como antes. Pelo OLED não se edita; o menu
preserva a palavra inteira, como já faz com o VE.

**O ALFA não entra nesta conta.** A exceção de um gatilho não solta a fonte — medido:
`mede_supressao.py` cena 26 (ALFA no CROSS com exceção no TOGGLE: o CROSS segue calado) e
cena 27 (o L3 do gatilho chega). O campo **Modo** do ALFA continua sendo o do ALFA.

| configuração, um MOD com três gatilhos | o que chega ao jogo |
|---|---|
| os três em PASSIVO | nada (cena 18) |
| exceção só no HOLD | **só o CROSS** (cena 19) |
| exceção no TOGGLE e no AFTER | **L3 e CIRCLE**, o CROSS não (cena 20) |
| os três com exceção | os três — saída **idêntica** ao MOD em ATIVO (cenas 21 e 22) |
| exceções marcadas, MOD em ATIVO | os três; os bits ficam inertes (cena 23) |

E a exceção não desliga a detecção, só a supressão: o gatilho continua ligando o MOD e o
DELTA continua saindo (cenas 24 e 25).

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
Confirmado, e **com erro zero em todos os casos** desde a 1.0.16/1.0.38:

| | tela | medido | erro |
|---|---|---|---|
| com ALFA | 300 ms | 300 ms | **0** |
| com ALFA | 700 ms | 700 ms | 0 |
| com ALFA | 1200 ms | 1200 ms | 0 |
| sem ALFA (GAMA é a fonte) | 300 ms | 300 ms | 0 |
| sem ALFA | 700 ms | 700 ms | 0 |

**Até a 1.0.15/1.0.37 havia −10 ms em todos eles**, e era o único erro de tempo do projeto:
o `Delay_Passou` armava com `Set_Dly(...)` e no **mesmo quadro** fazia
`Work_N - get_rtime()`, então o prazo nascia com um quadro já andado — a regra 1 (*um prazo
não conta o quadro em que arma*) aplicada ao contrário. Era o **item 2 do plano** do
[`COMPORTAMENTO.md`](COMPORTAMENTO.md), e o conserto foi um `return 0` no quadro que arma,
para a contagem começar inteira no quadro seguinte. O mesmo conserto foi para a janela do
segundo clique (`Dc_Abrir`), que tinha o mesmo desvio.

Três coisas que o DELAY **não** faz, e que valem estar escritas:

1. **Não atrasa a descida.** Medido com TOGGLE + DELAY 300 ms e duas batidas: sobe em
   300 ms, cai em 520 ms — no quadro da segunda batida, sem atraso nenhum.
2. **Com ALFA, exige a fonte de pé até o prazo.** Toque de 80 ms com DELAY 300 ms: a
   resposta **nunca sobe**. Solte antes e o prazo morre.
3. **Sem ALFA, não exige nada de pé.** O mesmo DELAY 300 ms num TOGGLE sobe em 300 ms
   depois de um toque de 20 ms — porque ali quem está de pé é o *estado* que o gatilho
   ligou, não o dedo. É a observação do modelo ("o GAMA assume a fonte com as condições
   Modo e Delay"), e a diferença entre os dois casos é consequência, não escolha.

### 2.7 Em aberto

1. **x1.9 e x1.0 são indistinguíveis sem ALFA** (§2.5). Ou a tela avisa, ou o campo some
   quando não há fonte — hoje ele aceita uma configuração que não tem efeito. Atenção ao
   escopo: isto vale **sem fonte**. *Com* fonte analógica e DELTA DIRECT o mesmo x1.9 é
   ferramenta deliberada (§3.8, item 4), então esconder o campo tem de olhar a fonte.
2. ~~O −10 ms do DELAY~~ — **consertado na 1.0.16/1.0.38** (§2.6). Era o item 2 do plano e
   o único erro de tempo do projeto; os três valores passaram a medir +0 ms.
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

1. ~~`THR_IN = 0` cala o MOD~~ — **consertado na 1.0.15/1.0.37.** Em eixo e em gatilho o `0`
   calava o MOD: a zona fica ativa desde o boot, o `Religa_Fonte` só religa na **borda** de
   entrada, e sem borda as respostas nunca voltavam (botão escapava, porque a zona dele é
   "apertado"). Era o item 1 do plano do [`COMPORTAMENTO.md`](COMPORTAMENTO.md). O conserto
   foi tirar o `0` da lista do THR_IN **no app** e travar o menu do aparelho em 1
   (`if(Wz_Cond_ThrIn < 1) Wz_Cond_ThrIn = 1`), que também conserta um MOD antigo gravado
   com 0. O THR_OUT continua aceitando 0, que ali significa "sem teto". Impacto na
   biblioteca: 0 MOD em 140.
2. ~~O relógio do HOLD na zona~~ — **decidido em 05/12/2026: fica como está** (§3.6). Os
   outros quatro gatilhos estão protegidos; a limitação é do HOLD analógico.
3. **O x1.9 sem ALFA não se distingue do x1.0** (§3.5): ambos saturam em 100. É o caso
   **sem fonte**; com fonte analógica a diferença existe e é útil (item 4).
4. **A saturação é ferramenta no DIRECT — e só ali.** Medido, o ponto em que a saída trava
   em 100: entrada **53** no x1.9, **67** no x1.5, **100** no x1.0. No DIRECT com fonte
   analógica esse adiantamento é uso deliberado, e o Daniel descreveu o caso: dirigir um
   veículo com o analógico esquerdo — `LX` vira, `LY` para cima aciona o `R2` do acelerador.
   Quando o `LX` vai para os extremos o `LY` desce por geometria do polegar, e o acelerador
   desaceleraria junto; com x1.9 o `LY` em **53** já entrega `R2 = 100`, e virar deixa de
   cortar a aceleração. Não é efeito colateral da lista: é a razão de ela subir até x1.9. O
   comentário do próprio código já diz de que lado isso vale — *"no DIRECT a base é o valor
   do botão do gatilho (L2 e R2 são analógicos), e ali x1.5 faz diferença"*. **O que fica em
   aberto não é o comportamento, é a informação:** a tela não diz onde a saturação começa,
   e quem não conhece a técnica configura x1.9 esperando ganho em toda a faixa. Nada a
   consertar no motor.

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
| 3 | ALFA dá sinal **na entrada**; GAMA **na borda** — exceto HOLD APÓS e o BLOK em BLOQUEIO | confere (§4.4) |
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
| **o MODO do BLOK** (1.0.44) | **fora do registro:** bit 9 da palavra `Fin_nn` (`SHIFT_BLK_FIN`) |
| **o VE do BLOK** (1.0.44) | **fora do registro:** bit 8 da mesma palavra — que é `SHIFT_VE + Gatilho_Idx(4)` |
| quem decide ALTERNA x FINALIZA | `Gatilho_Alterna_G(num, g)` |
| quem conta se o MOD tem chave | `Tem_Gatilho_Estado(num)` |
| quem vira a chave | `Toggle_Inst(num)` → `Inst_Ativa` |
| quem desliga e suprime | `Resp_Off_Desligar(num)` |
| quem religa pelo ALFA | `Religa_Fonte(num)` |

Nada do GAMA que seja **modo**, **VE** ou **botão do BLOK** vive nas três SPVARs, porque
`Zeta_Um` já usa os quatro parâmetros que o projeto se permite. São cinco campos ao todo
desde a 1.0.44, e os quatro que não são o botão do BLOK caem todos na mesma palavra
`Fin_nn`: bits 0–3 o modo dos quatro primeiros gatilhos, 4–7 o VE deles, 8 o VE do BLOK e 9
o modo do BLOK. O bit 8 não foi escolhido — `Gatilho_Idx(4)` vale 4, logo
`SHIFT_VE + Gatilho_Idx(4)` vale 8, e por isso o `Ve_Liga`, o `Recalc_Um` e a linha do VE
na tela servem o BLOK sem uma letra de diferença. O **modo** é que precisou de bit fora da
sequência: para os outros quatro o bit 4 já é o VE do 2CLK. Elas são reaplicadas a cada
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

**2CLK — na borda do segundo aperto, se ele vier dentro da janela.** Com a janela no padrão
de 300 ms, 300 ms **passa** e o primeiro total que falha é **310 ms**. Até a 1.0.16/1.0.38
quem falhava era o próprio 300, pelo mesmo quadro de contagem que o DELAY descontava
indevidamente (§2.6). E desde a 1.0.17/1.0.39 a janela **é configurável** — sete valores de
200 a 800 ms, lidos do app pelo `Dc_Cfg`, e os mesmos para trocar de domínio e para o
duplo-toque do touchpad (§1.6, item 2).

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
| **BLOK** em `BLOQUEIO` | **entrada** | vale **enquanto** estiver apertado, e só |
| **BLOK** em `FINALIZA` (1.0.44) | **borda** | desliga **uma vez por aperto**; soltar não devolve |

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

**O DELAY.** Vale, e com erro zero desde a 1.0.16/1.0.38 (§2.6):

| idx | OFF | 300 ms | 700 ms |
|---|---|---|---|
| medido | 0 ms | 300 ms | 700 ms |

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
3. os gatilhos de estado, e o    <- mandam no Inst_Ativa
   BLOK em FINALIZA (1.0.44)
4. Suprime_Gatilhos (se PASSIVO)
5. Religa_Fonte                   <- o ALFA religa quem é FINALIZA, e só ele
6. Suprime_Fonte (se PASSIVO)
7. Inst_Esta_Ativa                <- a chave decide aqui
8. BLOQ / EXCL / ASSOC / BLOK em BLOQUEIO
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

### 4.8 O BLOK, que nunca é chave e desde a 1.0.44 pode ser finalizador

O BLOK é o quinto gatilho, e tem **dois modos**: `BLOQUEIO`, que é o padrão e é tudo o que
ele soube fazer até a 1.0.43, e `FINALIZA`, que entrou na 1.0.44 a pedido do Daniel. Em
nenhum dos dois ele é **chave**: o BLOK não liga nada, e por isso não entra no
`Tem_Gatilho_Estado` — a mesma regra que já valia para um gatilho marcado FINALIZA (`v7b`).

#### `BLOQUEIO` — o modo que não mexe no estado

Neste modo o BLOK é o único gatilho que **não mexe no estado do MOD**. Ele para na porta da
resposta — `BTN_FN_Bloqueia_v3`, no passo 8 da ordem acima. É **contínuo e reversível**:

```
0 ms    SQUARE = 100   <- o ALFA (CIRCLE) subiu
100 ms  SQUARE = 0     <- o TRIANGLE do BLOK foi apertado
200 ms  SQUARE = 100   <- o TRIANGLE foi solto: VOLTOU
300 ms  SQUARE = 0     <- o CIRCLE foi solto
```

Enquanto apertado, a resposta cai; soltando, **volta sem precisar de novo acionamento do
ALFA**. Não há estado para alternar, e é por isso que o par deste campo não é
ALTERNA/FINALIZA como nos outros quatro gatilhos, e sim BLOQUEIO/FINALIZA.

O BLOK **suspende, não desmonta** — e isso foi uma correção (`v3zm`, achado do Daniel): antes
ele zerava a trava do ESTATC e a máquina do TURBO, e para o ESTATC isso era destrutivo, pois
a trava só é recriada quando a fonte **entra** na zona. Com o botão já solto ela nunca
voltava, e bloquear se comportava como finalizar — contra a definição de BLOQ. Hoje o TURBO
**congela e retoma de onde parou**.

#### `FINALIZA` — o modo que desliga (1.0.44)

Neste modo o BLOK **não suspende nada**: apertar desliga a instância e desliga a resposta,
uma vez por aperto, e **soltar não devolve**. Quem faz isso é o `BTN_FN_Blok_Fin_v3`, no
estágio dos gatilhos (passo 3), com o mesmo desenho e a mesma trava anti-loop do
`BTN_FN_Finaliza_v3` — trava própria (`Blk_Travado`), e não a do FINALIZA, porque um MOD
pode ter os dois em botões diferentes ao mesmo tempo.

Nesse modo o `BTN_FN_Bloqueia_v3` devolve **0** de propósito: se o mesmo botão suspendesse
*e* desligasse, o MOD ficaria desligado **e** com a resposta congelada, e o congelamento não
teria por onde sair.

Medido pela verificação *o BLOK bloqueia ou finaliza, no fisico ou no DELTA* do portão,
com molde próprio de seis MODs:

```
cena 1, botao fisico — o SQUARE segurado de 600 a 900
  BLOK em FINALIZA (L1)   0:0  300:100  600:0              <- caiu e FICOU
  BLOK em BLOQUEIO (L2)   0:0  310:100  600:0  900:100     <- caiu e VOLTOU
```

**A diferença entre o BLOK em FINALIZA e um GAMA em FINALIZA** é quem pode religar no mesmo
botão: o GAMA tem a opção ALTERNA, o BLOK não tem e não vai ter. A mesma função em dois
lugares da tela é o que este projeto evita, e quem quer alternar já tem o gatilho que
alterna.

### 4.9 O VE — o gatilho que enxerga o DELTA

Cada um dos **cinco** gatilhos tem, além do botão, uma opção **VE**: com ela marcada,
o gatilho conta **o que outro MOD escreve naquele botão pelo DELTA**, e não só o dedo. Os
quatro primeiros a ganharam na 1.0.23; o BLOK, na 1.0.44 — e nos **dois** modos dele.

Medido. MOD 1: ALFA no `CIRCLE`, DIRECT → `SQUARE`. MOD 2: sem ALFA, TOGGLE no `SQUARE`,
STATIC → `TRIANGLE`.

| | o `TRIANGLE` do MOD 2 |
|---|---|
| sem VE | **não sobe** — é o comportamento de sempre |
| com VE | **sobe em 10 ms** |

E o mesmo, medido no BLOK (cena 2 da mesma verificação): um MOD STATIC que trava o `SQUARE`
pelo DELTA, sem ninguém tocar no `SQUARE`.

```
  BLOK FINALIZA + FISC+DLT (L3)   0:0  300:100  610:0              <- o DELTA desligou
  BLOK FINALIZA, so fisico (R1)   0:0  310:100                     <- o DELTA nao o alcanca
  BLOK BLOQUEIO + FISC+DLT (R2)   0:0  320:100  610:0  1010:100    <- suspendeu e devolveu
  o MOD que escreve o SQUARE      0:0  600:100  1000:0
```

Os **610** e não 600 são a volta de atraso de sempre: o gatilho lê o que o DELTA escreveu no
quadro anterior.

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
2. ~~A janela do 2CLK é o único tempo não configurável do D-Sig~~ — **resolvido na
   1.0.17/1.0.39.** Eram 300 ms à mão no `BTN_FN_Duplo_v3`; era o item 3 do plano do
   [`COMPORTAMENTO.md`](COMPORTAMENTO.md). Hoje é uma variável em RAM com sete valores (200
   a 800 ms), reaplicada a cada boot pelo `Dc_Cfg` do app, e serve também aos domínios e ao
   duplo-toque do touchpad. Pelo OLED não se edita, como o VE.
3. ~~O relógio do HOLD começa no toque físico, não na zona~~ — **decidido em 05/12/2026:
   fica como está** (§3.6). Os outros quatro gatilhos estão protegidos pela zona; a
   limitação é do HOLD analógico.
4. **Sem ALFA e com o único gatilho em FINALIZA, o MOD é inerte** e só o ZETA ASSOC o
   adota. É coerente, mas a tela não avisa — e foi o MOD_03 do futebol.
5. ~~O DELAY não conta o quadro de armar~~ — **consertado na 1.0.16/1.0.38** (§2.6). Eram
   290 ms onde a tabela dizia 300, em todo lugar e não só no GAMA; era o item 2 do plano do
   [`COMPORTAMENTO.md`](COMPORTAMENTO.md). Hoje os três valores medem +0 ms.

## 5. DELTA (a resposta)

Para repetir esta seção: `cd ferramentas && python3 medir.py delta`. Medida nas duas linhas,
saída idêntica.

### 5.1 O que é

**O DELTA é o que o jogo recebe.** Tudo o que vem antes — domínio, ALFA, BETA, GAMA — decide
*se* e *quando*; o DELTA decide *o quê*. Nas palavras do Daniel:

> O DELTA é simplesmente o produto final que entregamos para o jogo, a parte que impacta
> diretamente no gameplay e que é o nosso calcanhar de Aquiles.

São três saídas, e um MOD escolhe exatamente uma: **DIRECT**, **STATIC** e **TURBO**.

Do modelo dele saíram **vinte e oito afirmações**, e o fecho delas é este:

- **vinte e duas conferem** com o código, incluída a que ele próprio deixou em aberto (D10),
  que foi medida e tem resposta;
- **duas foram corrigidas** na 1.0.14/1.0.36 enquanto esta seção era escrita — a S8 e a A2,
  que são a mesma regra vista dos dois lados;
- **três não conferem** e estão registradas como divergência: a S3, a S7 e a T3. Não como
  erro do código — nos três casos o código e a tela concordam entre si. Quem discorda é o
  modelo, e é por isso que elas viram item do §5.7 e não commit;
- **uma não é afirmação verificável** (T1, "é o mais dinâmico e complexo de todos"), e está
  dita como o que é.

**O DIRECT** — dez afirmações:

| | afirmação | estado |
|---|---|---|
| D1 | é a resposta direta do sinal que se recebe | confere (§5.3) |
| D2 | ALFA que não muda nada pelo BETA, sem GAMA: é **remapeamento puro** | confere (§5.3) |
| D3 | com ou sem a própria fonte no jogo, conforme o **MODO** | confere (§5.3) |
| D4 | sobe na **entrada** da fonte, desce na **borda** | confere (§5.3) |
| D5 | é totalmente responsivo ao **BETA** | confere (§3 inteira, medida sobre DIRECT) |
| D6 | é aceitável ao **DELAY**, para fonte ALFA | confere (§5.3) |
| D7 | com fonte **GAMA** só o HOLD APÓS tem acesso funcional | confere, com uma exceção parcial (§5.3) |
| D8 | não precisa de autofinalizador | confere — e **não existe onde guardá-lo** (§5.3) |
| D9 | a função maior do GAMA no DIRECT é ser **chave do ALFA** | confere (§4.6) |
| D10 | *"não sei dizer qual a melhor condição do DIRECT órfão com ZETA ASSOC"* | **medido e respondido** (§5.3) |

**O STATIC** — oito afirmações:

| | afirmação | estado |
|---|---|---|
| S1 | excelente dinâmica com ALFA **e** com GAMA como fonte | confere (§5.4) |
| S2 | representa um modo de **travamento** | confere (§5.4) |
| S3 | fiel ao BETA **em qualquer condição de fonte ou ausência de fonte** | **divergência** (§5.4) |
| S4 | os GAMAs como fonte funcionam como **chave de ativação** do STATIC | confere (§4.6) |
| S5 | com o autofinalizador, os GAMAs viram **só um meio de ativação** | confere (§5.6) |
| S6 | o multiplicador é o **marcador de valor em que trava** | confere, exceto com fonte de botão (§5.4) |
| S7 | acima de x1.0 é útil quando o STATIC é **eixo**; abaixo de x1.0, para qualquer um | **não se realiza** (§5.4) |
| S8 | o auto encerramento deixa a fonte **praticamente só para ativar** | **corrigido na 1.0.14/1.0.36** (§5.6) |

**O TURBO** — sete afirmações:

| | afirmação | estado |
|---|---|---|
| T1 | é o mais dinâmico, completo e complexo dos três | não é afirmação verificável — mas os números a sustentam (§5.5) |
| T2 | interage com ALFA e GAMA, com o GAMA **de forma completa** | confere — medido nos cinco gestos (§5.5) |
| T3 | totalmente fiel a **todas** as variáveis do BETA | **divergência**: o DIR não entra (§5.5) |
| T4 | tem auto finalização pelos **ciclos** | confere (§5.6) |
| T5 | pode ser turbo **ou sequência de 4 comandos** | confere (§5.5) |
| T6 | conta com uso ou não de **latência** | confere (§5.5) |
| T7 | soma de tempos de **passos vazios** para ampliar a dinâmica | confere (§5.5) |

**Os auto-finalizadores** — três afirmações, e são as que valem para os dois:

| | afirmação | estado |
|---|---|---|
| A1 | ao finalizar, as fontes voltam ao estado de **nova chamada** | confere (§5.6) |
| A2 | outra chamada dentro da janela **renova o tempo** | **corrigido na 1.0.14/1.0.36** (§5.6) |
| A3 | só **GAMA FINALIZA** ou **ZETA EXCL** interrompem dentro da janela | confere, e o BLOK em BLOQUEIO é o contraexemplo que confirma (§5.6) |

### 5.2 Onde mora

O tipo do DELTA são 2 bits — `Get_F1_Tipo(num)`, com `DST_TIPO_DIRECT = 0`,
`DST_TIPO_ESTATC = 1` e `DST_TIPO_TURBO = 2`. Os quatro destinos são quatro campos de 5
bits; os quatro tempos do TURBO, quatro de 3 bits.

E há **um campo compartilhado nos bits 18–21**, um por tipo: o **LAT** no TURBO, o
**AUTO-FIM** no STATIC, e **nada** no DIRECT. O `spvars()` do app escreve zero ali quando o
tipo é DIRECT. É por isso que D8 confere de um jeito mais forte do que o Daniel enunciou:
não é que o DIRECT não precise de autofinalizador — **não há bit onde guardá-lo**.

### 5.3 DIRECT — o remapeamento

**Sem GAMA e com um BETA que não muda nada, o DIRECT é um remapeamento e nada mais.** ALFA
no `CROSS`, DIRECT no `SQUARE`, o botão segurado 200 ms:

| | traço |
|---|---|
| o `SQUARE` que o MOD escreve | `0:100 200:0` |
| o `CROSS` que o jogo vê | `0:100 200:0` |

Os dois no mesmo quadro, subindo e descendo juntos — **D1, D2 e D4 numa medição só**. E
*"com ou sem a própria fonte, dependendo do modo"* (**D3**) é o MODO:

| MODO | o `SQUARE` | o `CROSS` no jogo |
|---|---|---|
| ATIVO | `0:100 200:0` | `0:100 200:0` |
| PASSIVO | `0:100 200:0` | **nada** |

**O DELAY (D6).** ALFA no `CROSS` segurado 1500 ms:

| DELAY | o `SQUARE` |
|---|---|
| sem DELAY | `0:100 1500:0` |
| 300 ms | `300:100 1500:0` |
| 700 ms | `700:100 1500:0` |
| 1200 ms | `1200:100 1500:0` |

O DELAY **atrasa a subida e não estende a descida** — a janela útil encurta pelo tempo do
DELAY. Os 10 ms que faltam em cada linha são o quadro de armar, que a tabela não conta; é o
item 5 do §4.10 e o item 2 do plano do [`COMPORTAMENTO.md`](COMPORTAMENTO.md).

**O BETA (D5).** Não há medição nova aqui porque **a §3 inteira foi medida sobre um MOD
DIRECT** — a tabela do MULT, as quatro janelas de THR, os três DIR. D5 está confirmado por
construção.

**Com fonte GAMA, o DIRECT quase não tem acesso (D7).** Dos cinco gestos, o botão segurado
200 ms:

| gatilho como fonte | o `SQUARE` |
|---|---|
| TOGGLE | `0:100 200:0` |
| 2CLK | nada |
| **HOLD APÓS** | `50:100 200:0` |
| HOLD ATÉ | nada |
| AFTER | nada |

**O Daniel acertou o motivo exato:** o HOLD APÓS é o único gesto que dá sinal **com o botão
ainda apertado**. Os outros disparam quando o botão já está solto, e o DIRECT espelha zero.

O TOGGLE é a **exceção parcial**: ele arma a instância e o destino espelha o botão do
gatilho em tempo real. Funciona — mas é um remapeamento que se inverte a cada aperto, e não
é o que se quer de um gatilho. A função maior do GAMA aqui é ser chave do ALFA (**D9**,
§4.6).

**O AUTO-FIM no DIRECT (D8)**: nenhum efeito, com a fonte segurada 600 ms —
`0:100 600:0` com o campo em OFF e `0:100 600:0` com ele em 100 ms. E não é o motor
ignorando: o campo nunca chega ao motor, porque o `spvars()` grava zero ali (§5.2) e a tela
não o oferece. **Os três concordam.**

**D10 — o órfão do ASSOC, que o Daniel deixou em aberto.** A dúvida dele:

> Confesso que até hoje não sei dizer qual a melhor condição, interação do DELTA DIRECT com
> ZETA ASSOC sendo o DIRECT um MOD órfão.

Um órfão é um MOD sem ALFA e sem GAMA, que só responde porque o ASSOC o adotou. Num DIRECT
isso parece sem sentido — **espelhar o quê, se não há fonte?** Medido. MOD_01: ALFA no `L2`
(analógico) → `SQUARE`. MOD_02: órfão, DIRECT → `L1`, com ASSOC no MOD_01. O `L2` vai a 60
e depois a 100:

| MULT do órfão | o alvo (`SQUARE`) | o órfão (`L1`) |
|---|---|---|
| x1.0 | `0:60 200:100 400:0` | `0:60 200:100 400:0` |
| x0.5 | `0:60 200:100 400:0` | `0:30 200:50 400:0` |
| x1.5 | `0:60 200:100 400:0` | `0:90 200:100 400:0` |

**Ele espelha a intensidade do alvo, e o MULT dele escala por cima.** É a decisão da
1.0.27, escrita no comentário do `Gama_Val`: *"o órfão adotado herda a intensidade do alvo,
e o MULT dele escala POR CIMA disso; o sinal fica o do alvo."*

E é o único espelho coerente possível: sem fonte própria, a única intensidade que existe no
MOD é a do alvo. Isso dá ao DIRECT órfão um uso concreto que vale dizer em voz alta — **um
segundo destino com intensidade própria, acompanhando um analógico em tempo real**. Um `L2`
que entrega `R2` cheio e, no mesmo gesto, `LY` a 50%, sem gastar um segundo botão nem um
gatilho. Em x1.5 ele satura em 100 como todo o resto (§5.4).

### 5.4 STATIC — o travamento

**O STATIC trava um destino e o solta depois** — por um gesto novo, por um finalizador, ou
pelo AUTO-FIM. O travamento é fiel ao BETA e funciona com ALFA, com GAMA e sem fonte
nenhuma (**S1**, **S2**, **S4**).

**S6 e S3 — o multiplicador, e a divergência.** O modelo diz: *"o multiplicador é o marcador
de valor em que o STATIC trava"*, e *"trabalha muito fiel ao BETA em qualquer condição de
fonte ou ausência de fonte"*. São **três caminhos diferentes no código**, e foram medidos
nos dois tipos de destino:

| FONTE | x0.1 | x0.5 | x1.0 | x1.5 | x1.9 |
|---|---|---|---|---|---|
| nenhuma (o GAMA é a fonte) | 10 | 50 | 100 | 100 | 100 |
| **botão (`CROSS`)** | **100** | **100** | **100** | **100** | **100** |
| gatilho (`L2` a 60) | 10 | 50 | 100 | 100 | 100 |
| eixo (`LY` a 100) | 10 | 50 | 100 | 100 | 100 |

(os números são iguais para destino de botão e destino de eixo — **quem decide é a categoria
da fonte, não o destino**.)

**Com fonte de botão o MULT não vale:** o `Estatc_Val` devolve 100 fixo. E a tela **concorda**
— com fonte de botão a seção BETA inteira não é exibida (`index.html`, `cat!=='botao'`),
então o campo não existe para ser configurado. Código e tela coerentes entre si; **a
divergência é com o modelo**, e é por isso que S3 está marcado como divergência e não como
erro.

O raciocínio por trás da decisão está escrito no código e é bom: *"fonte de botão é remap
puro, sem MULT/INV"* — um botão não traz intensidade para multiplicar. **Mas no STATIC o
MULT não é um ganho: é um valor inventado pelo MOD.** Não há nada a multiplicar nem quando a
fonte é um botão nem quando não há fonte — e no segundo caso o projeto decidiu, em 1.0.27,
que o MULT vale. Uma fonte de botão informa **mais** que fonte nenhuma e tem **menos**
controle. Está no §5.7 como item a decidir, com a nota de que mexer nisso é mexer na tela.

**S7 — não se realiza.** *"Valores acima de 1.0 são úteis quando o STATIC é algum eixo."*
Acima de x1.0 **satura em 100 nos quatro caminhos, inclusive no eixo**: x1.1 a x1.9 não se
distinguem de x1.0 em lugar nenhum. E isto não é descoberta — o próprio código já o diz,
no bloco do BETA sem ALFA: *"No STATIC e no TURBO a base é 100, então acima de x1.0 não
muda nada; no DIRECT a base é o valor do botão do gatilho (L2 e R2 são analógicos), e ali
x1.5 faz diferença."* **O x1.5 útil é o do DIRECT, não o do STATIC.** É a mesma saturação
dos itens 3 e 4 do §3.8, aqui confirmada para a terceira saída.

**O sinal, que é o que de fato serve a um destino de eixo.** Travar o `RY` para trás:

| caminho | valor travado |
|---|---|
| sem fonte + SINAL NEG | **−100** |
| fonte de **botão** + DIR NEG | **+100** |
| fonte de eixo, `LY` empurrado para −100 | **−100** |

Com fonte de botão o STATIC **só trava para um lado**: o `Estatc_Neg` é zerado na borda do
travamento, e o DIR nem é oferecido na tela — ele só aparece com fonte de eixo, e como
SINAL quando não há fonte. **Para travar um eixo para trás a fonte tem de ser um eixo** (que
segue o lado atual, e com DIR ABS um MOD cobre os dois sentidos) **ou nenhuma**, com o SINAL
NEGATIVO.

**O AUTO-FIM.** A tabela inteira, cada linha medida contra o valor da tela:

| idx | tabela | medido | erro |
|---|---|---|---|
| 0 | OFF | não cai | — |
| 1 | 50 ms | 50 ms | +0 |
| 2 | 100 ms | 100 ms | +0 |
| 3 | 250 ms | 250 ms | +0 |
| 4 | 500 ms | 500 ms | +0 |
| 5 | 1000 ms | 1000 ms | +0 |
| 6 | 1500 ms | 1500 ms | +0 |
| 7 | 2000 ms | 2000 ms | +0 |
| 8 | 2500 ms | 2500 ms | +0 |
| 9 | 3000 ms | 3000 ms | +0 |
| 10 | 3500 ms | 3500 ms | +0 |
| 11 | 4000 ms | 4000 ms | +0 |

Doze valores, erro zero em todos. O campo tem **16 posições e 12 usadas** — as 4 livres
seguem anotadas como espaço disponível.

### 5.5 TURBO — a sequência

**O TURBO é quatro passos, cada um com seu tempo e seu destino, repetindo.** O Daniel chama
de *"o mais dinâmico, completo e complexo de todos"* (**T1**) — não é afirmação verificável,
mas os números a sustentam: é a única saída com quatro destinos independentes, quatro
tempos, latência, ciclos e um MODO próprio de eixo com quatro valores.

**O PASSO é a largura do pulso; o LAT é o silêncio entre pulsos (T6).**

| passo | pulsos medidos (LAT 50) | silêncios |
|---|---|---|
| 30 ms | 30, 30, 30, 30 | 50, 50, 50 |
| 50 ms | 50, 50, 50, 50 | 50, 50, 50 |
| 70 ms | 70, 70, 70, 70 | 50, 50, 50 |
| 100 ms | 100, 100, 100, 100 | 50, 50, 50 |
| 150 ms | 150, 150, 150, 150 | 50, 50, 50 |
| 250 ms | 250, 250, 250, 250 | 50, 50, 50 |
| 500 ms | 500, 500, 500, 500 | 50, 50, 50 |
| 1000 ms | 1000, 1000, 1000, 1000 | 50, 50, 50 |

| LAT | pulsos (passo 100) | silêncios |
|---|---|---|
| 10 ms | 100, 100, 100 | 10, 10, 10 |
| 50 ms | 100, 100, 100 | 50, 50, 50 |
| 100 ms | 100, 100, 100 | 100, 100, 100 |
| 150 ms | 100, 100, 100 | 150, 150, 150 |
| 750 ms | 100, 100 | 750 |

Erro zero nas duas tabelas. Oito valores de passo, e o LAT de 10 a 750 ms.

**A sequência de quatro comandos (T5).** Quatro passos com tempos e destinos diferentes —
30 ms no `SQUARE`, 100 no `L1`, 250 no `CIRCLE`, 1000 no `TRIANGLE`, LAT 50:

```
    0 ms  SQUARE    sobe        530 ms  TRIANGLE  sobe
   30 ms  SQUARE    cai        1530 ms  TRIANGLE  cai
   80 ms  L1        sobe       1580 ms  SQUARE    sobe   <- reinicia
  180 ms  L1        cai        1610 ms  SQUARE    cai
  230 ms  CIRCLE    sobe       1660 ms  L1        sobe
  480 ms  CIRCLE    cai
```

Cada passo com o seu tempo, 50 ms de silêncio entre eles, e a sequência **reinicia** no
primeiro passo. É um TURBO e é uma macro, no mesmo campo.

**Os passos vazios (T7).** Quatro passos de 100 ms, LAT 0:

| passos | o `SQUARE` |
|---|---|
| `SQUARE`, `SQUARE`, `SQUARE`, `SQUARE` | `0:100 400:0` |
| `SQUARE`, —, —, `SQUARE` | `0:100 100:0 300:100 400:0` |
| `SQUARE`, —, —, — | `0:100 100:0` |

Dois achados numa medição: **com LAT 0, passos contíguos no mesmo destino se fundem num
pulso só** (os quatro de 100 ms viram um de 400 — com LAT 50 eles não se fundem, como se vê
na tabela do T2 acima), e **um passo vazio é silêncio programável** — 100 ms de pausa sem
gastar destino. É exatamente a *"soma de tempos de passos vazios para ampliar a
dinâmica de tempo"* do modelo, e é o que permite um ritmo que a tabela de passos sozinha não
alcança.

**O MULT é a altura do pulso:** x0.1 → 10, x0.5 → 50, x1.0 → 100. E acima de x1.0 satura,
pela mesma razão do STATIC.

**T2 — "com o GAMA de forma completa".** Onde o DIRECT aproveita **uma** das cinco, o TURBO
aproveita as **cinco**. Quatro passos de 100 ms no `SQUARE`, LAT 50, sem limite de ciclos,
cada gesto na cena que ele exige:

| gatilho como fonte | o `SQUARE` |
|---|---|
| TOGGLE | `0:100 100:0 150:100 250:0 300:100 400:0 450:100 550:0 600:100 700:0` |
| 2CLK | `100:100 200:0 250:100 350:0 400:100 500:0 550:100 650:0 700:100 800:0` |
| HOLD APÓS | `50:100 150:0 200:100 300:0 350:100 450:0 500:100 600:0 650:100 750:0` |
| HOLD ATÉ | `100:100 200:0 250:100 350:0 400:100 500:0 550:100 650:0 700:100` |
| AFTER | `70:100 170:0 220:100 320:0 370:100 470:0 520:100 620:0 670:100` |

Os cinco ligam o TURBO e ele pulsa sem parar, cada um a partir do **instante do seu gesto** —
o TOGGLE na borda, o 2CLK no segundo clique, o HOLD APÓS com o botão ainda apertado, o HOLD
ATÉ na soltura, o AFTER depois do tempo dele. O ritmo é o mesmo nos cinco.

**E é aqui que a diferença estrutural entre as três saídas fica clara:** o DIRECT precisa da
fonte **presente** para espelhar, e só três dos cinco gestos ainda estão com o botão
apertado no instante em que disparam. O TURBO e o STATIC precisam só do **instante** que os
liga — e aí qualquer gesto serve. Não é que o GAMA seja melhor no TURBO; é que o DIRECT pede
da fonte algo que dois dos cinco gestos não têm para dar.

**Quais três, medido** (cenas `D2a`-`D2e` do `mede_zeta.py`; DIRECT **sem ALFA**, destino
`L1`, um aperto de 100 a 400 e, no 2CLK, dois cliques):

| gesto | quando dispara | o `L1` |
|---|---|---|
| TOGGLE | na borda de aperto | `100:100 400:0` |
| HOLD APÓS | com o botão ainda apertado | `180:100 400:0` |
| 2CLK | no segundo clique | `200:100 500:0` |
| **HOLD ATÉ** | **na soltura** | **nada** |
| **AFTER** | **depois da soltura** | **nada** |

Os dois últimos não são "entregam pouco": não entregam **nada**, nunca, em nenhuma
configuração. Disparam quando o botão já voltou a zero, e o DIRECT sem ALFA espelha
justamente esse botão. Até a 1.0.45 este manual dizia *"só o HOLD APÓS"* e *"um dos cinco"*
em dois lugares — eram três, e a conta errada escondia que o problema real são os dois
inertes, não os quatro.

**T3 — a divergência.** *"Totalmente fiel a todas as variáveis do BETA."* O MULT vale (é a
altura do pulso, medida acima). O THR_IN e o THR_OUT também — ALFA de eixo no `LY`, passo
100, LAT 50, janela de 20 a 60:

| entrada | o `SQUARE` |
|---|---|
| `LY` a 10, abaixo da janela | nada |
| `LY` a 40, **dentro** | `0:100 100:0 150:100 250:0 300:100` |
| `LY` a 80, acima do teto | nada |

A janela do BETA manda no TURBO como manda no DIRECT. **O que não vale é o DIR**: o sinal
dos destinos de eixo vem do **MODO** do TURBO, que tem quatro valores próprios — ABS, POS,
NEG e ABSF (`Trb_Valor_Eixo`).
Não é omissão: é decisão escrita, e a tela avisa (*"SINAL NEG não vale no TURBO: o sentido
dos eixos é o do MODO"*). O modelo diz "todas"; são todas menos uma, e a que falta foi
substituída por algo mais expressivo — o ABSF faz o polo seguir o sinal **atual** da fonte,
que nenhum DIR faria.

### 5.6 Os auto-finalizadores — as três regras comuns

Esta é a parte do modelo que o Daniel enunciou como válida para **todos** os
auto-finalizadores, e é a que trouxe a correção da 1.0.14/1.0.36:

> Ao finalizar, fazem que as fontes voltem para o estado de nova chamada e não outro
> encerramento. Se dentro da janela de tempo de encerramento vier outra chamada de
> ativação, o tempo se renova. Somente GAMA com finaliza ou ZETA EXCL que interrompe o
> processo dentro da janela de tempo de encerramento.

**São dois auto-finalizadores CONFIGURÁVEIS no D-Sig**, e só dois: o **AUTO-FIM** do STATIC
e os **CICLOS** do TURBO. O DIRECT não tem campo nenhum (§5.2) — mas tem, desde a `v3zp`, um
auto-encerramento **derivado**, que não se configura nem se desliga: sem ALFA, ele apaga o
próprio estado quando o valor cru do gatilho chega a zero. São **três** coisas que encerram
o DELTA sozinhas, e a A4 abaixo mede as três juntas.

**A2 — a renovação.** Era onde o modelo e o código discordavam. STATIC com AUTO-FIM de
500 ms, ALFA no `CROSS`:

| | antes (até 1.0.13/1.0.35) | agora |
|---|---|---|
| um toque só | cai aos 500 | cai aos 500 |
| 2º toque aos 300 | cai aos 500 | **cai aos 800** |
| 2º e 3º, aos 300 e 600 | cai aos 500 | **cai aos 1100** |

E o mesmo STATIC **sem ALFA**, com TOGGLE no `CROSS`: um toque cai aos 500, o 2º aos 300
leva para 800 — ele **renova em vez de desligar o MOD no meio da janela**, que é o que
fazia antes. É literalmente **S8**: *"o auto encerramento do STATIC coloca a fonte ALFA ou
GAMA praticamente só para ativar."*

O relógio mora no `TrbSt_X` e só acumulava `get_rtime()`; não havia evento que o zerasse com
a trava de pé. Com ALFA quem renova é a borda de entrada, no `Religa_Fonte`; sem ALFA é o
`Delta_Se_Encerra`, que generalizou o `Disparo_Unico` da 1.0.21 — *"o DELTA se encerra
sozinho, logo o gatilho só ativa"*. Custo: zero variável. Nenhum dos 140 MODs da biblioteca
usa STATIC com AUTO-FIM: é correção de modelo, feita sabendo disso.

**O TURBO já cumpria A2** desde a 1.0.21. 2 ciclos, sem ALFA, TOGGLE no `CROSS`:

| | o `SQUARE` |
|---|---|
| um toque só | `0:100 100:0 150:100 250:0` |
| 2º toque aos 120 | `0:100 100:0 120:100 220:0 270:100 370:0` |

Reinicia a sequência do primeiro passo. **Foi daqui que a regra do STATIC saiu** — não de
uma invenção nova, mas do finalizador que já estava certo.

**T4 — os ciclos encerram com a fonte ainda acionada.** ALFA no `CROSS` segurado 600 ms,
2 ciclos: `0:100 100:0 150:100 250:0`. Dois ciclos e para, **com o dedo ainda no botão**. É
o que faz dos CICLOS um auto-finalizador de verdade e não um limite de repetição.

**A1 — voltar ao estado de nova chamada.** É o que as medições de A2 provam de lado: depois
que a janela vence, o toque seguinte recomeça limpo — o passo volta ao primeiro
(`Set_TrbSt_X(num, 0)`) e o DELAY recomeça a contagem (`Delay_Zerar(num)`). O MOD não fica
num estado de "já encerrei", fica num estado de "nunca fui chamado".

**A3 — o que interrompe.** AUTO-FIM de 1000 ms, ALFA no `CROSS`, e a interrupção chega aos
300:

| | o `SQUARE` |
|---|---|
| nada | `0:100 1000:0` |
| GAMA TOGGLE em **FINALIZA** | `0:100 300:0` |
| **ZETA EXCL** no alvo que sobe | `0:100 300:0` |
| **BLOK** em `BLOQUEIO` | `0:100 300:0 320:100 1020:0` |

As duas exceções do modelo conferem, e **o BLOK em BLOQUEIO é o contraexemplo que confirma
a regra**:
ele cai aos 300, volta aos 320, e a janela de 1000 ms vence aos **1020** — os 20 ms que
ficou suspenso. **Ele congela o relógio.** Não interrompe porque não deve: é a definição de
BLOQ, contínuo e reversível, e cai da decisão da `v3zm` de o BLOK suspender em vez de
desmontar. Ninguém projetou o congelamento explicitamente; ele é consequência, e está
medido.

Desde a 1.0.44 o BLOK tem um segundo modo, `FINALIZA`, e **nesse modo ele deixa de ser o
contraexemplo**: passa a interromper como o GAMA FINALIZA, porque é o que ele faz — o
`BTN_FN_Blok_Fin_v3` roda no estágio dos gatilhos e desliga a instância, em vez de parar na
porta da resposta. A linha medida da tabela acima continua valendo para `BLOQUEIO`, que é o
padrão.

**A4 — a posição em que o GAMA fica, e as três auto-finalizações.** A regra, enunciada
pelo Daniel em 08/12/2026 depois de uma pergunta que começou no DIRECT:

> Por via de regra, padrão, toda auto finalização concluída pelo DELTA coloca GAMA na
> posição de ligar novamente.

**Vale, e vale por construção, não por coincidência.** Toda auto-finalização que encerra o
MOD executa a mesma linha — `Inst_Ativa = Inst_Ativa & (~(1 << (num - 1)))` — e esse bit *é*
a posição da chave do GAMA. Apagar o estado e devolver o GAMA ao LIGA não são duas
consequências: são a mesma operação. Medido com o GAMA em ALTERNA, cenas `D1`, `D3` e `D4`:

| o que encerra | o gatilho de 1 a 4 toques, e o destino |
|---|---|
| **DIRECT sem ALFA** (`v3zp`, derivado) | quatro toques iguais, quatro pulsos: `100:100 160:0 400:100 460:0 700:100 760:0 1000:100 1060:0` |
| **STATIC com AUTO-FIM**, sem ALFA | `100:100 600:0 1360:100 1860:0` — cai sozinho, e **um** toque religa |
| **TURBO com CICLOS**, sem ALFA | `100:100 350:0 1360:100 1610:0` — idem |

As duas vias são diferentes por dentro, e vale saber qual é qual. No STATIC e no TURBO o
`Toggle_Inst` **se recusa a inverter** o bit e renova a janela — é a A2 acima. No DIRECT ele
inverte normalmente; só que o estado já se apagou sozinho na soltura, então inverter
significa **ligar**. O efeito é o mesmo; a diferença aparece quando o estado *não* se
apagou, que é o caso inerte do HOLD ATÉ (§5.5).

**A exceção é de nome, não de regra: o STATIC com ALFA.** O `Estatc_Autofim` tem dois modos,
e só o modo 1 (sem ALFA) encerra o MOD. No modo 0, que é o STATIC **com** fonte, ele faz
`Set_Estatc_Travado(num, 0)` e `Set_Estatc_Teto(num, 1)` e **nunca toca no `Inst_Ativa`** —
encerra a **trava**, não o MOD. Não é auto-finalização do DELTA: é o mesmo campo da tela
servindo a duas funções. Medido, cenas `D7` e `D8` — STATIC com ALFA no `LY`, AUTO-FIM de
500 ms, destino `RY`:

| cena | o `RY` |
|---|---|
| `LY` de 200 a 900 (atravessa a janela) e de novo de 1100 a 1400 | `200:100 900:0 1100:100 1400:0` |
| controle, o mesmo com **um** toque no GAMA antes (que aí desliga de verdade) | nada |

O MOD segue respondendo depois da janela. O controle é o que faz a cena poder falhar: sem
ele, um MOD quebrado sairia igual.

**O TURBO com CICLOS apaga o estado com ALFA ou sem ALFA.** Aqui a simetria com o STATIC
não vale, e a razão está no código: o `Disparo_Unico`, que alimenta o `Delta_Se_Encerra`,
**exige** `FONTE_NENHUMA`; mas o ramo que de fato encerra a rajada não exige nada disso —
`if(Get_Turbo_Ciclos(num) > 0 && ...)` e pronto, sem trava de fonte. A decisão é da `v3y`,
escrita no comentário: *"uma instancia que terminou a rajada nao pode seguir 'ligada'
bloqueando terceiros"*.

Quem rearma depois disso é a regra da 1.0.13, **"quem tem chave manda na chave"**. É o
modelo do Daniel: *"o correto é o TURBO com ciclo encerrar a sequência e ALFA (sem GAMA)
chamar a sequência novamente"*. Medido, cenas `D5`, `D6` e `D6b` — ciclos = 1, ALFA no `L2`:

| cena | o `L1` |
|---|---|
| **sem GAMA**, `L2` segurado de 100 a 1500 | `100:100 350:0` — encerra a sequência, e não entra em loop |
| **sem GAMA**, `L2` sobe aos 100 **e de novo** aos 1360 | `100:100 350:0 1360:100 1610:0` — o ALFA chama a sequência novamente |
| **com GAMA** de estado, as mesmas duas subidas | `100:100 350:0` — a segunda subida não faz nada |

Uma sequência por **subida** do ALFA: segurar não repete, soltar e apertar repete. É o que o
modelo pede. A terceira linha não contradiz isso — é a outra metade do mesmo modelo: havendo
gatilho de estado, o `Inst_Ativa` passa a pertencer a ele e o ALFA deixa de religar (§4.6).
Na prática: **TURBO com ciclos + ALFA + gatilho de estado dá uma rajada por acionamento do
GATILHO, não da fonte.** Querendo uma rajada por acionamento do ALFA, o MOD não pode ter
gatilho de estado — ou o gatilho tem de estar marcado FINALIZA, que é o caminho que devolve
o religar ao ALFA. A saída também está medida: com o `TOGGLE` marcado FINALIZA, as
duas subidas do `L2` voltam a dar duas rajadas.

**A auditoria passou a avisar dessa combinação na 1.0.46**, como observação e não como
alerta, porque não é defeito — é surpresa. O aviso diz quem rearma, que segurar ou repetir o
ALFA não repete, e as duas saídas. A verificação dele está no `testa_dom.js`, com um controle
por cláusula da condição: ciclos em ATIVO, sem ALFA, gatilho em FINALIZA, sem gatilho nenhum
e DELTA DIRECT — cada um derruba o aviso, e o conjunto falha contra o app da 1.0.45.

**E o congelamento do relógio vale para o ZETA BLOQ também.** A A3 acima já media isso para
o BLOK em `BLOQUEIO`, com 20 ms de suspensão adiando a janela de 1000 para 1020 — margem
pequena o bastante para alguém duvidar. Cenas `D9` e `D10`, agora com o BLOQ do ZETA e
margem grande: STATIC sem ALFA, AUTO-FIM de 500 ms, suspenso de 250 a 390.

| cena | o destino |
|---|---|
| com BLOQ | `100:100 250:0 390:100 740:0` |
| controle, sem BLOQ | `100:100 600:0` |

140 ms suspenso, e a queda vai de 600 para **740**. O relógio não reinicia nem ignora a
suspensão: **pausa e retoma.** Os dois caminhos que suspendem congelam, e é consequência da
`v3zm`, não projeto — mas agora está medido nos dois.

### 5.7 Em aberto

1. ~~O MULT do STATIC com fonte de botão~~ — **decidido em 05/12/2026: fica assim, e a tela
   passa a dizer por quê.** O Daniel decidiu ao contrário da proposta: *"se a fonte
   ALFA/GAMA é botão e não é eixo ou gatilho, multiplicador não faz sentido"*. O
   `Estatc_Val` continua devolvendo 100 fixo e o MULT continua escondido — mas a seção BETA
   deixou de ser uma ausência e passou a ser uma frase que explica a ausência. Era o item 5
   do plano; sai do plano decidido.
2. ~~Travar um eixo para trás com fonte de botão é impossível~~ — **consertado na 1.0.18**
   (§5.4). O que não fazia sentido com fonte de botão era o MULT, não o SINAL: a fonte não
   tem lado, o **destino** tem. O `Executar_Estatc_Fonte` zerava o `Estatc_Neg` na borda do
   travamento e descartava o DIR gravado em silêncio; agora o lê. Na tela o `SINAL` aparece
   sozinho, só no STATIC com destino de eixo. Impacto na biblioteca: 0 MOD em 140, porque
   todos estão gravados em ABS, que é positivo — o que o motor já fazia.
3. **Acima de x1.0 não existe no STATIC nem no TURBO**, e a tela oferece x1.1 a x1.9 nos
   dois. No DIRECT com fonte analógica essas nove posições são a razão de ser da lista — a
   saturação antecipada é técnica de jogo, não defeito (§3.8, item 4). Nos outros dois a base
   já é 100, então as mesmas nove não fazem nada. Uma lista só, útil num DELTA e inerte em
   dois, sem que a tela separe os casos.
4. **As 4 posições livres do AUTO-FIM** (12 de 16 usadas). Ficam anotadas; não há pedido
   para elas.
5. ~~O DIRECT com fonte GAMA entrega um comando útil em um dos cinco gestos~~ —
   **a conta estava errada e o silêncio foi fechado na 1.0.47.** São **três dos cinco**,
   medido em 08/12/2026 (§5.5): entregam o TOGGLE, o HOLD APÓS e o 2CLK, que disparam com o
   botão ainda apertado; não entregam o HOLD ATÉ e o AFTER, que disparam na soltura ou
   depois dela, quando o botão que o DIRECT espelha já é zero. A conta errada escondia o
   problema real — não são quatro gestos que entregam pouco, são **dois** que não entregam
   nada, nunca.
   A auditoria avisava desde a 1.0.18, nos dois níveis: alerta vermelho quando *todos* os
   gatilhos em ALTERNA são dos dois inertes, observação quando só parte deles é. O que
   faltava era a **tela**, que deixava escolher o gesto inerte sem dizer nada no momento da
   escolha — quem lia a auditoria descobria, quem não lia, não. Desde a 1.0.47 a seção GAMA
   traz a frase, com as mesmas duas redações da auditoria, e só quando há gatilho inerte
   configurado. As duas leem a **mesma função** (`gamaSoltura`), porque conta repetida é
   conta que diverge na próxima mudança; o `testa_dom.js` compara as duas em oito casos e
   falha se divergirem.

6. **O aviso do gesto inerte não existe no OLED** — *parado em 09/12/2026, a pedido do
   Daniel ("deixe quieto, por enquanto"), e com o motivo medido.* O aviso do item 5 mora
   só no app: na auditoria desde a 1.0.18 e na tela do GAMA desde a 1.0.47. Na tela do
   Cronus, quem escolhe HOLD em ATÉ ou AFTER num MOD de DELTA DIRECT sem ALFA não é
   avisado de nada.

   **A geometria é o que trava.** A tela 103 (`GAMA`, config de um gatilho) usa quatro
   linhas — cabeçalho, botão, `MODO:` e `VE:` — e sobra **uma**, a de `y=52`, que nas
   outras telas é a dos comandos. Na fonte `f0`, a 7 px por caractere, começando em `x=5`,
   cabem **17 caracteres**. A frase mais curta do app tem bem mais, e encurtá-la até caber
   produziria sigla — que numa ferramenta de acessibilidade é pior que silêncio, pela mesma
   regra que mantém o aviso do app escondido quando não há gesto inerte configurado.

   **E há uma segunda dificuldade, que não é de espaço:** a condição é do MOD inteiro, não
   do gatilho. O `gamaSoltura` precisa saber se *sobra* algum gesto apertado e qual é o
   DELTA — e a tela 103 mostra **um** gatilho de cada vez. O aviso teria de nascer na tela
   102 (a lista) ou na do DELTA, que são outras duas telas, não esta.

   Fica anotado para não reabrir a discussão do zero. Se um dia entrar, o lugar provável é
   um marcador de um caractere na lista da tela 102, não uma frase.

---

## 6. ZETA (a relação com os outros MODs)

Para repetir esta seção: `cd ferramentas && python3 medir.py zeta`, e as cenas novas desta
seção estão em `ferramentas/mede_zeta.py`. Medida nas duas linhas, saída idêntica.

### 6.1 O que é

**O ZETA é o único estágio que não fala do próprio MOD.** O DOMÍNIO diz onde ele vale, o
ALFA o que ele escuta, o BETA sob que condições, o GAMA o que o liga, o DELTA o que ele
entrega — e o ZETA diz **o que ele faz com os outros 29**.

São três relações, e um MOD pode ter as três ao mesmo tempo, cada uma com a sua lista:

| | em uma linha | reversível? |
|---|---|---|
| **ASSOC** | adoção: um MOD sem ALFA passa a ser acionado pelo acionamento de outro | — |
| **EXCL** | exclusão: quando o outro sobe, eu **caio** | **não** |
| **BLOQ** | bloqueio: **enquanto** a resposta do outro estiver de pé, eu me calo | **sim** |

**As três não moram nos 96 bits.** Vêm como chamadas de `Zeta_Um(orig, excl, assoc, bloq)`
dentro do `Config_Zeta()`, que o app emite e o script reaplica a cada boot — como o
FINALIZA (`Zeta_Fin`) e o botão BLOK (`Zeta_Blk`).

### 6.2 A máscara é da vítima, não do agressor

Isto não é detalhe de implementação, é o significado do campo, e é fácil de ler ao contrário.

No EXCL e no BLOQ, a lista que um MOD carrega é **quem age sobre ele**:

| o campo | se lê |
|---|---|
| `EXCL` do MOD 07 contém o MOD 03 | *"quando o 03 subir, **eu**, o 07, caio"* |
| `BLOQ` do MOD 07 contém o MOD 03 | *"enquanto o 03 responder, **eu**, o 07, me calo"* |

No código é literal: o `Computar_Excl_Instancia_v3(m)` lê `Get_F1_Excl(m)` e, achando um bit
comum com quem acabou de subir, veta **o próprio `m`**. Medido — com a máscara só no MOD 02
apontando para o MOD 01, e o MOD 01 já de pé, **nada acontece**, porque não há borda de
subida do 01 para vetar o 02:

| cena | `RX` (MOD 01) | `RY` (MOD 02) |
|---|---|---|
| `EXCL` só no MOD 02 → MOD 01 | `0:80` … `600:0` | `300:70 450:0` |
| **igual ao controle sem ZETA nenhum** | idem | idem |
| `EXCL` nos dois sentidos | `0:80` **`310:0`** | `300:70 450:0` |

Na última, o MOD 01 cai **10 ms** (um quadro) depois de o MOD 02 subir — e é o MOD 01 quem
cai, porque é ele que carrega a máscara apontando para o 02.

### 6.3 ASSOC — a adoção

**O órfão herda o acionamento, não a resposta.** Um MOD sem ALFA não tem o que escutar: ele
só vive pelo ZETA ASSOC, e nas palavras do Daniel:

> ASSOC: o MOD órfão herda o acionamento do alvo (DELTA do associado), mas subordinado
> TOTALMENTE ao próprio BETA.

Confere, e a medição precisa a parte que a frase comprime. O `Valor_Alvo_Assoc` caminha pela
máscara do órfão, acha o primeiro MOD **com fonte de verdade** e devolve
`Cond_Aplicar_Fonte(alvo, Ler_Fonte(alvo))` — o valor do ALFA do alvo **já passado pelo BETA
do alvo**. O órfão então entrega esse valor pelo **seu próprio** DELTA. Quatro medidas, com
a matriz em `LX → RX` e o órfão em `→ RY`, `LX = 80`:

| cena | `RX` | `RY` | o que prova |
|---|---|---|---|
| os dois com MULT x1.0 | `80` | `80` | o órfão espelha o acionamento |
| **MULT do órfão** x0.5 | `80` | **`40`** | **o BETA do órfão vale** |
| **MULT da matriz** x0.5 | `40` | `40` | o da matriz também — ele vem embutido no valor |
| **órfão com DELTA STATIC** | `80` | **`100`** | **a resposta é o DELTA DELE**, não o da matriz |
| órfão com gatilho TOGGLE nunca tocado | `80` | **nada** | **o GAMA do órfão vale** |
| matriz com `THR_IN 50` e `LX = 20` | nada | nada | a zona da **matriz** é o portão de entrada |

Então a subordinação é dupla, e nesta ordem: **a matriz decide se há valor e qual é; o órfão
decide se entrega, como e quanto.** Se o órfão tem gatilho e ele está desligado, não sai
nada — por mais que a matriz esteja operando. É o que o Daniel quer dizer com *"subordinado
TOTALMENTE ao próprio BETA"*, e vale também para o GAMA dele.

Dois detalhes do mecanismo, lidos no `Valor_Alvo_Assoc`:

- **A adoção é transitiva, até 4 níveis.** Um órfão associado a outro órfão sobe a cadeia
  até achar quem tem fonte (`Va_Nv < 4`), e um `Va_Visto` impede o ciclo.
- **O alvo precisa estar na zona.** Fora dela o retorno é `VA_NADA`, e aí o órfão não tem o
  que entregar.

### 6.4 EXCL — a exclusão, e ela não devolve

> EXCL: a ordem de exclusão desce junto o operante.

Confere, e é mais forte do que "desligar": o perdedor é **desarmado**. O
`Computar_Excl_Instancia_v3` limpa o `Inst_Ativa`, marca o `Resp_Off_Fonte`, zera o
`TrbSt_X` e destrava o `Estatc_Travado`. Uma rajada TURBO no meio para; um eixo travado pelo
STATIC solta.

**E a entrada fica sendo a borda de subida, não o estado.** Medido: o MOD 01 operando desde
`t=0`, o MOD 02 subindo em 300 e caindo em 450 —

| | `RX` (o excluído) |
|---|---|
| com `EXCL` | `0:80` **`310:0`** — e **não volta em 450** |
| sem `EXCL` | `0:80` … `600:0` |

O `RX` não retorna quando o MOD 02 cai. O veto é um bit próprio (`Excl_Veto`) que só se
limpa quando **as condições internas do excluído o reativam** — a entrada tem de sair da
zona e voltar. Em jogo: você perdeu o MOD, e para tê-lo de volta solta e aciona de novo.

É a diferença de propósito entre as duas relações. **O EXCL é para coisas que não podem
coexistir** — dois MODs disputando o mesmo eixo, dois modos de direção. Quem acionou por
último fica, e o outro sai de cena inteiro.

### 6.5 BLOQ — o bloqueio, e o que ele NÃO é

Aqui havia uma confusão minha, que o Daniel corrigiu:

> "BLOQ — veto: enquanto o botão BLOK estiver valendo, o MOD não responde" — enquanto
> **DELTA do BLOQ** estiver ativo, o bloqueio acontece… não confunda com **BLOK do GAMA**.

Ele está certo, e são dois mecanismos distintos que o nome aproxima:

| | o que é | onde mora | quem o lê |
|---|---|---|---|
| **BLOQ** (ZETA) | *enquanto a **resposta** do outro MOD estiver de pé* | `Zeta_Um`, campo `bloq` | `Bloq_Mask`, via `Bloq_Resp_Ativa_v3` |
| **BLOK** (GAMA) em `BLOQUEIO` | *enquanto **este botão** estiver segurado* | `Zeta_Blk` | `BTN_FN_Bloqueia_v3`, via `Get_Blok` |
| **BLOK** (GAMA) em `FINALIZA` | *apertar **este botão** desliga o MOD* | `Zeta_Blk` + bit 9 de `Fin_nn` | `BTN_FN_Blok_Fin_v3` |

O BLOQ não olha botão nenhum. O que ele consulta é o `Bloq_Snap_Resp`, o retrato de quem
tem **resposta viva neste quadro** — e `Bloq_Resp_Ativa_v3` é exigente sobre o que conta
como viva: instância ativa, perfil ativo, destino existente, DELAY já vencido, e, sendo
TURBO, a rajada efetivamente rodando; sendo STATIC, o eixo efetivamente travado.

**E o bloqueio devolve.** É a diferença prática com o EXCL, medida na mesma cena:

| | `RX` (o bloqueado) |
|---|---|
| `BLOQ` do MOD 01 ← MOD 02 | `0:80` **`310:0`** **`450:80`** `600:0` |
| sem `BLOQ` | `0:80` … `600:0` |

O `RX` cai um quadro depois de o bloqueador subir e **retorna no quadro em que ele cai**,
com a entrada ainda de pé. Nada é desarmado: o MOD segue armado, calado enquanto o outro
fala.

**O BLOQ é para prioridade; o EXCL é para alternativa.** Querendo que a mira fina cale a
mira grossa *enquanto durar*, é BLOQ. Querendo que acionar uma **tire** a outra até novo
acionamento, é EXCL.

### 6.6 A borda que o BLOQ fabrica — e quem a lê como soltura

Isto veio de uma investigação em jogo: no GTA VI, o acelerador travado estava sendo
**encerrado ao frear**, e nada na configuração dizia que devia. A causa não estava no BLOQ
nem no gatilho; estava na **combinação** dos dois, e é um achado sobre terceiros.

O §6.5 mede que o BLOQ derruba a resposta do bloqueado e a devolve. O que não estava medido
é a consequência disso **para quem não participa da relação**: se o destino do bloqueado é
um **botão**, a queda dele é, para qualquer MOD que leia aquele botão com **FISC+DLT**, uma
**soltura** — indistinguível de um dedo saindo.

E o **AFTER** é a vítima natural, porque ele conta a partir da soltura (§4.4): ele não
precisa que ninguém aperte o botão, só que o botão **caia**.

Medido (`mede_zeta.py`, cenas C1 a C3). Quatro MODs: um STATIC que trava o `R1`, um
bloqueador no `LY`, e dois alvos sem ALFA ligados pelo mesmo `CIRCLE`, com AFTER no `R1` em
FINALIZA de 50 ms — um **com** FISC+DLT e o outro **sem**. **Ninguém toca no `R1` em
instante nenhum da cena.**

| | o `R1` (o destino travado) | o alvo **com** FISC+DLT | o alvo **sem** |
|---|---|---|---|
| **C1** com BLOQ | `0:100` **`310:0`** `450:100` | **`370:0` — morreu** | de pé |
| **C2** sem BLOQ | `0:100` (não cai) | de pé | de pé |
| **C3** com BLOQ, nenhum dos dois com FISC+DLT | `0:100` `310:0` `450:100` | — | de pé |

Lê-se assim: o `R1` cai aos **310** porque o bloqueador subiu aos 300, e **60 ms depois** o
alvo que enxerga o DELTA está desligado — os 50 ms do AFTER mais a volta de atraso do VE.
A **C2** mostra que a cena pode falhar: sem o BLOQ o `R1` não cai e ninguém morre. A **C3**
isola a causa: o `R1` cai igual e **ninguém morre**, porque ninguém está lendo a borda.

**Por que a cena usa DELTA STATIC e não DIRECT.** Num DIRECT a queda do destino se confunde
com a fonte saindo da zona, e quem olha a cena atribui tudo ao ALFA. No STATIC a entrada não
muda, o MOD segue ligado, e o destino cai mesmo assim: não há outra explicação possível.
O `mede_zeta.py` media o BLOQ só em DIRECT, e é por isso que este achado ficou cinco
versões invisível.

**E a volta também é uma borda.** Medir só a queda contava metade: quando a suspensão
acaba, o destino **sobe de novo**, e isso chega ao mesmo gatilho como um **aperto**. As
cenas C4 e C5 fecham o quadro:

| | o que se mede |
|---|---|
| **C4** o emissor suspenso por **GAMA BLOK** em vez de ZETA BLOQ | **o mesmo**: o `R1` cai aos **300** e o alvo com FISC+DLT morre aos **360** |
| **C5** o alvo com **TOGGLE** (que lê o aperto, não a soltura) | liga aos **110** na subida do `R1`, e **desliga aos 460** na volta dele |

No C5 ninguém tocou no `R1` em instante nenhum, e o MOD foi **ligado e desligado**. Os dez
milissegundos de diferença entre o C1 (`310`) e o C4 (`300`) também têm razão: o ZETA BLOQ
consulta a **resposta** de um terceiro, que só fica pronta no fim da volta; o GAMA BLOK lê
o **botão**, que já está lá.

Então a suspensão não fabrica *uma* borda: fabrica o **gesto inteiro** — soltura, e aperto
quando ela acaba. Isso alcança os cinco gatilhos, não só o AFTER:

| quem reage à **soltura** | quem reage ao **aperto** |
|---|---|
| AFTER, HOLD `ATÉ` | 2CLK, TOGGLE, HOLD `APÓS`, BLOK |

**Nada aqui é defeito do motor.** O BLOQ faz o que deve (suspende a resposta), o FISC+DLT
faz o que deve (conta o que o DELTA escreve), e o AFTER faz o que deve (conta da soltura).
A soma é que surpreende, e o que faltava era estar escrito — e avisado. A regra prática:

> Um MOD cujo GAMA lê um botão com **FISC+DLT** está lendo, também, **toda suspensão** de
> quem escreve naquele botão — e a suspensão chega como um gesto completo, soltura e
> aperto. Querendo ler só o dedo, use `FISC`.

**O app avisa.** Desde a 1.0.23/1.0.44 a auditoria do MOD diz *"Gesto fantasma"* quando o
botão de um gatilho em FISC+DLT é escrito, no mesmo domínio, por um MOD que pode ser
**suspenso** — ZETA BLOQ ou GAMA BLOK em `BLOQUEIO`. Só esses dois: o EXCL e o BLOK em
`FINALIZA` **desligam e não devolvem**, então não produzem o par de bordas, e acender o
mesmo aviso neles transformaria o aviso em ruído. A verificação do `testa_dom.js` guarda os
dois lados dessa linha — ela reprova se o aviso sumir e reprova se ele alargar.

#### E a forma simples, que não precisa de suspensão nenhuma

A 6.6 inteira trata da borda que a **suspensão** fabrica. Falta dizer a forma mais comum, e
ela é mais curta: o emissor apenas **responde**. O botão **sobe**, e um gatilho de terceiro
com FISC+DLT conta aquela subida como se fosse um dedo. Se esse gatilho está em
`MODO:FINALIZA`, **a saída de um MOD encerra o outro.**

Isto **não é relação de ZETA**, e é por isso que ninguém a encontra: ela não aparece na tela
do ZETA, porque não mora lá. Ela mora **entre o DELTA de um MOD e o GAMA do outro** — duas
telas diferentes, de dois MODs diferentes, e nenhuma das duas mostra a outra ponta.

Medido em 09/12/2026, cenas **E1 a E5** do `mede_zeta.py`. O emissor é um STATIC com ALFA no
`LX` que trava o `R1`; a vítima é um STATIC que responde no `L1`, ligada por um TOGGLE no
`CIRCLE`, e cujo **HOLD `APÓS` de 50 ms lê o `R1`** — ninguém toca no `R1` em instante algum:

| cena | o gatilho da vítima | o que saiu |
|---|---|---|
| **E1** | FINALIZA + FISC+DLT | o `R1` sobe aos **250**, o `L1` cai aos **310** |
| **E2** | FINALIZA + **FISC** | o `R1` sobe igual e **ninguém cai** |
| **E3** | **ALTERNA** + FISC+DLT | cai aos **310** — igual ao E1 |

O **HOLD `APÓS`** é o gatilho da cena porque ele dispara com o botão **ainda em pé**, que é
exatamente o estado que um STATIC travado produz. O AFTER da 6.6 não serviria aqui: ele
conta a partir da *soltura*, e o que se mede aqui é a *subida*.

#### O que separa o FINALIZA do ALTERNA é o segundo acionamento

O E3 mostra que na **primeira** vez os dois modos são indistinguíveis: a vítima estava
ligada, e tanto encerrar quanto alternar a desligam, no mesmo milissegundo. Pondo o `LX` a
entrar na zona **duas** vezes, a diferença aparece inteira:

| o gatilho da vítima | 1ª subida do `R1` (250) | 2ª subida (750) | |
|---|---|---|---|
| **FINALIZA** | cai aos **310** | **não volta** | E4 |
| **ALTERNA** | cai aos **310** | **volta aos 810** | E5 |

Os 810 são os 750 da subida mais os 50 ms do HOLD mais a volta de 10 ms do VE — a mesma
conta dos 310. **O FINALIZA é de mão única; o ALTERNA se desfaz no acionamento seguinte.**

**É por isso que o app avisa só no FINALIZA.** Encadear MODs é o que o FISC+DLT existe para
fazer, e a própria ajuda do app ensina a fazê-lo; acender o aviso no ALTERNA seria acender
em todo encadeamento, e aviso que acende sempre deixa de ser lido. Desde a 1.0.28/1.0.50 a
auditoria mostra a relação **pelos dois lados** — *"Encerrado por outro MOD"* na vítima e
*"Este MOD encerra outro"* no emissor —, nomeando o MOD e o gatilho, porque o conteúdo do
aviso não é um juízo, é a **lista**. O `testa_dom.js` guarda as duas direções e cinco
controles, um por cláusula.

**Eixo não entra, e isso é do motor, não recorte do app:** o `Ve_Liga` recusa `b > 13` e o
`Ler_Fonte` do ALFA lê só `get_ival`, o físico. Nenhum MOD alcança outro por um eixo, nem
pelo ALFA nem pelo GAMA. `TOUCH` e `SHARE` também ficam fora, porque nenhum MOD escreve
neles.

### 6.7 A ordem dentro do quadro

O `Run_Instance_v3` consulta as três em pontos diferentes, e a ordem explica mais de um
comportamento desta seção:

```
1. perfil atual marcado?                      -> se nao, sai
2. Ent_Trava (a entrada presa do quadro anterior)
3. os gatilhos (GAMA), BTN_FN_Blok_Fin_v3 inclusive (BLOK em FINALIZA)
4. Suprime_Gatilhos / Religa_Fonte / Suprime_Fonte   (o PASSIVO)
5. Inst_Esta_Ativa?                            -> se nao, sai
6. Bloq_Mask   (ZETA BLOQ)                     -> se bloqueado, sai
7. Excl_Veto   (ZETA EXCL)                     -> se vetado, sai
8. Assoc_Mask  (ZETA ASSOC)                    -> orfao sem matriz de pe, sai
9. BTN_FN_Bloqueia_v3 (BLOK em BLOQUEIO)       -> se segurado, sai
10. o DELTA
```

**A supressão do PASSIVO está no passo 4 e as três relações do ZETA nos passos 6 a 8.** É a
razão medida do item 6 do [`COMPORTAMENTO.md`](COMPORTAMENTO.md): o ZETA não alcança a
supressão porque ela já aconteceu quando o ZETA é consultado. Não é esquecimento, é ordem.

### 6.8 Em aberto

Nada. As três relações conferem com o modelo do Daniel, e as duas correções desta seção —
a máscara ser da vítima e o BLOQ ser a resposta e não o botão — eram da **descrição**, não
do motor. A borda do §6.6 é da mesma natureza: o motor estava certo, a documentação é que
não contava a interação.

---

## 7. Os menus e a tela

Para repetir esta seção: `cd ferramentas && python3 mede_tela.py`. Vinte e três cenas, cada
uma com o seu controle ao lado. Medida nas duas linhas, saída idêntica.

**O que este banco mede, e nenhum outro media: o aparelho, não um MOD.** As outras baterias
perguntam *"a resposta saiu?"*; esta pergunta *"o menu abriu?"*, *"o domínio trocou?"*, *"o
aparelho congelou?"* — e todas se respondem pelo mesmo instrumento, porque **um aparelho
congelado não responde**. O MOD_01 de todas as cenas é só um indicador: `LX → RX`, sem
gatilho, sempre de pé. **Se o `RX` cai sem o `LX` cair, foi o aparelho.**

O que o instrumento **não** mede: o que está *escrito* no OLED. Isso fica como coluna sua.

### 7.1 São dois menus, não um — e a regra é diferente em cada

| | como se abre | o que é | o que faz com o controle |
|---|---|---|---|
| **menu de status** | `OPTIONS` **solto**, sem o `R1` | o painel | **congela os MODs, e o controle fica normal** |
| **menu de configuração** (`MenuDin`) | `R1` + `OPTIONS` | o editor de MODs, 12 telas | **suprime tudo** |

**Essa é a regra, nas palavras do Daniel:** *"no primeiro menu de opções, só bloqueia os
MODs; no menu de configuração tudo é suprimido"*. Medida entrada por entrada, as 24 do
controle de uma vez (cenas T21 e T22):

| | chega ao jogo | bloqueado | o MOD |
|---|---:|---:|---|
| **menu de status** | **24** | 0 | **congelado** |
| **menu de configuração** | **0** | **24** | congelado |

O painel existe justamente para isso: o aparelho para de intervir e o jogo responde como
responderia sem o Zen. **Até a 1.0.22/1.0.43 o editor suprimia só 14 das 24** — ver a §7.3.

O `OPTIONS` do menu de status responde no **release**, não no press, e o comentário do
código diz por quê: *"soltar é o único instante em que se sabe que o aperto não era parte de
uma combinação com o `R1`"*. É o que permite aos dois menus dividirem a mesma tecla.

### 7.2 Os dois congelam os MODs — e congelar não é desligar

Uma linha governa isso:

```c
function Rodar_Mods() {
    if(CurrentMode == 0 || MenuLevel > 0 || MenuDin > 0) return;
```

**Medido.** O indicador de pé desde `t=0`, abrindo o menu de status em 100 ms e fechando em
400 ms:

| cena | `RX` |
|---|---|
| com o `OPTIONS` | `0:80` **`170:0`** **`470:80`** `640:0` |
| controle, mesmos tempos sem tocar no `OPTIONS` | `0:80` … `760:0` |
| `R1 + OPTIONS` (o `MenuDin`, que fica aberto) | `0:80` **`120:0`** — e não volta |

**O estado fica de pé e volta de onde parou.** O menu não desarma nada: uma rajada TURBO
pausada retoma, um eixo travado pelo STATIC continua travado. É a diferença entre o menu e o
`Switch_Mode`, que chama `Reset_Perfil` e limpa tudo.

### 7.3 Com o menu de configuração aberto, o controle é a navegação

O `Menu_Din_Bloqueia` zera **catorze botões** para que eles sejam a navegação e não cheguem
ao jogo. Medido: com o `MenuDin` aberto o `CROSS` não chega; sem ele, chega (`260:out6=100`).

**Até a 1.0.22/1.0.43 a lista tinha catorze nomes, e dez entradas ficavam de fora.** A
varredura das 24 dizia isto:

| | chegava ao jogo | por quê |
|---|---|---|
| os 14 botões da lista | não | é a navegação |
| os quatro **eixos** (`LX LY RX RY`) | **sim** | nenhuma razão escrita em lugar nenhum |
| o **touchpad inteiro** (`FINGER1` + as duas coordenadas) e o `TOUCH` | **sim** | idem |
| o `SHARE` | **sim** | tinha razão, e ela **morreu**: era a tela CONFIRMAR que o usava para gravar na EEPROM, e na linha RAM o `SHARE 1 s` saiu com a EEPROM |
| o `PS` | **sim** | não era calado em função nenhuma |

Em jogo isso queria dizer que **editar um MOD com o polegar encostado no analógico mexia a
câmera**, e que o dedo apoiado no touchpad voltava a desviá-la. **Hoje a lista tem 25 nomes
e a varredura dá zero.**

**Duas coisas que a varredura ensinou, e as duas eram erro de leitura:**

- **O `OPTIONS` é calado pelas doze telas, cada uma por si** — `set_val(PS5_OPTIONS, 0)` na
  primeira linha de cada `Mnu_*`. Uma versão anterior desta seção creditava o `Mnu_Lista()`
  sozinho. Ele não entrou no bloqueio em bloco de propósito: deixá-lo por tela mantém
  visível que o `OPTIONS` é tratado tela a tela.
- **O `R1` nunca passou.** A primeira varredura o deu como "chega", e era o `R1` do
  **combo de abertura** vivendo os ~20 ms antes de o `OPTIONS` fechar a combinação — ele é
  botão normal até o combo disparar. As cenas cortam por tempo por causa disso.

**E o `SHARE` entra sem quebrar o `SHARE 1 s` que grava na linha antiga**, o que parece
contradição: o `Mnu_Confirmar` detecta o gesto por `get_ival` e `get_ptime`, que leem a
**entrada**; o `set_val` mexe na **saída**. No runtime é literal — `get_ival(b)` é `IV[b]`,
`get_ptime(b)` é `PT[b]`, `set_val(b,v)` é `OV[b]=v`.

**Zerar um eixo é o repouso dele, não um valor falso: centro.** Não há borda inventada nem
para o jogo nem para o `Religa_Fonte`.

**O despacho das 12 telas** é uma cadeia de `if(MenuDin == N) { Mnu_X(); return; }`, e o
`return` não é enfeite: ele preserva o `else` da cadeia antiga. Sem ele, uma tela que muda o
`MenuDin` — e quase todas mudam — faria a tela **nova** rodar na mesma volta, com o estado a
meio caminho.

**A memória de cursor** é em duas metades, e a ordem importa: o `Menu_Din_Cursor_Salva`
guarda a posição da tela atual **antes** do despacho, e o `Menu_Din_Cursor_Troca` restaura a
da tela nova **depois** — porque as telas zeram o `Wz_SubCursor` na transição e aqui ele é
sobrescrito pelo que ficou guardado.

**Os holds:** `CIRCLE` segurado 200 ms fecha o menu, mas **só na Lista** — dentro de uma
configuração o `CIRCLE` volta um nível, e quem faz isso é o `event_release` de cada tela. O
`Flag_Circle_Hold` cai quando o `CIRCLE` é **solto**, não quando o `MenuDin` zera, e é isso
que impede o mesmo hold de fechar o menu de status logo em seguida. `SQUARE` segurado
1000 ms zera a página; na tela de DOMÍNIOS (36) "a página" é o MOD inteiro.

### 7.4 O domínio: quatro comandos, e pedir o aceso desliga

| domínio | comando |
|---|---|
| **D1** | `L1` + **duplo** `L3` |
| **D2** | `R1` + **duplo** `R3` |
| **D3** | `L1` + `L3` **segurado** (`TIME_HOLD` = 500 ms) |
| **D4** | `R1` + `R3` **segurado** |

**Pedir o domínio que já está ligado desliga.** É o que garante um domínio por vez sem uma
tecla de "sair" — `if(CurrentMode == m) CurrentMode = 0;`.

Medido, partindo do D1 aceso:

| cena | `RX` |
|---|---|
| `L1` + **duplo** `L3` | `0:80` **`200:0`** — o D1 apagou no segundo clique |
| `L1` + **um** clique só | `0:80` … `600:0` — a janela fechou, nada trocou |
| `L1` + `L3` **600 ms** | `0:80` **`620:0`** — caiu no D3, e o indicador é só do D1 |
| `L1` + `L3` **300 ms** | `0:80` … `740:0` — não chegou ao `TIME_HOLD` |

A janela do duplo clique é a mesma lista configurável dos MODs (`Dc_Janela_Ms`, 200 ms no
índice 0), e o desconto do tempo vem **antes** do teste do aperto de propósito: depois, cada
clique ganharia uma volta de folga.

**Sem domínio nenhum, nenhum menu abre.** Medido: desligando o D1 e tentando
`R1 + OPTIONS`, o `CROSS` seguinte **chega ao jogo** (`540:out6=100`) — prova que o `MenuDin`
não abriu. Quem mantém isso é o `Menu_Disponivel`, no fim da volta de propósito: já
aconteceu tudo o que podia trocar o domínio, então esta é a resposta certa para a volta
seguinte.

### 7.5 Voltar ao domínio não devolve o MOD: ele exige repouso

O `Switch_Mode` chama o `Reset_Perfil`, que faz `Ent_Trava = 0x7FFFFFFF` — *"nenhuma
instância opera até passar por repouso"*. Então não basta o domínio voltar:

| cena | `RX` |
|---|---|
| `LX` de pé; desliga o D1; **religa** — o `LX` nunca caiu | `0:80` `200:0` — **e não volta** |
| o mesmo, **soltando o `LX`** antes de religar | `0:80` `200:0` **`720:80`** `1020:0` |

Isto é proteção, não defeito: é o que impede o acionamento do domínio velho de virar
acionamento no domínio novo. Vale a pena saber porque em jogo parece que o MOD "não voltou"
— ele voltou, e está esperando você soltar.

### 7.6 A tela, e os dois utilitários do domínio

**O OLED não é redesenhado a cada volta**, e não poderia ser: escrever nele é caro e a volta
do Zen é de 10 ms. São quatro motivos para desenhar — o redesenho agendado por
`Tela_Trocando` venceu, o `PS` está pressionado (*"você quer ver em que domínio está"*), o
`OLED_Timer` acabou (apaga sozinho, para não marcar o painel), ou o `CurrentMode` mudou.

Dois utilitários vivem **dentro** do domínio, junto com os MODs:

- **O anulamento do touchpad.** Com o dedo apoiado o jogo entende toque e desvia a câmera; o
  `Util_Touchpad` anula o touchpad inteiro — o toque e as duas coordenadas. **Nasce
  desligado**, e isso está medido: num aparelho recém-ligado o dedo apoiado **chega ao
  jogo** (`0:out22=100 0:out24=60`). `L2` + duplo `DOWN`, com o menu de status aberto,
  alterna; depois de alternar e fechar o menu, **nada chega** (medido).
- **O `SHARE` por toque.** O `SHARE` abre a tela de captura e tira você do jogo; trocado por
  um toque curto no touchpad, que é o gesto que o jogo espera.

**E há um efeito colateral aqui que vale saber**, porque é a armadilha em que esta própria
bateria caiu: o `Util_Touchpad` vive **dentro** do `Rodar_Mods`, que o `MenuLevel` barra.
Então **abrir o menu de status devolve o touchpad ao jogo** enquanto ele estiver aberto:

| cena | o dedo chega ao jogo? |
|---|---|
| touchpad anulado, menu fechado | **não** |
| touchpad anulado, **menu de status aberto** | **sim** (`860:out22=100`) |

**E isto, que parecia defeito, é a regra da §7.1 funcionando.** O anulamento do touchpad é
um utilitário de MOD, e o menu de status **congela os MODs** — então ele congela junto, e o
controle volta a ser o controle. Era o item 2 do "em aberto" desta seção; a regra do Daniel
o resolveu sem uma linha de código. No menu de **configuração** o touchpad não passa mais,
porque lá a supressão é de tudo.

### 7.7 Em aberto

1. ~~Os quatro eixos não são bloqueados pelo menu de configuração~~ — **feito na
   1.0.22/1.0.43**, e junto com eles o touchpad inteiro, o `TOUCH`, o `SHARE` e o `PS`. A
   lista passou de 14 para 25 nomes e a varredura das 24 entradas dá **zero chegando**
   (§7.3). Quem fechou o item foi a regra, não a medição: *"no menu de configuração tudo é
   suprimido"*.
2. ~~O menu de status devolve o touchpad~~ — **não era defeito, era a regra** (§7.6). O
   anulamento do touchpad é utilitário de MOD, e o painel congela os MODs. A pergunta que
   eu tinha deixado em aberto — *o que, do aparelho, continua valendo enquanto um menu está
   aberto?* — tem resposta, e são duas: no painel, **tudo**; no editor, **nada**.
3. ~~O que o OLED diz é a única parte desta seção que eu não consigo medir~~ — **passou a
   ser medido**, e a §7.8 é o resultado. O `print` do runtime relata o que escreve, e as
   quinze telas saem pelo próprio `Update_OLED`. Sobraram três itens novos, abaixo.


### 7.8 O que cada tela mostra — medido, não lido

Esta era a única coluna do manual sem instrumento. As outras baterias perguntam *"a resposta
saiu?"* ou *"o sinal chegou ao jogo?"*; nenhuma delas vê o visor, e o conteúdo das telas
ficava **lido no código** — que é a coluna do meio, não a terceira.

**Como passou a ser medido.** O `print` do runtime só contava: `PRINTS` dizia *quanto* se
desenhou e nada sobre *o quê*. No GPC toda chamada é `print(x, y, fonte, fundo, NOME[0])`, e
o `gpc2c` transpila `const string` para `const char *` — então o 5º argumento chegava como
um `char` e a string se perdia. Com o `print` virando **macro**, `&(e)` devolve `&NOME[0]`:
o ponteiro da string. **E isso não é truque — `&NOME[i]` é exatamente a semântica do `print`
do GPC**, que imprime a partir do índice dado. Conferido: as **311** chamadas do script usam
a forma `NOME[0]`. Fica atrás da variável de ambiente `DSIG_OLED`, então os outros nove
instrumentos não mudam de saída — os hashes do fuzz seguem inalterados.

Para repetir: `cd ferramentas && python3 mede_oled.py` (as telas) e
`python3 mede_oled.py beta` (a tela que mais muda). Saída idêntica nas duas linhas.

#### O esqueleto, comum a quase todas

| | |
|---|---|
| `y=2` | o nome da tela à esquerda, e o MOD em edição em `x=78` |
| `y=11` | uma régua de 1 px, que não aparece no relatório porque é `rect_oled` |
| `y=16` e `y=36` | as duas linhas de conteúdo — é uma janela de duas linhas sobre listas maiores |
| `y=14` / `y=52` em `x=120` | as setas `^` e `v`, que só aparecem quando há o que rolar |
| `y=52` | o rodapé de ajuda |

Os rodapés são três, e cada um diz o que aquela tela faz com `L1`/`R1`: `LT/RT X_OK O_SAI`
nas telas de campo, `X_CONFIG LR_PAG` nas duas que são listas de sub-itens (102 e 107), e
`L2+UPDW MOVE` na lista de MODs, onde `L2` + `UP`/`DOWN` reordena.

#### O rótulo do MOD: `MOD_nn`, ou o nome que o app deu

Os trinta `const string LBL_nn` do script nasciam `"MOD_01"`..`"MOD_30"` e ficavam assim.
Desde a **1.0.29/1.0.51** o app escreve neles, pela mesma estrada que já levava o nome do
jogo e os quatro nomes de domínio: o `Print_Inst_Label` **não mudou**, e por isso o recurso
**não custa um byte de código** no Cronus — o que muda é o texto do `const string`, não a
contagem de nada.

O teto é **7 caracteres**, e é medido, não escolhido. O rótulo é impresso em quatro `x`
diferentes, e manda o mais apertado:

| onde | `x` | o limite | cabem |
|---|---:|---:|---:|
| **cabeçalho do wizard** (`MenuDin` 100..107) | **78** | a borda, 128 | **7** — terminam em 127 |
| cabeçalho, duas variantes | 72 · 70 | 128 | 8 |
| lista do ZETA (`Print_Mod_Row_v3`) | 30 | 128 | 14 |
| lista de MODs (`Print_Inst_Row`) | 5 | o indicador em 100 | 13 |

São os mesmos 7 px por caractere que a v7i comprovou no aparelho (§6.6). O oitavo caractere
a `x=78` iria a 134, e `MOD_01` — o rótulo de sempre — já ocupa 6 dos 7.

**O `testa_tabelas.py` lê esses `x` do script** e exige que o teto do app caiba no mais
apertado deles. É a única verificação do projeto que resolve um `x` que é *parâmetro* de
função: o `LARGURA` da §6.6 só vê `print` com `x` literal, e aqui o `x` vem de quem chama.
Mover a coluna sem baixar o teto reprova, e subir o teto sem mover a coluna também —
medido nas duas direções.

O nome é saneado pela **mesma regra** do nome do jogo e dos domínios (o `asciiOled`): acento
vira a letra sem acento, aspas e barra invertida saem, `/*` e `//` são desarmados. Vazio, o
OLED continua em `MOD_nn`. E a **Nota** do MOD, que é livre e longa, continua existindo só
no app — ela vira comentário no script, e comentário o `limpar.py` apaga.

#### As telas

| tela | o que mostra |
|---|---|
| **sem domínio** | o nome do jogo em duas linhas (`y=37` e `y=49`). No molde avulso sai `-TITULO-`, que é o que o app substitui |
| **com domínio** | os quatro números `1 2 3 4` em `y=7`, o nome do domínio em fonte 1 no meio, e `D-Sig` embaixo |
| **menu de status** | `Status_Menu` em fonte 1 e, embaixo, **a versão do build que está rodando** — `D-Sig RAM 1.0.22` |
| **1 — lista de MODs** | o rótulo de cada MOD, duas por vez, com o `[+]` no fim — `MOD_01`, `MOD_02`… ou o **nome** que o app deu (1.0.29/1.0.51) |
| **36 — PL_HAB** | `D1:` e `D2:` com `ON`/`OFF`, rolando para `D3` e `D4` |
| **100 — ALFA** | a fonte, `MODO:` (`ATIVO`/`PASSIVO`) e `DELAY:` — **três linhas em `y=17/27/39`** |
| **101 — BETA** | muda com a categoria da fonte; ver abaixo |
| **102 — GAMA (lista)** | os cinco gatilhos pelo nome: `2CLK`, `TOGGLE`, … |
| **103 — GAMA (config)** | o gatilho no título, o botão, `MODO:` e `VE:` — **três linhas em `y=13/26/39`** |
| **104 — DELTA (tipo)** | uma palavra só, em fonte 1 e centrada: `DIRECT`, `STATIC` ou `TURBO` |
| **105 — DELTA (destinos)** | `D1:` e `D2:` com o destino de cada |
| **106 — ZETA (seleção)** | a relação no título (`MOD_EXCL:`) e os MODs com `[ ]` ou `[X]` |
| **107 — ZETA (lista)** | as três relações: `MOD_EXCL:`, `MOD_ASSOC:`, `MOD_BLOQ:` |
| **37 — CONFIRMAR** | `[RAM]`, o aviso da 1.0.21 e o rodapé |
| **38 — DELETAR?** | `[RAM]`, `X_SIM O_NAO` em fonte 1, e `REFS AJUSTADAS` no rodapé |

#### A BETA é a tela que esconde, e ela esconde por categoria

O desenho chama `Beta_Cat(Wz_Fonte_Tipo)` e monta a lista de campos a partir dela. Medido,
com o MULT em `x1.0` e o `THR_IN` em 5:

| fonte do ALFA | a janela mostra | rolando até o fim | campos |
|---|---|---|---|
| **sem ALFA** | `MULT` + `SINAL` | — (**sem seta**) | 2, fixos |
| **eixo** (`LY`) | `MULT` + `THR_IN` | `THR_OUT` + `DIR: ABS` | 4 |
| **gatilho** (`L2`) | `MULT` + `THR_IN` | volta ao começo | 3, sem `DIR` |
| **botão** (`CROSS`) | `MULT` + `THR_IN` | `THR_OUT` + **nada** | 4, e o último é vazio |

As três primeiras linhas conferem com o modelo. **A quarta descreve uma tela que o aparelho
nunca mostra** — e descobrir isso é o assunto do item 4 abaixo.

#### Nada em aberto

A tela 103 é a única das treze sem rodapé: todas as outras têm algo em `y=52`, e ela termina
em `y=39`, porque usa `y=13/26/39` — **três** linhas, onde as outras usam duas. O espaço do
rodapé está com o terceiro campo. **Decisão do Daniel, 07/12/2026: fica como está.** Então
isto não é pendência, é o desenho daquela tela: a mais funda do wizard, e a única que não
escreve como sair dela.

#### A terceira armadilha, e esta derrubou dois achados meus

A primeira versão desta seção trazia dois itens em aberto que **não existem**, e vale mais
registrá-los do que apagá-los, porque o erro é da espécie que volta.

Eu havia escrito que a BETA do aparelho oferece a um ALFA de **botão** o `MULT`, o `THR_IN`
e o `THR_OUT` que o app esconde desde a 1.0.18 — as duas faces da mesma configuração
discordando — e que o quarto campo é uma linha em branco que o cursor alcança. As duas
coisas estão no desenho, e a medição acima é real. **Mas a tela não é alcançável.** Os dois
únicos lugares do script inteiro que escrevem `MenuDin = 101` são o `R1` da ALFA
(`Mnu_Alfa`) e o `L1` da GAMA (`Mnu_Gama_Lista`), e **os dois desviam** quando
`Beta_Cat(Wz_Fonte_Tipo)` é `CAT_BOTAO`: o `R1` salta para a 102, o `L1` volta para a 100.
É a 1.0.27 que fez isso, e o próprio comentário do `CAT_BOTAO` já dizia que o `Beta_Cat`
*"decide se a tela do BETA existe"*.

**O que me enganou foi o meu instrumento.** O `sim/tela.c` **escolhe** a tela em vez de
navegar até ela — de propósito, e o cabeçalho dele explica por quê: navegação por botão
depende da ordem das telas, que é o que se quer medir. O preço é que ele vê telas que o
aparelho nunca mostra, e nada no relatório avisa a diferença. **Escolher a tela mente sobre
alcançá-la.**

Agora os dois caminhos são medidos, e o portão guarda isso:

```
fonte cat  R1_da_ALFA  L1_da_GAMA        (tela nav, as 23 fontes do campo 0 da ALFA)
    7   3         102         100        <- CROSS
   22   3         102         100        <- a última fonte de botão
```

A verificação `nenhuma fonte de botão alcança a tela do BETA` entrou no `testa_sim.py` das
duas linhas, e **não é verificação que não pode falhar**: anulando a guarda do `R1` da ALFA,
o portão fecha nomeando as catorze fontes que passam a cair na 101. A guarda vive em **dois
lugares** — é exatamente o tipo de coisa que uma edição futura quebra num e não no outro.

#### As duas armadilhas da medição


Ficam registradas no `sim/tela.c` e no `mede_oled.py` porque as duas produziam relatório
plausível e errado:

- **Escolher a tela salta a função `Mnu_*` dela**, e várias calculam a cada volta o estado
  de que o desenho depende. O instrumento roda três voltas de `gpc_main()` antes de desenhar.
- **As telas do wizard herdam estado das anteriores.** A BETA desenha conforme o
  `Wz_Fonte_Tipo`, e quem o carrega é a **pré-carga da tela 100**. Pular direto para a 101
  deixava o campo em zero, a categoria saía `CAT_NENHUMA`, e as quatro categorias davam a
  **mesma** tela — o que parecia dizer que o aparelho ignora a categoria. **Ele não ignora.**
  A cadeia é sempre percorrida inteira, e quem filtra uma tela é o driver, depois.

E uma terceira, no relatório e não na medição: entre o cabeçalho de uma seção e o da
seguinte vêm também as voltas da próxima tela. Cortando no **último** `@CLS`, cada seção
mostrava a tela **seguinte** — um relatório inteiro deslocado em um, e deslocamento assim
não dá sinal, porque toda tela tem título plausível.

---

## 8. A persistência

**Esta é a única seção em que as duas linhas divergem de propósito**, e a divergência é o
assunto. Para repetir a parte medível: na linha antiga,
`cd ferramentas && python3 mede_selo.py`. **A linha RAM não tem esse banco porque não tem o
que medir** — e a medida equivalente dela é uma contagem.

### 8.1 A contagem que separa as duas linhas

| | `get_pvar` + `set_pvar` no script | o que isso quer dizer |
|---|---:|---|
| **D-Sig RAM** | **0** | o aparelho **não guarda nada**. Desligar apaga |
| **D-Sig (antiga)** | **67** | 64 SPVARs de EEPROM: 60 para 20 MODs, 3 para a permutação, 1 para o selo |

Zero não é um detalhe de implementação: **é uma regra do projeto**, e é verificada. Não é
uma escolha de estilo — foi a troca que abriu o teto de 20 para 30 MODs, porque as 60
SPVARs eram o gargalo.

### 8.2 A linha RAM: o app é a única fonte

O `init` inteiro, sem comentários, são quatro chamadas:

```c
init {
    cls_oled(0);
    Config_Inicial();
    Config_Zeta();
    Count_Instances();
    Inicializar_Estado();
}
```

**A configuração do app entra sempre, direto no cache em RAM.** Não há selo a comparar, não
há migração de layout, não há permutação a validar, não há nada agendado para o `main`. No
script avulso as duas primeiras funções são vazias de propósito, e o boot termina sem MOD
nenhum — *é o que um molde deve fazer*.

**O preço, dito sem rodeio: o que você ajustar pelo OLED vive até desligar.** Não existe
`Save_Instance` nem `Load_All` nesta linha — não é que a gravação falhe, é que o caminho
não existe. O menu de configuração do Zen continua inteiro e serve para **experimentar**; o
que você quiser guardar, guarda no app.

**O que se ganhou:** 10 MODs a mais; nenhuma migração de layout para nunca mais; e o fim de
toda uma classe de defeito — o selo disputando espaço com a migração, a permutação
inválida, o ZETA reaplicado por posição fixa sobre uma lista que o aparelho reordenou. Nada
disso pode acontecer onde nada atravessa o boot.

### 8.3 A linha antiga: o selo é o árbitro

O `init` da linha antiga é o lugar onde a EEPROM e o app se encontram, e a regra está em
quatro linhas:

```c
if(Cfg_Selo != 0 && Selo_Cfg_Gravado() != (Cfg_Selo & 0x7FFFFFFF)) {
    Config_Inicial();
    Perm_Identidade();     // o app é autoridade: o histórico do aparelho zera aqui
    Boot_Agendar(Cfg_Selo, TRUE);
}
```

**Medido, com desligamento de verdade** — três processos, a EEPROM atravessando em arquivo,
porque chamar `gpc_init()` duas vezes no mesmo processo deixaria as globais vivas e é
justamente a morte delas que caracteriza o desligamento:

| fase | o que se fez | o histórico do aparelho |
|---|---|---|
| **A** | boot, ajusta o DELAY pelo menu, embaralha a permutação | `perm(1)=2 perm(2)=1` |
| **B** | religa com o **mesmo** selo | **`perm(1)=2 perm(2)=1`** — sobreviveu |
| **C** | religa com um selo **novo** | **`perm(1)=1 perm(2)=2`** — desfeito |

**Então não é o reboot que faz o app ganhar: é a mudança do selo.** E o selo só muda quando
a biblioteca do app muda e um script novo é gerado. Religar o Cronus cem vezes com o mesmo
script não perde um ajuste seu.

*Por que a cena observa a permutação e não o DELAY:* no molde avulso o `Config_Inicial()` é
**vazio**, então o ramo do selo novo não tem valor de app com que sobrescrever o DELAY — uma
cena que olhasse só para ele **não poderia falhar**. O mesmo ramo tem outro efeito, e esse
se vê.

**O selo tem 31 bits e divide a `SPVAR_64` com um bit de migração**, e essa divisão é
cicatriz de um caminho de perda de dados real, documentado no código: os dois disputavam a
mesma palavra, então voltar a um script sem config do app fazia a migração rodar de novo e
zerar justamente os bits de DELAY e AFTER ajustados no OLED. Hoje o bit 0 é a migração e os
bits 1–31 são o selo. **Um não apaga mais o outro.**

**A gravação é uma instância por volta**, pelo `Boot_Persistir`, chamada no começo do
`main`: quanto antes a configuração estiver na EEPROM, menor a janela em que um
desligamento a perde — e perder essa janela não custa nada, porque o boot seguinte refaz o
mesmo trabalho. E o `Grava_Spv` não escreve o que já está lá:

```c
function Grava_Spv(qual, valor) {
    if(get_pvar(qual, -2147483648, 2147483647, 0) == valor) return;
    set_pvar(qual, valor);
}
```

Isso não é economia de gosto: numa EEPROM zerada o laço da migração não altera nada, e
ainda assim **63 gravações de zero sobre zero** eram disparadas a cada boot. Era a maior
parte de uma pane que travava até o script sem MOD nenhum.

### 8.4 `Cfg_Sujo` não é persistência — e o nome engana

Na linha RAM a palavra "sujo" ainda aparece, e **não tem nada a ver com gravar**:
`Cfg_Sujo` é a marca de *"recalcular as máscaras antes do próximo pipeline"*. O
`Recalc_Mascaras` refaz quem tem destino e quem tem gatilho de estado, e isso só é refeito
quando a marca está de pé. Quem a levanta é o menu aberto e o `Switch_Mode`.

Fica registrado aqui porque é o tipo de colisão de nome que só aparece no dia em que alguém
procura "onde isto é gravado" e encontra esta variável.

### 8.5 Onde a biblioteca realmente mora: o app

Com o aparelho não guardando nada (RAM) ou guardando uma cópia subordinada ao selo
(antiga), **a biblioteca é do app**, e ela tem quatro camadas:

| camada | o quê |
|---|---|
| **`localStorage`** | a chave `dsig_ram` (RAM) ou `dsig` (antiga), no navegador |
| **Exportar / importar** | o arquivo JSON — é por aqui que se passa de versão |
| **sincronização** (1.0.19/1.0.41) | um Gist privado, para a biblioteca andar entre o celular e o notebook |
| **o script gerado** | o `.gpc` que você cola no Zen Studio: a biblioteca virada configuração |

**A colisão de domínio, que já aconteceu.** O `localStorage` é por **domínio**, não por
pasta, e os dois apps são servidos de `cdanv.github.io` — `/D-Sig/` e `/D-Sig-RAM/`. Até a
1.0.2 os dois usavam a chave `dsig`: não havia duas bibliotecas, havia **uma**, e o que se
salvasse de um lado ia por cima do outro. Hoje a chave da linha RAM é `dsig_ram`, e a chave
antiga é lida **uma vez e só para copiar** — o `dsig` nunca mais é escrito pelo app novo,
então o D-Sig continua intacto do outro lado.

**Biblioteca que não pode ser lida não é biblioteca vazia.** Até a 1.0.18 o `ler()` devolvia
`null` para qualquer exceção, o app abria com a lista em branco, e **a primeira edição
gravava essa lista em branco por cima do que estava guardado** — a perda vinha do conserto,
não do defeito. Hoje o texto ilegível é copiado para `dsig_ram_ilegivel` **antes** de
qualquer gravação, e a tela diz que isso aconteceu.

**E a normalização conserta no lugar, de propósito.** Ela confere cada campo de cada MOD,
mas **não reescreve o que está válido** — nem reordena as chaves. A razão amarra esta seção
de volta à §8.3: **o selo é o hash do JSON dos MODs.** Reescrever um MOD válido mudaria o
selo de todo jogo e faria o Cronus reaplicar a configuração **por cima do que foi ajustado
no aparelho**.

### 8.6 Em aberto

1. ~~A linha RAM não avisa que o ajuste no OLED é temporário~~ — **feito na 1.0.21.** A
   tela CONFIRMAR passou a dizer, nas duas linhas que cabem nos 128 px:
   `VALE ATE DESLIGAR` / `GUARDE NO APP`. Dezessete caracteres é o teto a `x=5`, e não foi
   estimado: o portão mede 7 px por caractere, e a primeira frase tem exatamente 17.
   **Só na tela CONFIRMAR**, que é o único ato deliberado de "pronto, é isto" — na tela de
   DELETAR a verdade é a mesma, mas as linhas livres colidem com o `DEL_SIM`, que é fonte
   1, e aviso que não cabe inteiro é pior que aviso nenhum. O aviso tem portão próprio no
   `testa_tabelas.py`, porque texto é o que se apaga sem ninguém notar. **A linha antiga
   não recebe isto: lá o aviso seria falso, porque lá confirmar grava.**
2. **O `LAYOUT_VER` continua em 6 na linha antiga** e não existe na RAM. Ele andou separado
   da versão do script de propósito, e o comentário do código avisa: incrementar aqui sem
   incrementar no app **faz os dois divergirem em silêncio**, que é o único jeito deste
   sistema falhar sem dar sinal. Fica anotado; não há pedido.
3. ~~A sincronização não distingue as linhas~~ — **feito na 1.0.27/1.0.48.** Uma chave
   gerada no D-Sig RAM era aceita pelo D-Sig e vice-versa, e as bibliotecas têm formatos
   diferentes a partir da 1.0.2. A guarda age em **dois momentos**: ao colar a chave, que é
   quando o erro acontece, e ao ler o gist, que é o anteparo para as chaves já geradas sem
   marcador — e essa cobre as duas direções de uma vez, porque o `syncAgora` lê antes de
   puxar *e* antes de enviar. A chave levou uma terceira linha (`ram` ou `base`) e o
   envelope do gist um campo `linha`; **nenhum dos dois entra no `D`**, que é o que o portão
   compara contra as tabelas do script. O marcador ausente continua **aceitável**, como foi
   prometido antes de construir: aí o campo `app` serve de pista, mas só quando traz versão
   completa, porque o `versaoDSig()` devolve `D-Sig` pelado quando o template não casa e
   isso faria a RAM recusar o próprio gist. Dez afirmações novas no `testa_sync.js`, quatro
   delas controles do que já existia, e as duas metades da guarda foram sabotadas em
   separado e vistas falhar.
