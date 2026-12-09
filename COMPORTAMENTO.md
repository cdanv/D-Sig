# D-Sig — estudo de comportamento e resposta, e o padrão que sai dele

**Este arquivo é o mesmo nos dois repositórios**, e de propósito: o padrão não é de uma
linha, é do projeto. Onde um número difere entre as duas, está dito qual é qual.

Este arquivo tem três partes:

1. **o estudo** — o que o D-Sig faz, medido em milissegundos, função por função;
2. **o padrão** — as sete regras que esses números sustentam, e que valem para toda
   função nova deste projeto e dos próximos;
3. **o plano** — os quatro consertos que o estudo encontrou, cada um com o custo.

Nada aqui é opinião sobre o motor. Cada número saiu de `ferramentas/medir.py`, que monta a
configuração chamando o `spvars()` do próprio app e lê a saída do script publicado.
Para repetir qualquer linha deste arquivo:

```bash
cd ferramentas && python3 medir.py
```

**O instrumento, e o que ele não pode dizer.** O relógio é o quadro do Cronus,
`get_rtime() = 10 ms`, e é também a resolução: nenhuma medida daqui distingue menos de
10 ms. **"0 ms" quer dizer _no mesmo quadro do gesto_**, não instantâneo. O simulador não
tem orçamento de tempo, então ele **não consegue ver saturação** — se o aparelho real não
der conta de uma volta, o banco não percebe. O que amarra o banco ao hardware é um número
só: o TURBO de 150/50 ms, medido aqui e medido no PLOT do Device Monitor do aparelho, que
deu **149,8 / 50,1 ms**. É um ponto, e é o único que existe.

---

## Parte I — o estudo

### 1. As duas linhas são o mesmo motor

O banco roda nas duas: na **D-Sig RAM 1.0.9** (30 MODs, sem EEPROM) e na **D-Sig 1.0.31**
(20 MODs, com EEPROM). Das 214 linhas de saída, **divergem quatro**, e todas na mesma
tabela: a linha antiga custa **uma chamada de função por quadro a mais** (o acesso à
EEPROM) e para em 20 MODs. Nenhum tempo, nenhuma borda, nenhuma relação difere.

> As duas linhas não são dois comportamentos com um motor parecido. São **um
> comportamento** com duas políticas de memória.

### 2. Os cinco gestos (GAMA)

Cada gatilho se resolve numa **borda nomeada**. Não há gatilho que responda "por quadro".

| gesto | responde | atraso medido | o corpo que ele serve |
|---|---|---|---|
| **TOGGLE** | na borda do aperto | **0 ms** | quem consegue um toque, de qualquer duração |
| **2CLK** | na borda do 2º aperto | **0 ms** | quem consegue dois toques em menos de 300 ms |
| **HOLD "APÓS"** | N ms depois do aperto | **exato, +0 ms** | quem segura, e não quer disparo acidental |
| **HOLD "ATÉ"** | na soltura, se ela vier dentro do prazo | **0 ms da soltura** | quem solta rápido mas não toca rápido |
| **AFTER** | N ms depois da **soltura** | **exato, +0 ms** | quem precisa que o efeito venha depois |

Detalhes medidos, que o app não diz:

- **Um quadro de aperto basta** para o TOGGLE: 10 ms de contato é um aperto completo.
  Segurar 1.000 ms faz exatamente o mesmo.
- O **HOLD "APÓS" é exato na tabela inteira** — 50, 100, 300, 1000, 2600 e 4000 ms, erro
  zero — e **soltar antes não dispara nada**: o gesto incompleto é descartado, não
  aproximado.
- O **HOLD "ATÉ" corta no prazo, inclusive**: pedido de 350 ms, soltar em 350 dispara,
  soltar em 360 não.
- O **AFTER conta da soltura**, e isso é invariante: com 10, 20, 50, 100, 300 ou 1.000 ms
  de aperto, o prazo de 50 ms vence sempre 50 ms depois de soltar. (Medindo do aperto, ele
  parecia ter um erro de +20 ms. Não tem. O erro era a minha régua.)
- A **janela do 2CLK é 300 ms, escritos à mão** no `BTN_FN_Duplo_v3` (`Work_D = 300`), e
  medidos do **primeiro aperto ao segundo**, não entre eles: dois cliques de 160 ms cada
  não cabem na janela, mesmo sem pausa nenhuma. **É o único tempo do D-Sig que a pessoa
  não pode mudar.**
- O **BLOK**, o sexto campo do GAMA e o que não é gesto de estado, ganhou um segundo modo
  na 1.0.23/1.0.44 (pedido do Daniel, 08/12/2026) e passou a ter duas bordas, medidas lado
  a lado no mesmo quadro de seis MODs:

  | modo do BLOK | responde | atraso medido |
  |---|---|---|
  | **BLOQUEIO** (o padrão) | **entrada**: enquanto apertado, e devolve ao soltar | **0 ms** nos dois sentidos |
  | **FINALIZA** | **borda do aperto**, uma vez por aperto, e soltar não devolve | **0 ms** |
  | qualquer um, com **FISC+DLT** | o mesmo, lendo o que outro MOD escreveu no botão | **+10 ms** — uma volta |

  Os **+10 ms** do `FISC+DLT` não são do BLOK: são de todo gatilho que enxerga o DELTA, e
  já estavam medidos na 1.0.23. O gatilho lê o que o DELTA escreveu no quadro **anterior**,
  porque o acumulador só fecha no fim da volta. É o mesmo número e a mesma razão.

### 3. As três saídas (DELTA)

| saída | o que faz | medido |
|---|---|---|
| **DIRECT** | o destino segue a fonte enquanto o MOD está ligado | 0 ms na subida e na descida |
| **STATIC** | trava o destino; o AUTO-FIM solta | tabela inteira exata, **+0 ms** nos 11 valores |
| **TURBO** | pulsa: PASSO é a largura do pulso, LAT é o silêncio | as duas tabelas exatas, 30 a 1000 ms e 10 a 750 ms |

O TURBO de quatro passos entrega cada passo no seu tempo e no seu destino, com o LAT entre
eles — `[30, 100, 250, 1000]` com LAT 50 sai como 30/50/100/50/250/50/1000 e recomeça:

```
    0 ms  SQUARE sobe       230 ms  CROSS sobe
   30 ms  SQUARE cai        480 ms  CROSS cai
   80 ms  L1 sobe           530 ms  TRIANGLE sobe
  180 ms  L1 cai           1530 ms  TRIANGLE cai
```

**As auto-finalizações, e a chave que elas devolvem** (08/12/2026, cenas `D1`-`D10` do
`mede_zeta.py`). Três saídas encerram o MOD sozinhas, e todas as três executam a mesma
linha — `Inst_Ativa &= ~bit`, que *é* a posição da chave do GAMA:

| encerra sozinho | configurável? | com o GAMA em ALTERNA |
|---|---|---|
| DIRECT sem ALFA | não, é derivado (`v3zp`) | quatro toques iguais, quatro pulsos |
| STATIC com AUTO-FIM, sem ALFA | sim, 12 valores | cai sozinho, e **um** toque religa |
| TURBO com CICLOS | sim, 1 a 7 | cai sozinho, e **um** toque religa |

**O GAMA nunca fica preso em DESLIGA.** Não é regra escrita em três lugares: é a mesma
linha nos três, e por isso não pode divergir entre as saídas.

Duas coisas que parecem exceção e não são, ambas medidas com controle ao lado:

- **STATIC com ALFA.** O AUTO-FIM dele roda no modo 0 do `Estatc_Autofim`: solta a trava,
  marca o teto, **não toca no `Inst_Ativa`**. Encerra a trava, não o MOD — o MOD segue
  respondendo depois da janela (`200:100 900:0 1100:100 1400:0`), e o controle com o MOD de
  fato desligado não responde nada. É o mesmo campo da tela servindo a duas funções.
- **TURBO com CICLOS *com* ALFA.** Esse apaga o estado igual, com ALFA ou sem: o ramo da
  rajada esgotada não tem trava de `FONTE_NENHUMA`. Sem GAMA, o ALFA chama a sequência de
  novo a cada **subida** — segurar 1400 ms dá uma sequência só. Com GAMA de estado, a chave
  passa a ser dele e o ALFA não religa (regra da 1.0.13).

