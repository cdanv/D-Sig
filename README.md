<img src="mascote.png" alt="A mascote do D-Sig: uma vespa-marinha" width="150" align="right">

# D-Sig

**Roteador de sinais para Cronus Zen.** Um script GPC que recebe uma entrada do controle
e a encaminha para até quatro saídas, com condição, gatilho, tempo e relação entre MODs —
mais um aplicativo web que cataloga as configurações, explica o que cada uma vai fazer e
gera o script pronto para o Zen Studio.

Depois de gravado, **os MODs se ajustam no próprio aparelho** — pelo OLED e pelo controle,
sem computador — e o que você mudar ali sobrevive ao desligamento.

👉 **[cdanv.github.io/D-Sig](https://cdanv.github.io/D-Sig/)** — o aplicativo

---

## Por que existe

Escrever GPC à mão para cada ideia funciona até a terceira. Depois começam os problemas
que não são de programação:

- **Dois MODs brigando pela mesma saída** e nenhum jeito de ver isso antes de jogar.
- **Mudar um tempo** exige abrir o script, achar a linha, recompilar e regravar.
- **Lembrar o que cada script faz** três meses depois.
- **Ajustar no sofá**, com o jogo rodando, sem o computador por perto.

O D-Sig resolve isso tratando cada ideia como um **MOD**: um objeto com fonte, condição,
gatilho, saídas e relações. São 20 MODs por script, cada um descrito em 96 bits que vivem
na EEPROM do Cronus — então o ajuste feito no aparelho **sobrevive ao desligamento**.

## O que você precisa

| | |
|---|---|
| **Cronus Zen** | com um DualSense (PS5). O script é escrito para esse par |
| **Zen Studio** | para compilar e gravar o script |
| **Um navegador** | o app é uma página só, funciona offline depois de aberta |

O app é um **PWA**: abra o link, use o "Adicionar à tela de início" do navegador e ele
passa a abrir como aplicativo, sem barra de endereço e sem internet.

## Começando

**1. Monte a configuração no app.** Crie um jogo, dê nome aos quatro domínios, e adicione
MODs. Cada MOD tem cinco seções:

| seção | o que define | exemplo |
|---|---|---|
| **ALFA** | a **fonte**: qual entrada o MOD observa | o analógico esquerdo |
| **BETA** | a **condição**: a partir de que valor ele conta como acionado — e, sem ALFA, a **intensidade** da resposta | acima de 20%; ou travar em 50% |
| **GAMA** | o **gatilho**: o que liga e desliga o MOD | dois cliques no CROSS |
| **DELTA** | a **saída**: para onde o sinal vai, e com que tempo | TURBO no CROSS, 150 ms |
| **ZETA** | a **relação** com os outros MODs | exclui o MOD_04, bloqueia o MOD_07 |

MOD parecido com outro não precisa ser refeito: **Copiar este MOD**, no fim da tela do
MOD, e depois **Colar MOD copiado**, na tela do jogo — do mesmo jogo ou de outro. A cópia
entra na primeira vaga da lista e abre para editar.

O app mostra, em português, o que a combinação vai fazer — e **avisa** quando as
configurações se atrapalham: dois MODs escrevendo no mesmo destino, alvo de ZETA que não
divide domínio com quem o aponta, cadeia de ASSOC fechada em círculo, gatilho que o
PASSIVO engole.

**2. Gere e grave.** "Gerar código" entrega o `.gpc` inteiro. Abra no Zen Studio, Build,
grave num dos slots. O Cronus guarda **256 KB** de scripts e cada D-Sig ocupa cerca de
51 KB: cabem **4** com folga, e um 5º só se os cinco forem dos menores.

**3. Ajuste no aparelho.** **R1 + OPTIONS** abre o menu no OLED. Dali se cria, edita,
reordena e apaga MOD sem computador — `UP`/`DOWN` navega, `LEFT`/`RIGHT` ajusta, `X`
confirma, `SHARE` por 1 s grava na EEPROM. A lista completa de comandos está dentro do
próprio app, na ajuda.

## Os quatro domínios

Cada script tem quatro **domínios** — conjuntos de MODs que ligam juntos. Um MOD pode
pertencer a vários ou a nenhum, e só um domínio fica ligado por vez:

| | |
|---|---|
| **L1** + duplo-clique no **L3** | D1 |
| **R1** + duplo-clique no **R3** | D2 |
| **L1** + segurar o **L3** | D3 |
| **R1** + segurar o **R3** | D4 |

O L1 (ou o R1) tem de estar pressionado durante a ação no analógico — é o comando que mais
se esquece. O mesmo comando, no domínio que já está ligado, desliga. O LED do Cronus muda
de cor e o OLED mostra o nome que você deu ao domínio.

Serve para separar contextos do mesmo jogo: a pé e no veículo, mira e movimentação,
combate e exploração.

## Limites, sem letra miúda

| | |
|---|---|
| MODs por script | **20** |
| Scripts D-Sig no Cronus | **4** com folga; o 5º só se forem dos menores (256 KB no total, ~51 KB cada) |
| Destinos por MOD | **4** |
| Domínios | **4** |
| Nome do jogo no OLED | 34 caracteres (17 por linha, quebrados na palavra) |
| Nome de domínio no OLED | 9 caracteres |

**O que não sobrevive ao desligamento sem o app:** nada, desde a 1.0.10. Antes dela,
deletar ou reordenar MODs no aparelho perdia as relações ZETA no boot seguinte. Hoje uma
permutação gravada na EEPROM mantém tudo no lugar. A EEPROM fecha em **64 de 64
palavras** — 60 para os 20 MODs, 3 para a permutação, 1 para o selo.

## Estado

**Versão 1.0.52.** **O `PASSIVO` deixou de ser um interruptor só.**

Um MOD em **PASSIVO** cala do jogo a fonte que escuta **e os botões dos seus gatilhos**.
Isso é o que quase sempre se quer — e era um interruptor para o MOD inteiro, num MOD que
pode ter **quatro gatilhos e um BLOK**. Quem queria calar um botão calava os cinco.

Agora cada entrada do GAMA tem o seu próprio **· sinal cru**, `ATIVO` ou `PASSIVO`, abaixo
do botão a que pertence. `PASSIVO` é o de sempre; `ATIVO` é a exceção: **aquele botão chega
ao jogo, apesar do PASSIVO do MOD**, e os outros continuam calados.

**Quem pediu foram quatro MODs da biblioteca, contados e não estimados.** Dos 30 MODs em
PASSIVO, 26 calam uma entrada só e estão certos. Os outros quatro levam carona: um deles
cala o **TRIANGLE**, que é o gatilho de outro MOD do mesmo domínio; outro cala o **CIRCLE**,
que é o ALFA do MOD vizinho. Não existe, na biblioteca inteira, um MOD que queira calar
uma entrada que ele não toca — então o campo contém **só as entradas que o MOD já toca**.

**Não custou variável nenhuma.** Os cinco bits moram no 10 ao 14 de uma palavra que já
existe (a mesma que guarda o VE e o MODO do BLOK) e que o app reenvia a cada boot. A
alternativa medida — 30 variáveis novas e duas árvores de despacho — custaria **1.088
bytes**. O que este custou foi medido no compilador: **+80 bytes**, e nenhum slot de
variável nem de pilha. O pior caso de 20 MODs desta linha fechou em **56.784 bytes —
86,67%**; o de 30 MODs da linha RAM, com o mesmo motor, em 92,85%. Zero erros e zero
avisos nos dois.

**E nada do que já está gravado mudou.** O bit **ligado** é a exceção, não o silêncio: a
palavra nasce em zero, logo todo MOD existente continua exatamente como era. Os dois hashes
de comportamento do `embutir.py` ficaram **inalterados desde a 1.0.51**.

**Medido, não afirmado.** Doze cenas novas no banco de supressão, cinco delas controles. A
mais forte é uma igualdade: com as três exceções ligadas, a saída é **byte a byte igual** à
do mesmo MOD em `ATIVO`. E o avesso também: com o MOD em `ATIVO`, os bits ficam inertes.
O portão de publicação ganhou a verificação de número **38**, com controle interno — mesmo
MOD, um gatilho calado e o outro passando —, e no app são 24 afirmações e **nove
sabotagens**.

**O que ficou de fora, de propósito:** a supressão não ganhou condições. O gatilho precisa
ficar calado **sempre**, senão o próprio toque que liga o MOD vazaria para o jogo — e em 24
dos 30 MODs é o gatilho que liga o MOD. A exceção é estática pelo mesmo motivo que o
PASSIVO é.

### 1.0.51 — o OLED mostra o nome que você deu ao MOD

**O OLED mostra o nome que você deu ao MOD.**

A tela do Cronus dizia `MOD_01`, `MOD_02`, `MOD_03` — e quem tem dez MODs configurados não
sabe qual é qual com o controle na mão. Agora cada MOD tem um campo **Nome no aparelho**, de
até **7 caracteres**, e é ele que o OLED escreve: no cabeçalho de cada tela do MOD, na lista
de MODs, e na lista do ZETA.

**Não custou um byte no Cronus.** Os trinta `const string` dos rótulos já existiam e já eram
impressos; o app passou a escrever neles, pela mesma estrada que já levava o nome do jogo e
os quatro nomes de domínio. O script não ganhou uma linha de código — só texto diferente.

**Os 7 são medidos.** O rótulo é impresso em quatro posições, e manda a mais apertada: o
cabeçalho do wizard, em `x=78`, onde sete caracteres a 7 px terminam em **127** dos 128 px
da tela. O oitavo sairia. E o `MOD_01` de sempre já ocupava 6 dos 7.

| onde | `x` | cabem |
|---|---:|---:|
| **cabeçalho do MOD** | **78** | **7** |
| cabeçalho, variantes | 72 · 70 | 8 |
| lista do ZETA | 30 | 14 |
| lista de MODs | 5 | 13 |

O número não é escolhido nem copiado: o portão **lê os `x` do script** e reprova se o teto
do app não couber no mais apertado deles — e reprova nas duas direções, subir o teto ou mover
a coluna.

Vazio, o OLED continua em `MOD_nn`. Acento vira a letra sem acento e aspas saem, pela mesma
regra do nome do jogo. E a **Nota** continua livre e longa, só no app.

### 1.0.49 — o campo `VE` diz as mesmas palavras no celular e no aparelho

**O campo `VE` diz as mesmas palavras no celular e no aparelho.**

O `VE` de cada gatilho do GAMA tinha **três palavras para dois valores**. O app oferecia
`FISICO` e `FISICO + DELTA`; o OLED, ao lado do mesmo campo, escrevia `FISICO` e `+DELTA`.
Quem configurava no celular e conferia no Cronus lia uma coisa aqui e outra ali — e este
é um app para ser usado **com o controle numa mão e o celular na outra**.

Agora os dois dizem `FISC` e `FISC+DLT`, que é o que o MANUAL, o COMPORTAMENTO e a tabela
de campos deste próprio README **já diziam**: a documentação estava certa, o app e o
aparelho é que tinham ficado atrás. São as mesmas oito letras da linha RAM, que as provou
no aparelho — a `x=68`, `FISC+DLT` termina em **124** dos 128px da tela.

E a regra ganhou portão nesta linha. O `testa_tabelas.py` passou a comparar, par por par,
os rótulos do app com as `const string` do script, e a medir se cada palavra impressa cabe
na largura do OLED:

| campo | app | script |
|---|---|---|
| **VE** do GAMA | `VEOP` | `GTL_VE_FIS` · `GTL_VE_DLT` |
| **MODO** do ALFA | `MODOP` | `F1_ATIVO` · `F1_PASSIV` |
| **MODO** do GAMA | `GATMODO` | `GTL_ALT` · `GTL_FIN` |
| **MODO** do BLOK | `BLOKMODO` | `GTL_BLQ` · `GTL_FIN` |

A lista `MODOP` **não existia**: as palavras batiam, mas eram literal solta no app e por
isso ficavam fora da regra. Nomeá-la foi o que a trouxe para dentro.

O portão é o mesmo da linha RAM, onde existe desde a 1.0.1 — ele **não podia** entrar aqui
antes, porque reprovava na hora. Era o último rótulo divergente entre as duas linhas.

### 1.0.45 — o app avisa do gesto fantasma

**O app avisa do gesto fantasma.**

Suspender um MOD **derruba o destino dele, e devolvê-lo o levanta**. Se esse destino é um
botão, e outro MOD lê esse botão com **FISC+DLT**, chega lá uma soltura e depois um
aperto — **um gesto inteiro que ninguém fez**.

Isto não é novo e não é defeito: cada peça faz o que deve. É a soma que surpreende, e foi
ela que encerrava um acelerador travado no meio de uma curva. Agora está medida (cenas C1 a
C5 do banco de ZETA) e **o app avisa**:

> **Gesto fantasma:** AFTER no **R1**: o MOD_09 escreve nesse botão e pode ser suspenso
> (ZETA BLOQ). Suspender um MOD *derruba o destino dele, e devolvê-lo o levanta* — com
> FISC+DLT isso chega aqui como uma soltura e depois um aperto, *sem ninguém tocar no
> botão*.

O aviso aparece na auditoria do MOD, e **só** quando o outro MOD pode ser **suspenso** —
ZETA BLOQ ou GAMA BLOK em `BLOQUEIO`. O EXCL e o BLOK em `FINALIZA` **desligam e não
devolvem**: não produzem o par de bordas, e acender o mesmo aviso neles transformaria o
aviso em ruído.

Qual metade do gesto machuca depende do gatilho:

| reagem à **soltura** | reagem ao **aperto** |
|---|---|
| AFTER, HOLD `ATÉ` | 2CLK, TOGGLE, HOLD `APÓS`, BLOK |

Querendo ler só o dedo, troque o gatilho para `FISC`.

### 1.0.44 — o GAMA BLOK ganhou MODO e VE

**O GAMA BLOK agora bloqueia *ou* finaliza, e pode enxergar o DELTA.**

O BLOK sabia uma coisa só: enquanto você segurava o botão, a resposta do MOD ficava
suspensa; ao soltar, ela voltava. Era útil e era pouco — e o botão do BLOK era o único
GAMA que **não** contava o que outro MOD escrevesse ali. Os outros quatro gatilhos
ganharam essa opção na 1.0.23; o BLOK ficou de fora sem motivo que se sustentasse.

Agora a tela do BLOK tem os mesmos três campos dos outros:

| campo | valores | o que significa |
|---|---|---|
| botão | qualquer um | o botão do BLOK, como antes |
| **MODO** | BLOQUEIO · FINALIZA | suspender enquanto segurado, **ou** desligar o MOD |
| **VE** | FISC · FISC+DLT | só o botão físico, **ou** também o que um DELTA escreve nele |

BLOQUEIO e FISC são o padrão e são o comportamento de sempre: **um BLOK já configurado
não muda em nada.**

**MODO FINALIZA** faz do BLOK um finalizador de verdade — aperta, o MOD desliga, e soltar
**não** o traz de volta. Dispara uma vez por aperto, como o FINALIZA. A diferença entre os
dois está em quem pode religar: o GAMA FINALIZA tem a opção **ALTERNA**, que liga e
desliga no mesmo botão; o BLOK só desliga. Quem quer alternar usa o FINALIZA, que já faz
isso — a mesma função em dois lugares da tela é o que este projeto evita.

**VE FISC+DLT** vale nos dois modos, e é o que faltava para encadear MODs: um MOD que
escreve **R1** pelo DELTA agora **suspende** — ou **desliga** — outro cujo BLOK está no
**R1**, sem ninguém tocar no botão. As três regras dos outros gatilhos continuam valendo:
o botão tem de ser um destino possível, **TOUCH** e **SHARE** não são, e **o MOD nunca
enxerga o próprio DELTA**.

Nada disso ocupou bit novo no MOD. Os dois campos moram na mesma palavra que já levava o
modo e o VE dos outros quatro gatilhos, nos bits 8 e 9, que estavam vazios — e o bit 8 não
foi escolhido: é exatamente onde a sequência dos outros quatro VE continua. É configuração
de **RAM**, como o próprio BLOK sempre foi: vive até o Cronus desligar e o app a reaplica.

### 1.0.43 — a regra dos dois menus, cumprida

**Com o menu de configuração aberto, nada mais chega ao jogo.**

São dois menus no Cronus, e eles sempre tiveram propósitos diferentes:

| | o que faz |
|---|---|
| **OPTIONS** sozinho — o painel | **congela os MODs**, e o controle fica **normal** |
| **R1 + OPTIONS** — o editor | **suprime tudo**: nada chega ao jogo |

O primeiro já era assim. O segundo **só suprimia os catorze botões** de navegação — e os
dois analógicos, o touchpad, o SHARE e o PS continuavam chegando ao jogo. Na prática:
editar um MOD com o polegar encostado no analógico **mexia a câmera**, e o dedo apoiado no
touchpad voltava a desviá-la.

Agora o editor suprime as 25 entradas, e **o SHARE 1 s continua gravando** — aquele gesto
lê a entrada, não a saída.

### 1.0.42 — o app se oferece para atualizar sozinho, mesmo sem ser fechado

O aviso de versão nova já existia, mas só aparecia **na carga** — e um app instalado fica
aberto dias, num tablet semanas. Quem não fechava o app nunca via versão nova. Agora ele
pergunta também **ao voltar** para o app e, se ficar aberto, **de hora em hora**.

Nada atualiza por si: perguntar ao servidor não troca nada. Quando houver versão nova
aparece a barra de sempre, e **atualizar continua sendo o seu toque**.

### 1.0.41 — a biblioteca viaja sozinha entre os seus aparelhos

Editar no celular e depois reeditar tudo no PC acabou. O app guarda uma cópia da sua
biblioteca num **gist privado** da sua conta do GitHub, e a mantém em dia nos dois lados:
cada edição sobe sozinha alguns segundos depois, e o app puxa o que houver de novo quando
você o abre ou volta para ele.

**No primeiro aparelho** você cria um token clássico no GitHub marcando **só o escopo
`gist`**, cola em `Exportar / importar` e toca em **Criar o gist**. **Nos outros** você não
repete isso: copia a **chave do aparelho** e cola. O token fica **só naquele navegador** —
não vai para o repositório, não aparece no `Exportar / importar`, e com o escopo `gist` não
alcança mais nada da sua conta.

**Se os dois lados mudarem** desde a última sincronização, o app **pergunta** qual manter e
não funde nada: fundir sem saber qual jogo é "o mesmo jogo" perderia edição em silêncio.

**Não usei Telegram** nem bot nenhum, e a razão é concreta: um bot só fala com a API dele
usando o **token do bot**, que num app estático fica legível no código-fonte — e quem o
tiver lê e escreve a sua biblioteca inteira. Aqui o token é **seu**, no **seu** aparelho.

Continue exportando de vez em quando: esta cópia vive na sua conta do GitHub, e conta do
GitHub também se perde.

### 1.0.40 — o SINAL vale com fonte de botão

Um `CROSS` como ALFA travando o `LY` só conseguia travar **para a frente**. O campo que
escolhe o sentido existia, estava gravado no MOD, e o motor o jogava fora em silêncio na
borda do travamento. Agora ele vale.

E o BETA com fonte de botão passa a **mostrar o que serve e dizer o que não serve**: o
`SINAL` aparece (só no DELTA STATIC com destino de eixo, que é onde ele faz diferença), o
`MULT` continua escondido — um botão não tem intensidade, o STATIC trava sempre em 100% —
e a tela agora **explica por quê**, em vez de deixar a seção vazia.

Nada muda em nenhum MOD existente: todos estão gravados com o sentido positivo, que é o
que o motor já fazia.

### 1.0.39 — a janela do 2º clique é sua

Eram **três números fixos** no script: 250 ms para trocar de domínio, 250 ms para o
duplo-toque do touchpad e 300 ms para o gatilho 2CLK de um MOD. **A mão é a mesma nos
três** — agora é um número só, e você escolhe:

**200 · 250 · 300 · 400 · 500 · 650 · 800 ms**

O campo está na tela do jogo, junto dos nomes dos domínios, porque é **do jogo** e não de
um MOD: descreve a sua mão, não a função. O padrão é **300 ms**, que é a janela que o 2CLK
sempre teve.

E a janela agora vale o que diz. Medido antes: uma janela de 300 aceitava o segundo clique
só até **290**, e a dos domínios, que dizia 250, aceitava até **240** — o quadro em que a
janela *abre* consumia um pedaço dela. Os sete valores foram medidos um por um, e cada um
aceita exatamente o seu número e recusa o número mais 10.

**O que muda no que você já tem:** trocar de domínio e o duplo-toque do touchpad ganharam
janela maior — de 240 ms efetivos para 300. Quem achava o duplo clique do domínio apertado
tem 60 ms a mais sem mexer em nada. **Se quiser o aperto de antes, escolha 250.**

**Pelo OLED não se edita** — só pelo app, como já é com a opção VE dos gatilhos. Uma tela
nova no aparelho é uma decisão separada.

### 1.0.38 — o DELAY vence na hora

O único erro de tempo do projeto saiu. Um DELAY de 300 ms vencia aos **290**; de 700, aos
690; de 1200, aos 1190. Agora os três batem com a tabela:

| DELAY | antes | agora |
|---|---|---|
| 300 ms | 290 ms | **300 ms** |
| 700 ms | 690 ms | **700 ms** |
| 1200 ms | 1190 ms | **1200 ms** |

Vale com ALFA e sem ALFA, nas duas linhas. Com isso **todos** os tempos configuráveis do
D-Sig medem exatamente o que a tela diz — eram 40 e poucos valores certos e um errado.

**O que muda para você:** cada MOD com DELAY responde 10 ms mais tarde do que respondia.
É o tempo que faltava, não um atraso novo.

### 1.0.37 — o `THR_IN` não é mais oferecido em 0

O app oferecia o valor e escrevia "sem condição"; o aparelho entendia **"nunca responde"**.
Com limiar zero a zona da fonte fica ativa desde o boot, e as respostas só são religadas na
**borda de entrada** na zona — sem borda, nunca voltam. O MOD calava.

Agora a lista do `THR_IN` começa em **5**, nos dois lugares em que ela aparece no app e no
menu do aparelho. O `THR_OUT` continua aceitando 0, que ali significa "sem teto" e funciona.

**Nada do que você tem muda:** nenhum dos MODs da sua biblioteca usa o valor, e um MOD
antigo gravado com 0 **se conserta sozinho** — ao carregar o jogo no app e ao abrir o MOD no
aparelho. O campo continua de 0 a 20 no registro; o que saiu foi a oferta.

### 1.0.36 — o AUTO-FIM do STATIC renova

Uma chamada nova dentro da janela de encerramento **renova o tempo**, em vez de ser
ignorada. Antes, um STATIC com AUTO-FIM de 500 ms caía aos 500 mesmo que você acionasse a
fonte de novo aos 300:

| | antes | agora |
|---|---|---|
| um toque só | cai aos 500 | cai aos 500 |
| 2º toque aos 300 | cai aos 500 | **cai aos 800** |
| 2º e 3º, aos 300 e 600 | cai aos 500 | **cai aos 1100** |

E **sem ALFA**, com o GAMA como fonte, o 2º acionamento **renova** em vez de desligar o MOD
no meio da janela — *"o auto encerramento do STATIC coloca a fonte ALFA ou GAMA praticamente
só para ativar"*. O TURBO por ciclos já fazia isso desde a 1.0.21; agora os dois
auto-finalizadores do D-Sig seguem a mesma regra.

O que **não** mudou, e é a outra metade da regra: um GAMA marcado **FINALIZA** continua
interrompendo dentro da janela, e o **BLOK** continua *suspendendo sem interromper* — ele
congela o relógio e a janela termina depois, descontado o tempo suspenso.

**Nenhum dos 140 MODs da biblioteca usa STATIC com AUTO-FIM**, então nada muda no que você
já tem. É correção do modelo, não de sintoma.

### 1.0.35 — um GAMA em ALTERNA voltou a ser chave

Num MOD que tem ALFA, a opção **ALTERNA / FINALIZA** do GAMA não significava nada: os dois
modos faziam a mesma coisa, e nenhum dos dois conseguia manter o MOD desligado. Medido
antes, com o ALFA no `CIRCLE` e o TOGGLE no `TRIANGLE`, tocando o `TRIANGLE` com o `CIRCLE`
solto — onde só uma chave pode mudar algo:

| | o que o `SQUARE` fez |
|---|---|
| **ALTERNA**, antes | respondeu ao `CIRCLE` **as três vezes** — o `TRIANGLE` não fez nada |
| **ALTERNA**, agora | respondeu, o `TRIANGLE` **desligou a chave**, a 2ª vez não respondeu, o `TRIANGLE` religou |
| **FINALIZA** | responde sempre, e só derruba resposta **de pé** — como deve |

E com o ALFA **segurado**, que é onde o FINALIZA age, a diferença fica nítida: os dois
cortam, mas o FINALIZA deixa o ALFA religar e o ALTERNA não.

```
ALTERNA   corta aos 100 ms e MANTEM                (só o gatilho a levanta)
FINALIZA  corta aos 100 ms e o ALFA religa aos 270
```

Vale para os quatro gestos — 2CLK, TOGGLE, HOLD e AFTER.

É a regra do Daniel: *"quando ALFA e GAMA estão no mesmo MOD, GAMA vira uma chave de
ativação/desativação do ALFA no modo alterna, ou só finaliza no modo finalizar."*

**Nada a reconfigurar.** Um MOD com ALFA **nasce ligado**, inclusive a cada troca de
domínio, então ele continua funcionando sem que você precise armar nada; a chave serve para
desligá-lo quando você quiser. Na biblioteca é **1 MOD em 140** que passa a fazer o que
pedia: *GPs e Rally* MOD 06, "Freio de mão Rally", cujo duplo-clique no `R3` não fazia nada.

### 1.0.34 — um GAMA marcado FINALIZA voltou a finalizar

Num MOD que tem ALFA, marcar um gatilho como **FINALIZA** não fazia absolutamente nada.
Os quatro — 2CLK, TOGGLE, HOLD e AFTER — ficavam inertes: o botão era lido, o gesto era
reconhecido, e a resposta continuava de pé como se nada tivesse acontecido. Medido antes de
mexer, com o ALFA no `CIRCLE` e o gatilho no `TRIANGLE`:

| gatilho | em ALTERNA | marcado FINALIZA |
|---|---|---|
| 2CLK | corta em 130 ms | **não corta** |
| TOGGLE | corta em 100 ms | **não corta** |
| HOLD | corta em 150 ms | **não corta** |
| AFTER | corta em 170 ms | **não corta** |

Na biblioteca do Daniel era **1 MOD em 140**: o *Mad Max* MOD 08, "Ajuste vertical da
mira" — `LY` PASSIVO com TOGGLE no `L1` em FINALIZA, que nunca finalizou. Agora corta, e
quem devolve a resposta é a próxima entrada do ALFA, como sempre foi a regra.

Quem não usa FINALIZA não vê diferença nenhuma: nada mais mudou de comportamento.

### 1.0.33 — um GAMA em `L2` ou `R2` passou a obedecer ao THR_IN e ao THR_OUT

Antes, um MOD sem ALFA com o GAMA num gatilho analógico ligava com **qualquer** toque. Um
`THR_IN` escrito no MOD ficava gravado e ignorado: o gatilho usa `event_press`, que é
*"valor diferente de zero"*, e um toque de **1%** no L2 já ligava o MOD. Para uma mão que
treme, isso é um disparo falso a cada roçar.

Agora o gatilho analógico **é** a fonte, e obedece ao BETA como um ALFA em `L2`/`R2` sempre
obedeceu — fora da zona ele não vê nada: nem nível, nem borda. É a regra do Daniel: ALFA e
GAMA são a mesma coisa, e só deixam de ser a mesma coisa quando atuam juntas. Havendo ALFA,
nada muda: o BETA é do ALFA e o gatilho apenas finaliza.

O painel **BETA do app passou a aparecer** nesse caso, com `MULT`, `SINAL`, `THR_IN` e
`THR_OUT` — antes ele mostrava só os dois primeiros, porque olhava a fonte e não o MOD. O
menu do aparelho ganhou as mesmas quatro linhas.

E a regra da zona virou **uma função só** (`Zona_Thr`), usada pela fonte e pelos gatilhos.
Antes existia em um lugar; agora que são dois usos, não há como divergirem. Com isso saíram
duas variáveis que só serviam para guardar o limiar durante a comparação.

**Nenhum MOD existente muda de comportamento na prática:** os 6 MODs da biblioteca com GAMA
em `L2`/`R2` e sem ALFA têm `THR_IN` em **5**, e um toque de verdade passa de 5 no primeiro
quadro. O que muda é que agora o número pode ser levantado.

**Versão 1.0.32.** **Os eixos do touchpad passaram a ser eixos.**

`TOUCH_X` e `TOUCH_Y` tinham uma categoria própria no BETA que oferecia **só o MULT**, e o
aparelho escrevia `SOMENTE_MULT` na tela. Agora eles têm as mesmas condições de `LX`, `LY`,
`RX` e `RY`: MULT, THR_IN, THR_OUT e **DIR**.

A tela prometia menos do que o motor já fazia. Medido antes de mexer, o `THR_IN` **sempre**
funcionou no touch — ele cai no mesmo caminho dos eixos, não no dos botões. O único campo
que de fato faltava era o `DIR`, que decide se o MOD responde ao lado negativo, ao positivo
ou aos dois. Num touchpad, que é bipolar como um analógico, isso é a diferença entre
"deslizar para a esquerda" e "deslizar".

Com a categoria extra fora, saíram do script um `define`, um ramo do menu, uma tela de OLED
inteira e uma `const string`. **Nenhum MOD existente muda de comportamento** — nenhum dos
140 da biblioteca usava `TOUCH` como fonte. O que muda é o que o app passa a oferecer.

**Versão 1.0.31.** **Todo tempo, no app e no Cronus, agora é escrito em milissegundos** —
e o aparelho deixou de ter uma segunda cópia desses números.

Eram seis notações convivendo: `30ms`, `1.0s`, `0.25s`, `2.0s`, `OFF`, `---`. Agora é uma
só: `1000ms`, `250ms`, `4000ms`, com `---` para desligado.

A parte que importa não é o texto. **Sumiram 44 `const string` e quatro escadas de
`print`** do script — `TRBT_0..7`, `LATT_0..15`, `AFIM_0..11`, `AFT_0..7`. Cada uma era
uma *segunda cópia* de um número que já existia na função `*_Ms` correspondente, e o
comentário que ficava em cima delas registrava o defeito: *"foi esquecer isso que fez a
tela mentir na v3zc"*. O portão compara a tabela do **app** com a função do **script**; a
string do OLED não entrava nessa comparação e podia divergir das duas em silêncio.

Agora a tela imprime o próprio retorno da função, por `Print_Num_Ms`. **O número que a
tela mostra é o número que o motor usa.**

O portão ganhou uma verificação de **notação**: toda entrada das seis tabelas de tempo tem
de casar com `^\d+ms$`, `---` ou `OFF`.

**Versão 1.0.30.** O **AUTO-FIM do STATIC ganhou tabela de tempo própria**, de `50ms` a
`4000ms`.

Na 1.0.29 ele reusava a tabela da Latência do TURBO, que vai de 10 a 750 ms. Economizava —
os dois campos moram nos **mesmos bits** (SPVAR_C 18-21) — mas media a coisa errada: a
Latência é o intervalo *entre disparos* de um TURBO, e o AUTO-FIM é *quanto tempo um
destino fica travado*. Com teto de 750 ms o AUTO-FIM era um pulso, não um prazo.

Os bits continuam os mesmos e **nenhum bit novo foi gasto**. A nova tabela:

`---` · `50ms` · `100ms` · `250ms` · `500ms` · `1000ms` · `1500ms` · `2000ms` · `2500ms` · `3000ms` · `3500ms` · `4000ms`

**E não mexe no selo nem na EEPROM.** O selo é hash do *modelo* do app, não dos bits:
trocar o que um índice significa não muda o JSON dos MODs, então nenhum jogo é marcado
como alterado. E não há aparelho com AUTO-FIM gravado — o recurso entrou na 1.0.29, que
ainda não passou pelo compilador. Sobram 4 dos 16 valores que os bits comportam; mudá-los
é de graça só enquanto ninguém usar o campo.

**Versão 1.0.29.** O **STATIC ganhou um auto-finalizador.**

O STATIC trava o destino e só cai por gatilho finalizador, por outro MOD ou pelo teto do
THR_OUT. Agora ele pode ter um **prazo**: vencido, solta-se sozinho. O padrão é `---`
(desligado), e a tabela era a mesma da Latência do TURBO — 16 valores, de 10 a 750 ms;
desde a 1.0.30 ela é própria, de `50ms` a `4000ms`. Cada acionamento novo dentro da janela
**renova** o prazo, como os outros tempos do projeto.

**Não custou memória nova, e isso foi medido.** O tempo mora nos bits 18-21 do SPVAR_C,
que são o `LAT` do TURBO: num MOD STATIC esses bits são lixo, porque `Get_Turbo_Lat` só é
lido dentro de `Executar_Turbo_Fonte` e do `Disparo_Unico`, ambos atrás de
`DST_TIPO_TURBO`. O cronômetro mora no `DS_TrbSt_X_nn`, a célula opaca de estado do TURBO
— que é `int` comum, RAM, **nunca EEPROM**: o contador roda a cada volta do `main` e não
grava nada. Fora do TURBO essa célula só é tocada por um `Set_TrbSt_X(num, 0)` no
`Aplicar_RespOff_Inst`, que é exatamente o zerar certo ao finalizar.

**Os bits viraram um campo por tipo**, e isso não era opcional: o app põe `lat: 4` de
padrão em **qualquer** MOD, então os 11 MODs STATIC da biblioteca já chegavam com valor
gravado ali — dez com 4 (40 ms) e um com 2. Sem o guarda, os onze passariam a se soltar
sozinhos. Nesta linha há um agravante: a EEPROM guarda o que foi ajustado no aparelho, e
quem a protege é o **selo**, que é hash do modelo do app. Acrescentar o campo muda o selo
de todo jogo, então gravar a 1.0.29 **descarta a EEPROM e reaplica a configuração do
app** — é por isso que os zeros chegam ao Cronus em vez de os 4 antigos sobreviverem.

Na tela do aparelho, o DELTA do STATIC passou a ter **cinco linhas** — as quatro saídas
mais o `AUTO-FIM:` — e por isso rola, pelo mesmo mecanismo da tela do GAMA. As quatro
linhas visíveis ficam; a janela desliza uma. Não cabia uma quinta linha fixa: a quarta já
vai a ~60 e os 64px da tela acabam ali. **As saídas continuam sendo quatro** nos dois
tipos, e o DIRECT nunca rola.

**Versão 1.0.28.** Duas correções achadas numa auditoria. O **GAMA ganhou no aparelho o
campo `VE`** (FISICO / +DELTA), que existia desde a 1.0.23 no app e no motor mas não tinha
tela — era configurável no computador e invisível no Cronus. Com ele o HOLD chegou a cinco
campos, e a tela voltou a rolar em **janela deslizante**. E o **GAMA AFTER deixou de
finalizar às cegas**: a janela de atraso só se abre se houver MOD ativo para desligar, e
se fecha sem efeito caso ele caia antes do fim — antes ela matava o que subisse dentro
dela. A versão anterior validada no compilador é a 1.0.26; a 1.0.27 e a 1.0.28 mudaram o
script e ainda não passaram por ele — a 1.0.29, a 1.0.30 e a 1.0.31 também não. O histórico de cada versão está no
[`LEIAME.md`](LEIAME.md). **O script ainda não passou pelo compilador do Zen Studio nem
pelo aparelho**: antes de confiar nela, faça o Build e confira 0 erros e 0 avisos.

A última validada em hardware é a **1.0.17**: compila com 0 erros e 0 avisos no compilador
do Zen Studio nos seis scripts de jogo e no pior caso (20 MODs com tudo no máximo, 53.216
bytes, 81% do limite), e os ajustes feitos no aparelho sobrevivem ao desligamento.

Cada publicação passa por um portão de **38 verificações** que executam o script num
simulador — entre elas os tempos do TURBO, que foram medidos no PLOT do Device Monitor com
o Cronus na mão e saíram iguais aos do simulador (150/50 ms configurados, 149,8/50,1 ms
medidos). Nenhuma dessas verificações foi aceita sem antes ser provada contra uma sabotagem
deliberada: um script quebrado de propósito tem de reprovar nela, senão a verificação não
está verificando nada.

### O que continua em aberto

1. **Numa sessão de setembro a VM do Cronus rodou a 16,1 ms por volta** em vez de 10 ms, e
   todos os tempos saíram 1,63× mais longos. Não é reproduzível e o script não pode medir
   a própria velocidade. Se os tempos saírem longos, confira a largura da rampa no PLOT do
   Device Monitor — rampa larga significa volta longa.

**O que você ajusta no aparelho volta para o app.** Desde a 1.0.13, **Exportar / importar
→ Importar backup do Cronus (.znbk)** lê o backup que o Zen Studio salva e cria um jogo
por slot com os MODs que estão na EEPROM. Nome dos domínios, cores, anotações, ZETA,
GAMA BLOK e FINALIZA não ficam na EEPROM e não vêm junto. Um slot cujo script ainda não
rodou no aparelho tem as SPVARs zeradas e é pulado.

## Para quem for mexer no código

| arquivo | o que é |
|---|---|
| `index.html` | o app, página única, com o script embutido como template |
| `D-Sig.gpc` | o script avulso, sem comentários, pronto para o Zen Studio |
| `ferramentas/D-Sig.fonte.gpc` | **o mesmo script, comentado.** É o arquivo que se edita |
| `ferramentas/embutir.py` | **a única ferramenta de publicação** |
| `ferramentas/testa_sim.py` | o portão: as 38 verificações, que **executam** o script |
| `ferramentas/sim/` | o simulador — transpila o GPC para C e roda os cenários |
| `ferramentas/decodifica.py` | lê um `.znbk` e mostra os MODs de cada slot; `--confere` compara com um script |

```bash
cd ferramentas && python3 embutir.py
```

O `embutir.py` audita a estrutura e roda o portão de comportamento. **Se ele fechar, nada
foi publicado.** Precisa de `python3`, `gcc`, e `npm i -g jsdom playwright`.

Três regras que o projeto segue e que as auditorias impõem:

1. **O `D-Sig.gpc` publicado e o template dentro do `index.html` têm o mesmo SHA-256.** O
   app é a fonte única; o avulso é cópia.
2. **A versão nunca anda para trás.** Ela identifica a publicação, não o conteúdo.
3. **Teste que não consegue reprovar não prova nada.** Toda verificação do portão foi
   conferida contra um script deliberadamente quebrado.

O [`LEIAME.md`](LEIAME.md) é o diário de engenharia: a arquitetura, o layout de bits, as
medições, e cada decisão com o motivo e o que ela substituiu. É longo de propósito.

O [`COMPORTAMENTO.md`](COMPORTAMENTO.md) é o estudo de resposta: quantos milissegundos cada
função leva, medido função por função, e as sete regras que esses números sustentam. É o
mesmo arquivo nas duas linhas do projeto.

O [`MANUAL.md`](MANUAL.md) é o manual de funções e regras: o que cada função faz, em que
condições e em quantos milissegundos, seção por seção, na ordem em que o sinal atravessa o
motor. Também é o mesmo arquivo nas duas linhas.

## Sobre o uso

O D-Sig é um **roteador de sinais e automatizador de sequências**: ele encaminha entradas
do seu controle para saídas, com tempo e condição. Não há nele nada de assistência de
mira, leitura de memória do jogo ou interação com o servidor.

O que você faz com isso é sua responsabilidade. Muitos jogos online proíbem entrada
automatizada nos termos de uso, e a punição é entre você e eles.

## A mascote

É uma **vespa-marinha**, uma água-viva em forma de cubo. Os tentáculos saem dos quatro
cantos — os quatro destinos de um MOD e os quatro domínios —, ela não tem cérebro central
(são quatro centros nervosos, cada um decidindo por si, como os MODs) e o toque dela é uma
descarga, o raio do logo. O ícone do app continua sendo o D; ela aparece onde há espaço.

## Licença

**[CC BY-NC 4.0](LICENSE)** — Creative Commons Atribuição-NãoComercial 4.0 Internacional.

| | |
|---|---|
| **Pode** | usar, copiar, adaptar e redistribuir o script, o app e as ferramentas |
| **Desde que** | dê o crédito ao D-Sig e indique o que mudou |
| **Não pode** | vender o script, o app ou uma versão modificada deles, nem usá-los com fins comerciais |

O texto legal completo está no arquivo [`LICENSE`](LICENSE).