**E dois gestos do DIRECT sem ALFA não entregam nada, nunca:** o HOLD ATÉ e o AFTER
disparam na soltura ou depois, e o DIRECT sem ALFA espelha justamente o botão que já voltou
a zero. O MOD liga e se encerra no mesmo quadro. Os outros três — TOGGLE, HOLD APÓS, 2CLK —
entregam, porque disparam com o botão ainda apertado. É o custo de o DIRECT pedir **presença**
onde o STATIC e o TURBO pedem só o **instante**. Desde a 1.0.47 a auditoria **e** a tela
dizem isso, pela mesma função, no momento da escolha.

### 4. As condições da fonte (BETA)

O **MULT** é ganho inteiro e satura no limite do eixo: `x1.5` sobre 50 dá 75, sobre 75 dá
100 e para ali. O **THR_IN/THR_OUT** é uma janela no valor absoluto. O **DIR** filtra o
sentido: NEG passa só negativo, POS só positivo, ABS os dois.

```
   entrada          0     10     25     50     75    100    -50   -100
   x1.0             0     10     25     50     75    100    -50   -100
   x1.5             0     15     37     75    100    100    -75   -100
   >= 20            0      0     25     50     75    100    -50   -100
   20 a 60          0      0     25     50      0      0    -50      0
   DIR POS          0     10     25     50     75    100      0      0
```

**E uma coisa que o app promete e o aparelho não cumpre: `THR_IN = 0` cala o MOD.**

Com limiar zero, a zona da fonte está ativa desde o boot. O `Religa_Fonte` só religa as
respostas na **borda de entrada** na zona — e, sem limiar, não existe saída da zona, logo
não existe reentrada, logo as respostas nunca voltam. Medido:

```
     THR_IN 0   eixo LY      -> RY NUNCA sai de 0
     THR_IN 0   gatilho L2   -> RY NUNCA sai de 0
     THR_IN 0   botao CROSS  -> RY chega a 80      (a zona do botao e "apertado": tem borda)
     THR_IN 5   eixo LY      -> RY chega a 80
```

O app oferece o `0` na lista do THR_IN e **escreve na tela que não há condição**
(`if(m.tin>0)`). O aparelho entende "nunca responde". Nenhum MOD da biblioteca real usa o
valor, então isto nunca mordeu — é armadilha, não defeito ativo.

### 5. O atraso (DELAY) e o único erro de tempo do projeto

| tabela | medido | erro |
|---:|---:|---:|
| 300 ms | 290 ms | **−10 ms** |
| 700 ms | 690 ms | **−10 ms** |
| 1200 ms | 1190 ms | **−10 ms** |

O `Delay_Passou` **conta o próprio quadro em que arma**: grava 700, subtrai 10 na mesma
volta e só então compara. Os outros prazos do projeto não contam o quadro de armar, e é por
isso que todos eles medem +0 e este mede −10.

### 6. As relações (ZETA)

A máscara de um MOD lista os **alvos**, e o efeito cai **no próprio MOD**.

| relação | efeito | latência medida |
|---|---|---|
| **EXCL** | é encerrado quando o alvo **sobe** (só na borda) | 10 ms |
| **BLOQ** | fica **suspenso** enquanto o alvo responder, e volta sozinho | 20 ms para sair, 10 ms para voltar |
| **ASSOC** | só **responde** enquanto o alvo responder | 10 ms |

Dois comportamentos que valem registro:

- **Entrada não se perde.** No ASSOC, o gatilho apertado com a porta fechada **vale quando
  ela abre**: o toque não é descartado, é adiado.
- **Com o alvo já de pé, o EXCL não faz nada** — ele vive da borda. Quem sobe depois sobe
  normalmente.
- **Órfão adotado**: um MOD sem gatilho nenhum, ligado por ASSOC, acompanha o alvo. Numa
  cadeia de quatro, a subida anda **um elo por quadro** (0/10/20/30 ms) e a **queda é
  simultânea** — todos no mesmo quadro.
- **O BLOQ fabrica uma borda de soltura no destino de quem ele suspende**, e quem lê aquele
  botão com **FISC+DLT** a lê como soltura genuína. Medido em 08/12/2026, depois de uma
  investigação em jogo: um STATIC que trava o `R1`, suspenso por BLOQ, derruba o `R1` aos
  **310 ms**; um terceiro MOD com AFTER no `R1` em FINALIZA e FISC+DLT está desligado aos
  **370** — os 50 ms do AFTER mais a volta do VE. Sem o BLOQ nada cai; sem o FISC+DLT o
  `R1` cai igual e ninguém morre. Não é defeito de nenhuma das três peças; é a soma, e
  estava sem registro. Cenas C1 a C3 do `mede_zeta.py`, e o raciocínio no
  [`MANUAL.md`](MANUAL.md) §6.6.
- **E a volta é uma borda de aperto.** Medir só a queda contava metade. Quando a suspensão
  acaba o destino sobe de novo, e um gatilho que lê o **aperto** reage: um TOGGLE com
  FISC+DLT ligou aos **110 ms** na subida do botão e **desligou aos 460** na volta dele,
  sem ninguém tocar em nada (cena C5). A suspensão não fabrica uma borda — fabrica o
  **gesto inteiro**, e isso alcança os cinco gatilhos, não só o AFTER. O **GAMA BLOK** em
  BLOQUEIO faz o mesmo que o ZETA BLOQ, dez milissegundos antes (cena C4): o BLOQ consulta
  a *resposta* de um terceiro, que só fica pronta no fim da volta; o BLOK lê o *botão*, que
  já está lá. **Desde a 1.0.23/1.0.44 o app avisa** — "Gesto fantasma" na auditoria do MOD,
  e só para quem pode ser **suspenso**: desligar não devolve, e não produz o par.
- **E não precisa de suspensão nenhuma.** As cenas C mediram a borda que a *suspensão*
  fabrica; falta a forma simples, e ela é a mais comum: o emissor apenas **responde**, o
  botão **sobe**, e um gatilho de terceiro com **FISC+DLT** conta aquela subida. Se esse
  gatilho está em **`MODO:FINALIZA`**, a saída de um MOD **encerra o outro** — e isso não é
  relação de ZETA: não aparece na tela do ZETA, porque mora entre o **DELTA de um** e o
  **GAMA do outro**. Medido em 09/12/2026 (cenas E1 a E5 do `mede_zeta.py`): um STATIC que
  trava o `R1` mata, aos **310 ms**, um MOD cujo HOLD `APÓS` de 50 ms lê o `R1` em FINALIZA
  com FISC+DLT — e **os dois em `FISC` deixam todo mundo de pé**.
- **E o que separa o FINALIZA do ALTERNA é o *segundo* acionamento, não o primeiro.** Na
  primeira vez os dois são indistinguíveis, porque a vítima estava ligada e qualquer um dos
  dois a desliga — aos mesmos 310 ms (cena E3). Com o `R1` subindo **duas** vezes a
  diferença aparece inteira:

  | o gatilho da vítima | primeira subida (250) | segunda subida (750) |
  |---|---|---|
  | **FINALIZA** | cai aos **310** | **não volta** (cena E4) |
  | **ALTERNA** | cai aos **310** | **volta aos 810** (cena E5) |

  É por isso que **o app avisa só no FINALIZA**: o ALTERNA é o encadeamento que o FISC+DLT
  existe para fazer, e ele se desfaz sozinho no acionamento seguinte. O FINALIZA é de mão
  única. **Desde a 1.0.28/1.0.50** a auditoria mostra a relação **pelos dois lados** —
  *"encerrado por outro MOD"* na vítima e *"este MOD encerra outro"* no emissor —, porque
  quem edita um dos dois não tem como ler isso na tela do outro.

### 7. O domínio e o menu

- Um MOD **sem domínio nenhum nunca roda**. Num domínio que não é o ativo, ele fica
  **calado** — não lento, calado.
- **O aparelho liga sem domínio nenhum** (`CurrentMode = 0`), e nesse estado o controle é
  nativo: o destino de um MOD não é escrito e os botões físicos passam inteiros. O estado
  padrão é o controle sem script, não o D1. (Este arquivo dizia "o aparelho nasce no D1".
  Dizia errado: era o `BOOT` do banco que ligava o D1, herdado do harness do portão.)
- O comando de domínio é **alternador**: acionar o domínio que já está ligado **desliga
  tudo**. (Esta frase custou a primeira medição errada deste banco.)
- **Trocar ou desligar o domínio solta os destinos travados**, em 10 ms.
- **Com qualquer dos dois menus aberto o motor para** e a saída cai, porque nada é escrito
  enquanto o `Run_Pipeline` não roda (o `Rodar_Mods` exige `MenuLevel == 0` **e**
  `MenuDin == 0`). Nada fica preso — a saída cai no mesmo quadro em que o menu abre.
- **Mas os dois menus fazem o oposto um do outro com o ESTADO**, e os gestos são
  diferentes: `OPTIONS` sozinho abre o **menu de status**; `R1 + OPTIONS` abre o **menu de
  configuração**.

| | enquanto aberto | ao fechar |
|---|---|---|
| **status** (`OPTIONS`) | o motor para, a saída cai, **o estado fica de pé** | a resposta **volta sozinha**, de onde parou |
| **configuração** (`R1+OPTIONS`) | o motor para, a saída cai, o estado fica de pé | o `Reset_Perfil` **zera o estado**: nada volta sem um gesto novo |

  O de configuração zera porque o que estava rodando pode não existir mais depois da
  edição. O primeiro gesto depois de fechar qualquer um dos dois custa **um quadro a mais**
  que o normal: as máscaras estáticas são refeitas na saída.

  (A primeira versão desta seção dizia só "abrir o menu solta o que estava travado". Era
  verdade de um e falsa do outro: a bateria usava `R1+OPTIONS` chamando aquilo de "o menu",
  e mediu o de configuração acreditando medir o de status.)

### 8. A carga: a resposta não depende de quantos MODs existem

| MODs | sobe | AUTO-FIM de 250 ms | chamadas de função por quadro |
|---:|---:|---:|---:|
| 1 | 0 ms | 250 ms | 83,9 |
| 5 | 0 ms | 250 ms | 371,9 |
| 10 | 0 ms | 250 ms | 731,9 |
| 20 | 0 ms | 250 ms | 1.451,9 |
| 30 | 0 ms | 250 ms | 2.171,9 |

(Na linha antiga, a mesma tabela com **uma chamada a mais** em cada linha — 84,9 no MOD
único — e parando em 20. O resto, idêntico.)

**A resposta é idêntica de 1 a 30 MODs**: todos são avaliados dentro do mesmo quadro. O
custo cresce em **linha reta, 72,0 chamadas por MOD por quadro** — exatamente 72,0 nos dois
scripts e em todos os pontos, o que significa que nenhum MOD olha os outros: as relações
são máscaras de bits, não varreduras.

O que esta tabela **não** dizia: se o aparelho dá conta de 2.172 chamadas por quadro. O
simulador não tem orçamento de tempo. **Isso agora foi medido no compilador de verdade.**

#### Os cinco Builds do Zen Studio — 08/12/2026, FW 2.4.2

Nenhum destes números saiu do simulador: são do `gpc-compiler` do Zen Studio, nos quatro
scripts gerados pelo próprio app (`sim_gera.js`), mais uma sonda. Os dois **PIOR CASO** não
são a biblioteca do Daniel: são MODs de carga com *tudo* ligado ao mesmo tempo — os quatro
domínios, os cinco gatilhos do GAMA, FINALIZA e FISC+DLT em todos, DELTA TURBO de quatro
saídas, e as três relações ZETA apontando para **todos os outros**.

| | byte size | variable slots | peak stack | erros | avisos |
|---|---:|---:|---:|---:|---:|
| antiga, 0 MOD | 55.104 — 84,10% | 522 — 51,18% | 553 — 54,00% | 0 | 0 |
| antiga, **20 MODs** | 56.320 — 85,96% | **522** | **553** | 0 | 0 |
| RAM, 0 MOD | 58.544 — 89,35% | 637 — 62,45% | 668 — 65,23% | 0 | 0 |
| RAM, **30 MODs** | **60.352 — 92,11%** | **637** | **668** | 0 | 0 |

**Três coisas, e a do meio é a que responde a pergunta aberta.**

1. **O pior caso de 30 MODs compila limpo.** Era a premissa de toda a linha RAM e nunca
   tinha passado pelo compilador. Sobravam ali **5.168 bytes (7,89%)** — são **4.768
   (7,28%)** depois do BLOK bimodal da tarde, logo abaixo —, e com a biblioteca real, cujo
   jogo mais cheio tem 17 MODs, sobra bem mais.
2. **Um MOD não consome variável nem pilha.** Nas duas linhas, o script cheio deu
   **exatamente** o mesmo número do vazio. Não é arredondamento: 522 e 522, 637 e 637, 553
   e 553, 668 e 668. É a confirmação, pelo compilador, do que a tabela acima mediu de outro
   jeito — **nenhum MOD olha os outros**, as relações são máscaras de bits. E é a resposta
   estrutural à saturação: a pilha **não cresce** com a carga.
3. **O único recurso que um MOD gasta é tamanho de código: 60,3 bytes** na linha RAM e 60,8
   na antiga, com tudo ligado. O teto é **65.520 bytes**, e os quatro Builds concordam nele
   em quatro contas independentes.

E uma correção: antes destes números eu esperava `~225/1024` de variable slots. **São 522 e
637.** Eu contava variáveis declaradas no fonte, e o compilador conta outra coisa. O erro
foi de mais do dobro, e é a razão de a sonda abaixo existir em vez de uma estimativa.

#### O preço do BLOK bimodal — os quatro Builds de 08/12/2026, à tarde

A 1.0.23/1.0.44 deu ao GAMA BLOK um MODO e um VE (§4.8 do `MANUAL.md`). São dois `const
string`, um global, duas funções novas e um ramo a mais no menu. Medido nos mesmos quatro
scripts, pelo mesmo compilador:

| | byte size | Δ | variable slots | peak stack |
|---|---:|---:|---:|---:|
| antiga, 0 MOD | 55.488 — 84,69% | **+384** | 523 — 51,27% | 555 — 54,20% |
| antiga, **20 MODs** | 56.704 — 86,55% | **+384** | **523** | **555** |
| RAM, 0 MOD | 58.928 — 89,94% | **+384** | 638 — 62,55% | 670 — 65,43% |
| RAM, **30 MODs** | 60.752 — 92,72% | **+400** | **638** | **670** |

Zero erros e zero avisos nos quatro, de novo.

**O motor custou 384 bytes, o mesmo número nas duas linhas** — e tinha de ser: o diff é
idêntico, linha por linha. Os **+400** da linha de baixo não são 16 bytes de motor: o
`PIOR_CASO` desta vez traz `finBlok` e `veBlok` em **todos** os MODs, então os literais do
`Zeta_Fin` que o app emite ficaram maiores (de `255` para `1023`), e 30 MODs disso
atravessaram uma fronteira de alinhamento de 16. Os dois `PIOR_CASO` não são, portanto,
comparação perfeita com os de manhã: a configuração mudou junto com o script.

**O que não mudou é o que importa:** o script cheio continua dando **exatamente** o mesmo
número do vazio em slots e pilha — 523 e 523, 638 e 638 —, então o recurso novo também não
consome variável nem pilha **por MOD**. E sobram **4.768 bytes (7,28%)** no pior caso de 30
MODs.

**E uma afirmação minha caiu.** O bloco da sonda, abaixo, conclui que *"slots e pilha andam
sempre juntos"*. **Não andam.** Aqui os slots subiram **1** (é o `Blk_Travado`) e a pilha
subiu **2**. O que a sonda realmente mostrou é mais estreito: *acrescentar variáveis
globais* move os dois na mesma medida — foram +30 e +30 para 30 `Sup_nn`. Esta versão
acrescentou um global **e** uma função com parâmetros (`Blok_Ler(num, b)`), e a pilha se
mexeu sozinha. **A contabilidade exata do +2 não está medida**, e não vou inventá-la: o que
está medido é que a regra geral era larga demais.

#### O preço do MODO por entrada — os quatro Builds de 09/12/2026

A 1.0.31/1.0.52 deu a cada entrada do GAMA a sua própria exceção ao PASSIVO (item 6). No
fonte são **16 linhas**: um `define`, a função `Sup_Passa` de uma linha, e as cinco linhas
do `Suprime_Gatilhos` ganhando uma guarda cada. Medido nos mesmos quatro scripts, pelo
mesmo compilador, com o `PIOR_CASO` agora trazendo também as cinco exceções marcadas em
**todos** os MODs:

| | byte size | Δ | variable slots | peak stack |
|---|---:|---:|---:|---:|
| antiga, 0 MOD | 55.568 — 84,81% | **+80** | 523 — 51,27% | 555 — 54,20% |
| antiga, **20 MODs** | 56.784 — 86,67% | **+80** | **523** | **555** |
| RAM, 0 MOD | 59.008 — 90,06% | **+80** | 638 — 62,55% | 670 — 65,43% |
| RAM, **30 MODs** | **60.832 — 92,85%** | **+80** | **638** | **670** |

Zero erros e zero avisos nos quatro. Zen Studio v1.0.13, FW 2.4.2.

**+80 bytes, o mesmo número nos quatro** — como os +384 do BLOK, e pela mesma razão: o diff
é idêntico nas duas linhas e não depende de quantos MODs existem. E desta vez nem os
`PIOR_CASO` se afastaram: as cinco exceções entraram nos literais do `Zeta_Fin` sem
atravessar fronteira de alinhamento nenhuma, ao contrário do que aconteceu com o BLOK.

**Os slots e a pilha não se mexeram: 523 e 523, 638 e 638, 555 e 555, 670 e 670.** É a
confirmação, no compilador, do que o item 6 afirmava pelo desenho — o recurso mora em bits
de uma palavra que já existia, não em variável nova. A alternativa que foi descartada, a
máscara `Sup_nn`, tinha sido medida pela sonda em **+1.088 bytes, +30 slots e +30 de
pilha**: o desenho que entrou custou **1/13 dos bytes e nada do resto**.

**E uma estimativa minha errou, para mais.** Pela regra dos ~15 bytes compilados por linha
de fonte, que este arquivo usa para orçar, 16 linhas dariam ~240 bytes. **Deram 80.** A
regra foi tirada de versões que acrescentavam funções inteiras; guarda curta dentro de
linha existente custa bem menos. Quem for orçar pela regra, orce sabendo que ela é teto,
não previsão.

**Sobram 4.688 bytes (7,15%)** no pior caso de 30 MODs — eram 4.768. Na linha antiga, onde
o teto é 20, sobram **8.736 (13,33%)**. E o custo por MOD de carga continua em **60,8
bytes** nas duas linhas, o mesmo número dos Builds de 08/12.

### 9. O contato involuntário — a medição que o propósito do projeto pede

**Não existe tempo mínimo de contato no D-Sig.** Um quadro — 10 ms — é um aperto completo.
Isso é ótimo para quem tem pouca força e é um risco para quem tem tremor, e **as duas
coisas são o mesmo número**.

TOGGLE sob contato repetido, 600 ms de tremor:

| ciclo | contatos | trocas de estado | termina |
|---:|---:|---:|---|
| 20 ms | 30 | **30** | desligado |
| 40 ms | 15 | **15** | **LIGADO** |
| 60 ms | 10 | **10** | desligado |
| 200 ms | 3 | **3** | **LIGADO** |

Cada contato vira uma troca, e **onde o estado para é sorte**. O mesmo tremor num HOLD
"APÓS" de 350 ms não produz **nada**: o gesto nunca se completa.

> O HOLD é imune ao tremor **por construção**, e o TOGGLE é vulnerável **por construção**.
> Não é defeito de nenhum dos dois — é a escolha que hoje está escondida dentro da escolha
> do gatilho. O `BLOK` não cobre isso: ele bloqueia por **outro botão**, não por tempo.

---

## Parte II — o padrão

Sete regras. Cada uma é a generalização de um número da Parte I, e cada uma é verificável.

### 1. Todo tempo configurável mede +0 ms

Onze valores de AUTO-FIM, oito de AFTER, seis pontos da tabela de HOLD, oito de PASSO e
cinco de LAT: todos exatos. **Função nova de tempo só entra se medir +0 no banco.** Uma
exceção existe hoje e está no plano (o DELAY).

**Corolário:** um prazo **não conta o quadro em que arma**. Foi essa a diferença entre
+0 e −10.

### 2. Todo gesto se resolve numa borda nomeada

Aperto, segundo aperto, N depois do aperto, soltura dentro do prazo, N depois da soltura.
**Função nova declara em qual borda responde**, e nenhuma responde por quadro. Gatilho que
responde por quadro é gatilho que repete sem pedir.

### 3. Nenhum tempo que a pessoa sente é escrito à mão

Todo tempo vem de uma tabela `*_Ms` no script, da tabela gêmea no app — conferida pelo
portão — e aparece na tela do aparelho em milissegundos. Uma exceção existe hoje: os
300 ms do 2CLK. Está no plano.

### 4. Tempo que descreve o CORPO é global; tempo que descreve a FUNÇÃO é por MOD

Esta é a regra nova, e ela vem de olhar a lista inteira de uma vez.

- O AUTO-FIM de um STATIC, o PASSO de um TURBO, o prazo de um HOLD: **são da função**.
  Cada MOD tem o seu, e é certo que tenha.
- A janela do duplo clique e um tempo mínimo de contato: **são da pessoa**. Não há razão
  para o duplo clique do MOD_03 ter uma janela diferente do MOD_07 — a mão é a mesma.

**Consequência prática e barata:** um tempo global custa **1 variável das 1.024** e uma
linha de menu. Não custa bit nenhum do registro de 96 bits, que é o recurso de verdade
escasso deste projeto (não há bit livre).

### 5. Entrada não se perde em silêncio

Medido no ASSOC: o gatilho apertado com a porta fechada vale quando ela abre. **Um gesto
completo nunca é descartado sem que a pessoa saiba.** Gesto *incompleto* — HOLD solto
antes do prazo — é descartado, e isso é o contrário da mesma regra: o que não se completou
não aconteceu.

### 6. Nada fica preso

Menu abre: solta. Domínio troca: solta. Domínio desliga: solta. **Todo caminho que suspende
o motor libera os destinos**, e todo recurso novo que trave um destino tem de dizer quem o
solta — foi essa pergunta que produziu o AUTO-FIM do STATIC.

E a outra metade da mesma regra: **quem suspende tem de dizer se volta**. O menu de status
volta de onde parou; o de configuração recomeça do zero. As duas respostas são defensáveis,
e o que não é defensável é a pessoa não saber qual das duas vai acontecer.

E a terceira: **quem se encerra sozinho devolve a chave.** As três auto-finalizações do
DELTA apagam o estado da instância, e esse estado é a posição do GAMA — então o gesto
seguinte é sempre um LIGA, nunca um DESLIGA que a pessoa não pediu (Parte I, §3). Isso não
foi projetado três vezes: é uma linha só, usada nos três lugares. Quando um recurso novo
encerrar um MOD, essa é a linha que ele tem de executar, e a pergunta de revisão é **"o
próximo acionamento liga?"** — não "o MOD caiu?".

E o contrário também é padrão: **suspender congela todo prazo em curso.** O relógio do
AUTO-FIM pausa e retoma enquanto o MOD está suspenso, nos dois caminhos que suspendem — o
BLOQ do ZETA (600 → 740 com 140 ms de suspensão) e o BLOK em `BLOQUEIO` (1000 → 1020 com
20 ms). Nenhum dos dois foi projetado assim; os dois caem da decisão da `v3zm` de suspender
em vez de desmontar. Um prazo que corresse durante a suspensão venceria sem a pessoa ter
tido o tempo que o prazo promete.

### 7. O custo pode crescer; a resposta não

72 chamadas por MOD por quadro, e 0 ms de 1 a 30 MODs. **Nenhuma função nova pode fazer um
MOD olhar os outros por quadro.** Relação é máscara de bits. No dia em que uma função
precisar varrer a lista, o custo deixa de ser reta e a resposta deixa de ser constante — e
aí o teto de MODs volta a ser uma pergunta aberta.

---

## Parte III — o plano

Seis itens, em ordem de valor. **Os três primeiros estão entregues** (1.0.15/16/17 e
1.0.37/38/39); **o quarto está fechado sem objeto** — "não há tremor"; **o quinto foi
decidido** pelo Daniel em 05/12/2026 e entregue na 1.0.18/1.0.40, ao contrário do que a
proposta dizia. O **sexto** é novo, levantado por ele em 06/12/2026, e é o único ainda em
aberto: a **supressão**, que hoje não existe como conceito.

### 1. `THR_IN = 0` — tirar a armadilha (regra 7 da lista de promessas: o app não pode prometer o que o aparelho não faz)

O app oferece o valor e escreve "sem condição"; o aparelho entende "nunca responde".

**Conserto:** o `0` sai da lista do THR_IN **no app**, e o menu do aparelho passa a travar
em 1 em vez de 0 (`if(Wz_Cond_ThrIn < 1) Wz_Cond_ThrIn = 1`). O THR_OUT continua aceitando
0, que ali significa "sem teto" e funciona.

**Custo:** uma linha no app, uma no script. Nenhum bit, nenhuma variável, nenhuma mudança
de formato — o campo continua de 0 a 20 no registro, só não é mais oferecido em 0.
**Compatibilidade:** nenhum dos 140 MODs da biblioteca real usa o valor.

**Alternativa considerada e descartada:** fazer o `Religa_Fonte` tratar limiar zero como
"já na zona, religa agora". Resolve, mas mexe no caminho que **todo** MOD com ALFA
atravessa, para salvar um valor que ninguém usa. O conserto no app custa menos e não
arrisca nada.

### 2. O DELAY, −10 ms — um prazo não conta o quadro em que arma

**Conserto:** no `Delay_Passou`, armar e **não** subtrair na mesma volta. Uma linha.

**Custo:** nenhum bit, nenhuma variável. O comportamento muda em 10 ms — abaixo da
percepção — e passa a bater com a tabela, que é o ponto.

### 3. A janela do 2CLK — 300 ms é um número sobre a mão do Daniel, não sobre o MOD

Hoje é literal no script e não aparece em lugar nenhum. Pela regra 4, é um tempo **da
pessoa**: deve ser global e configurável.

**Proposta:** uma variável global, uma tabela (`Dclk_Ms`, algo como 200/300/400/500/700/
1000 ms), uma linha no menu de status do aparelho e um campo no app.

**Custo:** 1 variável das 1.024 (hoje 628 na linha RAM, 513 na antiga), 1 função de
tabela, ~1 KB de
fonte. **Nenhum bit do registro**, porque não é por MOD. Vale dizer o que isso compra:
com 300 ms fixos, quem não consegue dois toques em 300 ms **não tem acesso ao 2CLK**, e
não há nada no app que explique por quê.

### 4. Tempo mínimo de contato — o recurso que o estudo descobriu que falta

A medição do tremor é o resultado mais forte deste estudo: **cada contato involuntário é
uma troca de estado**, e hoje a única defesa é escolher HOLD em vez de TOGGLE — ou seja,
trocar de gesto para se defender do próprio corpo. Isso é escolher a função pela
limitação, que é o oposto do que o D-Sig existe para fazer.

**Proposta:** um tempo mínimo de contato **global**, em quadros, aplicado na leitura do
botão físico: contato que não durar o mínimo não vira aperto. Tabela curta — OFF, 20, 30,
50, 80, 120 ms — com OFF de padrão, para que nada mude sem ser pedido.

**Custo:** 1 variável, 1 tabela, 1 linha de menu, e um ponto no caminho da leitura do
botão. **Nenhum bit do registro.**

**O que ele custa em resposta, e isso é o ponto honesto:** o atraso do TOGGLE deixa de ser
0 ms e passa a ser o mínimo configurado. Com 50 ms, um toque responde em 50 ms em vez de 0.
**É uma troca, não uma melhoria** — e é por isso que o padrão é OFF e a tabela aparece na
tela: quem tem tremor paga 50 ms de bom grado, e quem não tem não paga nada.

**Antes de implementar, uma medição que falta:** o tremor real do Daniel. O banco mede
ciclos sintéticos de 20 a 200 ms. A tabela certa sai de ver, no Device Monitor do aparelho,
quanto dura o contato involuntário dele — e isso é medição de hardware, não de simulador.

### 5. O MULT do STATIC com fonte de botão — a divergência que a seção 5 encontrou

Saiu de medir o modelo do DELTA. O Daniel enunciou: *"o multiplicador é o marcador de valor
em que o STATIC trava"*, e *"trabalha muito fiel ao BETA em qualquer condição de fonte ou
ausência de fonte"*. Medido nos quatro caminhos que existem, o valor em que o STATIC trava:

| FONTE | x0.1 | x0.5 | x1.0 | x1.5 | x1.9 |
|---|---|---|---|---|---|
| nenhuma (o GAMA é a fonte) | 10 | 50 | 100 | 100 | 100 |
| **botão** | **100** | **100** | **100** | **100** | **100** |
| gatilho (L2/R2) | 10 | 50 | 100 | 100 | 100 |
| eixo | 10 | 50 | 100 | 100 | 100 |

**Com fonte de botão o MULT não vale, e a tela concorda:** com `cat==='botao'` a seção BETA
inteira não é exibida, então o campo não existe para ser configurado. Código e tela
coerentes; a divergência é com o modelo.

**O raciocínio que levou a isso é bom, e é por isso que não é um commit:** *"fonte de botão
é remap puro, sem MULT/INV"* — um botão não traz intensidade para multiplicar. **Mas no
STATIC o MULT não é um ganho: é um valor que o MOD inventa.** Não há o que multiplicar nem
com fonte de botão nem sem fonte nenhuma — e no segundo caso o projeto decidiu, em 1.0.27,
que o MULT vale. Uma fonte de botão informa *mais* que fonte nenhuma e tem *menos* controle.

Junto com isso vem o **sinal**. Travar o `RY` para trás:

| caminho | valor travado |
|---|---|
| sem fonte + SINAL NEG | **−100** |
| fonte de botão + DIR NEG | **+100** |
| fonte de eixo empurrada para −100 | **−100** |

Com fonte de botão o STATIC **só trava para um lado** — um `LY` travado para a frente é
impossível, e nada na tela diz isso.

**Proposta:** exibir o BETA com **apenas o MULT e o SINAL** quando a fonte é botão e o DELTA
é STATIC, e no motor tirar o retorno fixo do `Estatc_Val` para o `CAT_BOTAO`, deixando-o
cair na mesma conta dos outros caminhos, com o `Estatc_Neg` semeado pelo DIR na borda do
travamento.

**Custo:** no motor, uma linha a menos e uma a mais; **zero variável** e **zero bit**, porque
o MULT e o DIR já estão no `SPVAR_B` de todo MOD e só não eram lidos neste caminho. No app,
uma condição na montagem da tela do BETA.

**Impacto na biblioteca: 0 MOD em 140.** Os 11 MODs STATIC do Daniel usam todos
`fonte=nenhuma`, `MULT x1.0` e `DIR ABS`. E com x1.0 a conta dá 100 — **o mesmo valor de
hoje** —, então nenhuma configuração existente muda de comportamento, em lugar nenhum.

**O que falta decidir, e é decisão de tela:** se vale um campo novo numa tela para um caso
que nenhum MOD usa hoje. O argumento a favor é a coerência do modelo — o Daniel pensa o
MULT como "o valor em que trava", e em três dos quatro caminhos é isso que ele é. O
argumento contra é que a tela do BETA com fonte de botão hoje não existe, e criá-la pela
metade (dois campos de quatro) é uma assimetria nova para resolver uma antiga.

**De carona, sem custo:** acima de x1.0 satura em 100 no STATIC **e** no TURBO, nos quatro
caminhos, e a tela oferece x1.1 a x1.9 nos dois. O próprio código já diz isso (*"No STATIC e
no TURBO a base é 100, então acima de x1.0 não muda nada"*); só a tela não diz.

Isso **não** vale para o DIRECT, e a diferença é do Daniel: com fonte analógica a saturação
antecipada é técnica. Dirigindo com o analógico esquerdo — `LX` vira, `LY` para cima aciona
o `R2` — o `LY` desce por geometria do polegar quando o `LX` vai aos extremos; com x1.9 o
`LY` em **53** já entrega `R2 = 100`, e virar deixa de desacelerar. A lista sobe até x1.9
por causa desse caso. Então o que se pede à tela aqui é informação (onde a saturação
começa), não a remoção das posições — e nos dois DELTAs em que elas são inertes, aviso.

---

---

## Item 6 — a SUPRESSÃO, que hoje não é um conceito

*Levantado pelo Daniel em 06/12/2026:* **"preciso que você me ajude a elaborar melhor,
na verdade um conceito, é o de suprimir botões, eixos ou gatilhos. Às vezes percebo que
tem um botão, eixo ou gatilho que deveria estar subindo e não sobe."**

### Os cinco estágios, com a correção do Daniel

| | o que é |
|---|---|
| **ALFA** | **o que eu escuto** — e se, ao escutar, eu **consumo** o sinal (ATIVO/PASSIVO) |
| **BETA** | **sob que condições** aquilo conta |
| **GAMA** | **o que me liga e me desliga** |
| **DELTA** | **o que eu emito** — a resposta final |
| **ZETA** | **a minha relação com os outros MODs** |

*Correção do Daniel, 07/12/2026:* **"na ausência do ALFA, o GAMA também é 'o que eu
escuto', com também 'sob que condições aquilo conta'."** A tabela acima é limpa demais.
Sem ALFA, o GAMA acumula os três papéis — é a fonte (§4.5 do `MANUAL.md`), obedece ao
`THR_IN`/`THR_OUT` quando está num gatilho analógico (conserto da 1.0.11), e continua
sendo o interruptor. É a frase dele de sempre: *ALFA e GAMA são a mesma coisa, e só deixam
de ser quando atuam juntas.*

### A distinção que falta

O motor responde a duas perguntas diferentes e a tela as trata como uma só:

1. **"este sinal físico chega ao jogo?"** — é supressão. É **consumo**, estágio ALFA.
2. **"esta resposta sai?"** — é execução, estágio DELTA.

Hoje só existe **um** supressor em todo o motor: o bit `PASSIVO` do campo MODO do ALFA
(`SHIFT_FONTE_PASSIVO`, bit 10). Ele não é um campo de supressão; é um modo da fonte — e
por morar ali, não tem condições próprias.

### O que foi medido

Dezessete cenas, `ferramentas/mede_supressao.py`, linha RAM 1.0.20 (as duas linhas são
provadamente o mesmo motor); o quadro abaixo tem dezesseis — falta o controle da cena 9,
que é o par da 8. **O número era "quinze" até 09/12/2026**, e estava velho: a contagem
ficou parada enquanto o banco crescia. Ele hoje tem 29, e as doze últimas são do item
*RESOLVIDO na 1.0.52*, mais abaixo. Esta bateria observa a **entrada física**, não um destino —
é a única forma de ver supressão, porque supressão não produz saída: ela tira.

| cena | o que chega ao jogo |
|---|---|
| CROSS como ALFA **PASSIVO**, MOD ligado | nada |
| o mesmo, **MOD desligado** pelo gatilho | **nada** |
| o mesmo, MOD só em **D2**, aparelho em **D1** | passa |
| CROSS **ATIVO** | passa |
| o **botão do gatilho** de um MOD PASSIVO | **nada** |
| o mesmo em ATIVO | passa |
| **LY** PASSIVO, `THR_IN 50`, entradas 20 **e** 80 | **nada nas duas** |
| MOD PASSIVO **bloqueado por ZETA BLOQ** | **nada** |
| MOD PASSIVO **desligado por ZETA EXCL** | **nada** |
| MOD PASSIVO com **DELAY de 1200 ms** | **nada, desde o primeiro quadro** |
| `TOUCH_X` PASSIVO → o eixo X | nada |
| `TOUCH_X` PASSIVO → o **botão** TOUCH | **passa** |
| botão TOUCH PASSIVO → o **eixo X** | **passa** |
| botão TOUCH PASSIVO → o botão | nada |
| **sem ALFA** + PASSIVO → o botão do gatilho `L3` | **nada** |
| o mesmo em ATIVO | passa |

**Conclusão de uma linha: de tudo que o MOD tem, só o DOMÍNIO alcança a supressão.**
Não o GAMA, não o BETA, não o ZETA, não o DELAY. É por isso que ela parece agir sozinha —
e é exatamente o que o Daniel pediu para elaborar: *"a supressão precisava obedecer
condições como THR_IN, THR_OUT, ZETAs"*.

**O touchpad é a pista boa**, e foi observação dele. Ali a supressão já é **granular por
acidente**: `TOUCH_X`, `TOUCH_Y` e o botão `TOUCH` são três entradas independentes, e o
PASSIVO só come a que você nomeou. Nos outros controles isso não aparece porque cada fonte
é uma entrada só. O touchpad mostra, sem custo nenhum, como seria uma supressão com lista.

### A engenharia: supressão tem FORMA, não só liga/desliga

Tornar a supressão condicional não é uniformemente bom, e é aqui que a engenharia tem de
ser feita antes do código. Um botão é binário; um eixo é contínuo. A mesma regra produz
resultados opostos nos dois.

**Três formas possíveis**, e elas não competem — servem a casos diferentes:

| forma | o que o jogo vê | para quem serve |
|---|---|---|
| **CORTE** (hoje) | nada, nunca | botão que não deve existir naquele domínio |
| **JANELA** | passa fora da zona, some dentro | gatilho que o jogo só deve ver até certa profundidade |
| **TETO** | passa, **limitado ao limiar** | eixo — satura em vez de cair |

**A JANELA produz degrau.** Com `LY` e `THR_IN 50`, o jogo vê o eixo subir até 49 e
**cair a zero**. Para um botão isso é natural; para um eixo é quase sempre ruim, porque o
jogo interpola e lê aquilo como um movimento brusco.

**O TETO é o análogo contínuo da supressão, e não tem degrau.** E é o espelho exato da
técnica que o Daniel já usa do outro lado: o `MULT x1.9` satura a **saída** cedo (o `LY`
em 53 já entrega `R2 = 100`); o TETO satura a **passagem**. Mesma matemática, lados
opostos. É a forma que faltava no vocabulário.

**Recomendação:** a forma **não** deve ser um campo que a pessoa escolhe na mão. Ela deve
sair da **categoria da fonte**, como o BETA já faz — CORTE para botão, e a escolha entre
JANELA e TETO só aparecendo para eixo e gatilho analógico, que é onde ela significa algo.

### Que condições devem alcançar a supressão

| condição | alcança hoje | deve alcançar | por quê |
|---|---|---|---|
| **domínio** | **sim** | sim | é o escopo natural, e já funciona |
| **GAMA** (liga/desliga) | não | **sim** | é o que se espera de um interruptor |
| **ZETA BLOQ** | não | **sim** | bloquear tem de desmontar tudo, consumo inclusive |
| **ZETA EXCL** | não | **sim** | desligar é desligar |
| **THR_IN / THR_OUT** | não | **sim**, via forma | é a própria definição de JANELA e de TETO |
| **DELAY** | não | **sim** | "espere 300 ms antes de calar" é pedido legítimo |
| **ZETA ASSOC** | não | **não** | ASSOC é herança de acionamento para a **resposta**. Supressão herdada seria um MOD calando uma entrada que ele não declarou — ação à distância, invisível na tela. É o único "não" desta tabela, e é deliberado. |

### O risco que precisa estar resolvido ANTES de construir: a borda que não existe

Se a supressão deixa de ser permanente, ela em algum momento **se levanta** — e aí o sinal
cru volta. Se a pessoa estava **com o botão apertado** naquele instante, o jogo passa a ver
o botão já pressionado, **sem nunca ter visto a borda de subida**. Jogo que arma no
`event_press` não vê nada: para ele, nada aconteceu. Com eixo é pior — o jogo vê saltar de
0 para 80 num quadro.

**Este projeto já resolveu esse problema uma vez**, na troca de perfil: o `Ent_Trava` /
`Ent_Livre` do `Run_Instance_v3` segura a instância até **tudo passar por repouso** —
fonte fora da zona e nenhum botão de gatilho pressionado. O comentário do próprio código
diz por quê: com `L1` como fonte, a instância entrava já dentro da zona e o STATIC travava
sozinho.

**A mesma regra tem de valer aqui:** quando a supressão se levanta com a entrada ainda
acionada, ela **continua valendo até aquela entrada voltar ao repouso**. Não é detalhe de
implementação; é parte da definição do recurso, e sem isso a supressão condicional entrega
comportamento fantasma que ninguém consegue depurar.

### O custo

Uma máscara de supressão por MOD, `Sup_nn`, **fora dos três SPVARs** — exatamente onde já
vivem o `Fin_nn`, o `Zeta_Um` e o `Zeta_Blk` —, emitida pelo app no `Config_Inicial`:

| recurso | hoje | com a máscara | teto |
|---|---:|---:|---:|
| slots de variável, RAM (30 MODs) | 627 | ~657 | 1.024 |
| slots de variável, antiga (20 MODs) | 487 | ~507 | 1.024 |
| bits do registro de 96 | — | **nenhum** | — |
| árvores de despacho | 28 | **30** | — |

Memória tem folga. **O caro são as duas árvores de despacho**: tamanho de código é o
recurso que dói neste projeto, e foi ele que fez o teto parar em 30 MODs e não em 31. A
forma (CORTE/JANELA/TETO) sai da categoria da fonte e **não** custa campo nem bit.

### RESOLVIDO na 1.0.52 — o MODO por entrada, no lugar da máscara

**09/12/2026.** A pergunta de escopo foi feita ao Daniel — a máscara contém só as entradas
que o MOD já toca, ou qualquer uma das 22? — e a resposta foi *"só as entradas que o MOD já
toca"*, com a dúvida honesta: *"por outro lado, quando um botão é suprimido, abro um mod
dedicado a ele. Parece contraditório, né."*

**Não é contraditório: são os dois lados da mesma frase.** O MOD dedicado ao botão *é* o MOD
que toca o botão. E a biblioteca prova, contada e não estimada (61 MODs em uso, 7 jogos):

| | |
|---|---:|
| MODs em PASSIVO | **30** (6 com ALFA real, 24 sem ALFA) |
| que calam **uma** entrada | 26 |
| que calam **mais de uma** | **4** |
| silenciadores puros (ALFA + PASSIVO, sem gatilho e sem DELTA) | **0** |

Os quatro, e em todos a entrada extra é carona:

| MOD | cala hoje | queria |
|---|---|---|
| Mad Max 07 · Mirar com a arma | L1, TOUCH, **TRIANGLE** | o L1 — e o TRIANGLE é o gatilho do "Travar acelerador" no mesmo D2 |
| Mad Max 08 · Ajuste vertical da mira | **L1**, LY | o LY |
| GPs e Rally 06 · Freio de mão Rally | **R3**, TOUCH | o TOUCH |
| GTA VI 15 · PeskA1 | **CIRCLE**, TOUCH | e o CIRCLE é o ALFA do MOD_14 no mesmo D3 |

**É esse o defeito, e é só esse:** um interruptor para o MOD inteiro, num MOD com três
gatilhos. Em 61 MODs ele nunca precisou calar uma entrada que o MOD não tocasse — **zero
vezes** — e a leitura larga, além de não ter sido pedida, **já existe**: a cena 1 deste
banco é `fonte=CROSS, passivo=1, dst=[0,0,0,0]` e devolve "NADA chega ao jogo", contra o
controle em ATIVO que passa. Um silenciador permanente custa **um slot de MOD e zero linha
de código**.

#### O que foi construído

Não a máscara de 22 bits, e por isso o `+1.088 bytes / +30 slots / +30 de pilha` medidos
para aquela sonda **não foram gastos**:

| | o plano acima | o que entrou |
|---|---|---|
| onde mora | `Sup_nn`, 30 inteiros novos | **bits 10-14 do `Fin_nn`**, que já existia |
| indexação | árvore `Get_Sup`/`Set_Sup` nova | `SHIFT_SUP + Gatilho_Idx(g)` — a conta do VE, BLOK caindo no 14 |
| custo | +1.088 B, +30 slots, +30 pilha | **+80 B, 0 slot, 0 pilha** — medido no Build de 09/12, abaixo |
| trava de repouso | necessária | **não existe**: nada é condicional |
| migração | — | **nenhuma** |

A migração é zero por uma escolha de polaridade: o bit **ligado** é a exceção (`ATIVO`), e
zero cala. O `Fin_nn` nasce em zero no boot, e o `embutir.py` confirmou: os dois hashes de
comportamento ficaram **inalterados desde a 1.0.30**, com as 38 verificações antigas
passando. Neutralidade medida, não afirmada.

E o preço também não ficou em desenho: o Build de 09/12/2026 (item 8) mediu **+80 bytes e
zero slot, zero pilha** nos quatro scripts. O pior caso de 30 MODs fechou em **60.832 bytes
(92,85%)**, com 0 erros e 0 avisos.

#### O que ficou de fora, e por quê

- **As formas CORTE/JANELA/TETO** — nenhum dos 4 casos defeituosos é sobre forma, e elas só
  valem para eixo. A análise acima fica de pé para quando houver demanda medida.
- **As condições (GAMA, ZETA, DELAY alcançando a supressão)** — o próprio motor explica, no
  v3zk: *"o gatilho precisa ficar suprimido sempre, senão o próprio toque que liga o MOD
  vazaria pro jogo"*. Nos 24 MODs sem ALFA isso produziria um clique espúrio a cada
  acionamento. A exceção é estática pelo mesmo motivo que o PASSIVO é.
- **A máscara geral de 22 entradas** — existe, está medida, custa um slot.

#### O que mediu, e o que guarda

Doze cenas novas neste banco (18 a 29), com cinco controles. A mais forte é a identidade: a
cena 21 (as três exceções ligadas) saiu **byte a byte igual** à cena 22 (o MOD em ATIVO).
E a cena 23 prova o avesso: com o MOD em ATIVO, os bits ficam **inertes**.

O portão de publicação ganhou a 39ª verificação, `o MODO por entrada solta só a entrada
marcada`, com **controle interno** — mesmo MOD, mesma palavra do `Fin_nn`, UP calado e DOWN
passando. Um motor que ignore o bit cala os dois; um que ignore o PASSIVO solta os dois.
Vista reprovar com as cinco guardas do `Sup_Passa` removidas. No app, 24 afirmações no
`testa_dom.js` e **nove sabotagens**, cada uma reprovando na afirmação certa.

**Armadilha paga neste trabalho, e vale para quem medir supressão depois:** o SHARE **não
passa limpo** nem com o molde vazio — apertá-lo produz TOUCH na saída, pelo tempo em que
ficou apertado **mais 190 ms** (o `TIME_TOQUE` de 200 menos um quadro: 10 ms segurado dão
200 ms de toque; 500 dão 690). Não é
defeito: é o `Util_ShareToque`, que anula o SHARE (ele abre a tela de captura e tira a
pessoa do jogo) e emite um toque curto no touchpad. Dos 16 botões, medidos um a um com
**zero MOD configurado**, só o SHARE tem esse desvio.

### O que NÃO fazer

- **Pôr a supressão no DELTA.** Primeira versão desta proposta, derrubada pelo Daniel:
  *"mas o DELTA é sempre a resposta final"*. Ele está certo. No motor, `set_val(X, 0)` numa
  entrada e `set_val(X, v)` num destino são a mesma operação — eu olhei para o mecanismo e
  esqueci do significado. E seria pior que impreciso: no DELTA, suprimir e responder
  ficariam **exclusivos**, quando hoje um MOD PASSIVO faz **as duas coisas ao mesmo tempo**.
- **Mover o `Suprime_Fonte` para depois do teste de instância ativa.** Uma linha, custo
  zero, e **muda MODs gravados**: quem usa PASSIVO hoje conta com a supressão permanente.
  **30 MODs em 140** na biblioteca do Daniel usam PASSIVO — 6 com fonte de verdade e 24
  para calar o botão do gatilho. E, pior, nos 24 a mudança **quebraria** o MOD: ver abaixo.
- **Um bit novo no registro de 96.** Não há. "Nao ha bit livre" continua valendo.
- **O quarto `DST_TIPO`.** O valor 3 está de fato livre — o "COMBO" foi absorvido pelo
  TURBO e tem zero ocorrências no `index.html` —, mas pelo motivo acima não é o lugar da
  supressão. Fica anotado como vaga para um DELTA de verdade.

### Quem usa PASSIVO hoje — lido na biblioteca, não estimado

**Correção de 07/12/2026.** Uma versão anterior deste item dizia *"1 MOD em 140 usa
PASSIVO"*. **São 30.** O número veio de um comentário do código que falava de um caso
específico (o Mad Max MOD 08) e foi lido como se fosse o total. Lido na biblioteca:

| | quantos | o que o PASSIVO faz ali |
|---|---:|---|
| PASSIVO com **fonte de verdade** | **6** | suprime a fonte — Mad Max 03 (`L1`), 08, 12, 13 (`LY`), 15 (`RX`), GPs e Rally 06 (`TOUCH`) |
| PASSIVO **sem ALFA** (`---`) | **24** | suprime o **botão do gatilho** |

O segundo é o **padrão dominante da biblioteca**, e não era óbvio: o `Suprime_Gatilhos`
roda pelo bit PASSIVO **independente de haver fonte**. Medido (cena 16): sem ALFA, PASSIVO,
gatilho HOLD no `L3`, DELTA TURBO — o `L3` cru não chega ao jogo; em ATIVO, chega.

### Por que o passo intermediário foi DESCARTADO

Havia um passo 2 nesta proposta: *"o PASSIVO ganha condições"* — a supressão da fonte
declarada passando a obedecer GAMA, ZETA e DELAY. Ele saiu, e quem o derrubou foi a
própria biblioteca.

Naqueles 24 MODs o **gatilho é quem liga o MOD**. Se a supressão seguisse o estado: MOD
desligado → o `L3` passa → a pessoa segura o `L3` → o MOD liga → a supressão começa. **O
jogo já viu o `L3` apertado e agora o vê sumir: um clique espúrio a cada acionamento.**
Não é risco, é quebra — e no padrão mais usado.

É o mesmo fenômeno da *borda que não existe*, visto do outro lado: lá a supressão se
levanta com a entrada acionada; aqui ela **desce** com a entrada acionada. As duas pontas
precisam da mesma regra de repouso, e isso é mais uma razão para a supressão condicional
nascer num campo novo, onde a regra pode valer desde o primeiro dia, do que ser enxertada
num campo que 30 MODs já usam.

### Os dois passos

**Passo 1 — a supressão se explica e se enxerga. FEITO em 07/12/2026.** Zero motor, zero
bit, zero variável, e nada gravado mudou. O que já existia e o que faltava:

| a verdade medida | onde estava | onde está agora |
|---|---|---|
| leva junto **os botões dos gatilhos** | observação por MOD, desde a 1.0f | igual |
| **por entrada, quem a está suprimindo** | o quadro *"Botões que não chegam ao jogo"*, por domínio, desde a 1.0.21 — e ele já dizia também quem **escreve** naquele botão pelo DELTA | igual |
| outro MOD em PASSIVO na **mesma** entrada | observação por MOD, desde a v7m | igual |
| vale no **domínio inteiro, ligado ou desligado** | **em lugar nenhum** | observação em todo MOD PASSIVO, o quadro e a ajuda |
| **não obedece ao BETA** | **em lugar nenhum** | idem, citando o `THR_IN` configurado |

**A última é a que tinha dente.** Com o ALFA num eixo e o `THR_IN` em 50%, a tela mostrava
`≥50%` ao lado de uma entrada que é engolida no curso inteiro: quem lê o campo conclui que
o corte começa na zona. Não começa — a zona condiciona a **resposta**.

E isso virou portão, não conferência de uma vez: é frase de tela que descreve comportamento
medido em outro lugar, e esse é o par que se solta sem dar sinal. A verificação está no
`ferramentas/testa_dom.js`, chama a própria `alertas()` do app com quatro MODs montados ali
— eixo com zona, botão, sem ALFA, e um ATIVO de controle — e **falha no app anterior**.

**Passo 2 — escuta exclusiva. A primeira fatia saiu na 1.0.52, e saiu de graça.** O que o
Daniel pediu, lido na biblioteca, não era a lista: era **um interruptor por entrada em vez
de um por MOD**. Isso entrou em cinco bits do `Fin_NN` — zero variável, zero slot, zero
migração —, e a seção *RESOLVIDO na 1.0.52* acima tem a decisão, os quatro MODs que a
pediam e as doze cenas que a mediram.

O que **continua de pé** desta proposta é a parte larga: a máscara `Sup_nn`, uma **lista**
de entradas que o MOD consome, com condições próprias (zona, GAMA, ZETA, DELAY, com a regra
do repouso nas duas pontas) e **forma** vinda da categoria da fonte. É o touchpad
generalizado — e nenhum caso da biblioteca o pede hoje.

**E o ponto que torna isto viável: o campo é novo e opcional.** O `PASSIVO` fica
**exatamente como é** — corte total, só o domínio —, e passa a ser o atalho documentado
para "corte total da minha própria entrada, e dos meus gatilhos". **Nada dos 30 MODs
muda.** Duas formas, não duas semânticas.

### O que falta decidir

O **passo 1** está feito, e o **interruptor por entrada** do passo 2 também — este último
sem gastar nada do que a medição abaixo reservou (*RESOLVIDO na 1.0.52*).

O que falta é a **máscara larga**, e ela dependia de uma única pergunta, que não é de
comportamento — é de orçamento: **as duas árvores de despacho a mais**. Tamanho de código é
o recurso que dói neste projeto, e foi ele que fez o teto parar em 30 MODs e não em 31. A
medição abaixo continua valendo, e hoje ela é o **argumento de não construir**: o preço
está medido, e a demanda que o justificaria é zero.

#### O preço, medido — a sonda do Build, 08/12/2026

Estimar isto seria chute, e o chute anterior sobre variable slots errou por mais do dobro
(item 8). Então foi medido: o `RAM_PIOR_CASO_30_MODs` **mais** 30 variáveis `Sup_nn` e duas
árvores de despacho de 30 entradas — **as `Get_Spvar_A`/`Set_Spvar_A` do próprio script,
copiadas e renomeadas**, para que a sonda meça a forma real (busca binária) e não uma lista
chapada que custaria outra coisa. Duas armadilhas pagas antes do Build: a sonda é
**chamada** de dentro do `Config_Inicial`, porque função órfã vira aviso GPC3005 e o
compilador não contaria o custo dela; e o índice é uma **variável**, não uma constante, que
o compilador poderia dobrar.

| | byte size | variable slots | peak stack |
|---|---:|---:|---:|
| RAM, 30 MODs *(a base da manhã)* | 60.352 — 92,11% | 637 | 668 |
| RAM, 30 MODs **+ sonda** | 61.440 — 93,77% | 667 | 698 |
| **as duas árvores custam** | **+1.088** | **+30** | **+30** |

Os `+30` são exatamente as 30 variáveis `Sup_nn`, e os dois andaram na mesma medida.
**Cuidado com a generalização, que eu fiz aqui e estava errada:** esta medida vale para
*acrescentar variáveis globais*, não para qualquer mudança. Os Builds da tarde do mesmo dia
(item 8) subiram **1** slot e **2** de pilha, porque levavam também uma função nova com
parâmetros. Nenhum dos dois é problema de qualquer forma — 65% e 68%.

**Sobram 3.600 bytes depois das árvores** — eram 4.080; o BLOK bimodal da 1.0.23/1.0.44
gastou 400 deles e o MODO por entrada da 1.0.31/1.0.52 gastou 80 (item 8), deixando 4.688
antes das árvores. O passo 2 inteiro ainda tem três peças que
saem deles: a linha de emissão por MOD no `Config_Inicial` (~450, pelos ~15 bytes por linha
que os Builds dão), a avaliação da máscara no pipeline, e a tela do OLED para editá-la.
Cabe — **mas as três últimas são estimativa**, e por isso a ordem de trabalho é
motor → emissão → tela, **com um Build depois do motor**: se até ali tiver gasto perto de
2.000, a tela entra; se tiver estourado a previsão, a forma da tela se decide com o número
na mão em vez de no fim.

O registro de 96 bits **não é tocado** em nenhuma hipótese.

### Para reproduzir

```bash
python3 ferramentas/mede_supressao.py
```

As cenas usam `medir.py` diretamente: `M.EXE = M.constroi()`, e cada cena é um
`M.cena_de(M.trincas({'m': mod})['m'], ordens, watch=[entrada])`, observando a **entrada
física** em vez de um destino — é isso que mede supressão em vez de resposta. São 29: as 17
do passo 1 e as 12 do MODO por entrada, cinco delas controles.

## O que este estudo não respondeu

- **Saturação — respondida pela metade, e a metade boa.** O Build diz que o `peak stack`
  **não cresce** com a carga: 30 MODs cheios dão o mesmo 668 do script vazio (item 8). Logo
  não há risco de estouro de pilha por número de MODs. O que continua sem medida é o
  **tempo**: se as 2.172 chamadas cabem nos 10 ms de uma volta. Isso nenhum Build responde
  — só o aparelho, com um MOD de referência e cronômetro.
- **A resposta real em milissegundos.** O banco mede em quadros de 10 ms. O único ponto de
  hardware que existe é o TURBO de 149,8/50,1 ms, e ele diz que as **tabelas de tempo** são
  fiéis — não quanto tempo o aparelho leva entre o dedo e o console.
- **O tremor real.** Ver o item 4 do plano.
