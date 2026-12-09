# D-Sig — diário de engenharia

Este arquivo é para **quem vai mexer no código**: a arquitetura, o layout de
bits, as medições feitas no aparelho, e cada decisão com o motivo e o que ela
substituiu. É longo de propósito — e é o lugar onde o *porquê* mora.

Quem só quer usar o D-Sig deve ler o [`README.md`](README.md).

### O repositório

```
index.html          o app. Contém o D-Sig embutido como template
D-Sig.gpc           o script avulso, sem comentários, pronto para o Zen Studio
manifest.json       \
sw.js                >  o que o GitHub Pages precisa servir, junto do index.html
icone-*.png         /
README.md           a porta de entrada
LEIAME.md           este arquivo
COMPORTAMENTO.md    o estudo de resposta medida, e as sete regras que saem dele
MANUAL.md           o manual de funções e regras, seção por seção, na ordem do sinal
ferramentas/        nada disto vai ao ar; é a bancada
  sim/              o simulador (11 arquivos)
  oled/             a arte do OLED
```

### A bancada

| arquivo | o que faz |
|---|---|
| `ferramentas/D-Sig.fonte.gpc` | **o mesmo script, comentado. É o único arquivo que se edita à mão** |
| `ferramentas/embutir.py` | **a única ferramenta de publicação.** Limpa, publica, embute, propaga a versão e recusa entregar algo errado |
| `ferramentas/limpar.py` | o removedor de comentários e a lista das 11 âncoras que o app usa |
| `ferramentas/testa_sim.py` | o portão de comportamento: 38 verificações que **executam** o script |
| `ferramentas/gera_molde.py` | **gera o molde sintético do portão** e declara os 34 itens de cobertura que ele tem de sustentar |
| `ferramentas/testa_tabelas.py` | confere tabela por tabela entre o app e o script, por valor; confere tambem que os **rotulos** dizem as mesmas palavras nos dois lados, e mede se cada um cabe nos 128px do OLED |
| `ferramentas/medir.py` | **o banco de medição.** Não é teste e não reprova nada: diz em quantos milissegundos cada função responde. Nove baterias; `python3 medir.py` roda todas. O que ele mediu está em [`COMPORTAMENTO.md`](../COMPORTAMENTO.md) |
| `ferramentas/casos.js` | monta a configuração de uma medição chamando o `spvars()` do app, para o banco medir o par app+script e não o script sozinho |
| `ferramentas/sim/banco.c` | o instrumento do banco: recebe configuração e roteiro de entrada, devolve cada transição de saída com a hora. Conta também as chamadas de função por quadro |
| `ferramentas/testa_a11y.js` | nome acessível e alvo de toque, no Chromium de verdade |
| `ferramentas/testa_dom.js` | o nome dos domínios, pelas duas vias do app |
| `ferramentas/verificar_gpc.py` | o verificador estrutural: `else` órfão, bloco mal aninhado e chamada para função que não existe — o que a contagem de chaves não pega e só o Zen Studio acusava. Roda no portão, sobre o avulso e o gerado |
| `ferramentas/decodifica.py` | lê um backup `.znbk` do Zen Studio e mostra os MODs de cada slot. `--confere script.gpc` diz qual slot guarda exatamente o `Config_Inicial` daquele script |
| `ferramentas/testa_copia.js` | copiar e colar um MOD: a cópia é independente, o ZETA acompanha o MOD e não o número, e a lista não ganha buraco |
| `ferramentas/testa_importa.js` | o lado app da verificação do importador: gera MODs pelo `spvars()` e importa o `.znbk` que o portão monta |
| `ferramentas/tira_foto.js` | renderiza o app e fotografa uma seção, para revisão visual |
| `ferramentas/publicado.json` | o SHA-256 da última publicação. É com ele que o `embutir.py` recusa republicar conteúdo novo sob a mesma versão |
| `ferramentas/oled/padrao.py` | **a fonte única da arte do OLED.** Dele saem os PNGs de revisão, o `timbre.png` e o código das telas |
| `ferramentas/oled/png2gpc.py` | PNG de 1 bit → `const image` do GPC, no formato que o compilador exige |
| `ferramentas/sim/` | **o simulador.** Oito arquivos: `gpc2c.py` (transpilador GPC→C), `gpcrt.h` (runtime das primitivas) e os seis cenários em C — `harness`, `fuzz`, `tri`, `zeta`, `mig`, `beta` |
| `ferramentas/diag.py` | **o unico instrumento que sai do simulador.** Monta duas builds descartaveis que medem o tempo da volta no aparelho pelo `get_rtime()`, porque o `sim/gpcrt.h` o define como a constante 10 e a saturacao e estruturalmente inacessivel ali. A de diagnostico poe o tempo e o maior ja visto em RX e RY, que o PLOT do Device Monitor grafa; a de **controle** poe um laco de desperdicio em rampa, e existe porque leitura que nao pode subir nao prova nada. `python3 ferramentas/diag.py <entrada.gpc> <saida.gpc> [controle]` |
| `ferramentas/empacotar.py` | monta o repositório no layout público **e roda o `embutir.py` de dentro da cópia**, reprovando se ele não publicar o mesmo SHA-256. Roda tanto da bancada de desenvolvimento quanto de um clone: `python3 ferramentas/empacotar.py [destino]`. Recusa destino cujo apagamento levaria o projeto junto (`.`, `..`, `ferramentas`) |

A cadeia da arte é reproduzível a partir do repositório: `python3 oled/padrao.py`
grava o `timbre.png`, e o `oled/png2gpc.py` devolve deste os mesmos 319 bytes
que estão no `const image DS_TIMBRE` do publicado.

O portão precisa de `python3`, `gcc` e `npm i -g jsdom playwright`. Faltando o
playwright, a verificação de acessibilidade **reprova em voz alta** em vez de
pular em silêncio — teste que pula sem avisar é lido como teste que passou, e foi
exatamente assim que o simulador ficou três versões dormindo sem ninguém notar.

> **D-Sig é o nome final do projeto.** A 1.0 é a v7o reestruturada e
> auditada — mesmo comportamento, verificado saída por saída no
> simulador. Nenhuma referência ao nome anterior ficou no script nem no
> app. Vindo de uma versão anterior, leia *Atualizando de uma versão
> anterior* antes de publicar.

---

## Fonte de verdade

Três arquivos, e a ordem entre eles é fixa:

```
D-Sig.fonte.gpc  ->  D-Sig.gpc  ->  template dentro do index.html
  (comentado)        (limpo)        (limpo, byte a byte igual ao .gpc)
```

**Só se edita o `D-Sig.fonte.gpc`.** Os outros dois são gerados, e quem
os gera é o `embutir.py` — uma chamada, `python3 embutir.py`. Ele falha
em vez de entregar algo errado se:

- as linhas de código do limpo não forem iguais, uma a uma, às do
  comentado;
- sobrar qualquer comentário no que vai ser publicado;
- faltar uma das 11 âncoras de texto que o app usa para injetar a
  configuração;
- o `.gpc` e o template embutido não tiverem o mesmo SHA-256.

Editar o `D-Sig.gpc` direto é trabalho perdido: a próxima chamada do
`embutir.py` o sobrescreve.

### Por que comentado e limpo

Comentário em GPC **não custa byte nenhum no Zen** — o compilador os
descarta, e o binário tem o mesmo tamanho com ou sem eles. O que eles
custam é **peso de download do app**, porque o template viaja dentro do
`index.html`: com comentários são 361 KB, sem eles 182 KB. Daí a divisão
clássica entre fonte e publicado.

Os scripts que o app **gera** também saem limpos, pela mesma regra
(`limparGpc`, gêmea do `limpar.py`). Faz sentido: depois de gravado no
Cronus o script não pode mais ser extraído nem aberto no ZenStudio,
então comentário ali não serve a ninguém.

Qualquer outro arquivo com o app dentro — `sig_router_app.html` ou
nomes parecidos — é cópia antiga e deve ser apagado. Foi ter duas
cópias circulando que gerou um script com `FA_Cfg_01`, variável que
não existe desde a v5.

---

## Usar o app

Abra `https://cdanv.github.io/D-Sig/` no navegador.

No Chrome do Android, menu **⋮ → Instalar app**. No computador, o
botão **Instalar** aparece na barra de endereço. No iPhone,
**Compartilhar → Adicionar à Tela de Início**.

Instalado, abre em janela própria e funciona offline.

### Os dados

Ficam no navegador que abriu o app, **por aparelho**. Celular e
computador têm catálogos separados.

**Exportar é o seu único backup completo**: o Cronus não devolve o script
depois de gravado. Use **Exportar / importar** de vez em quando, e
para levar o catálogo de um aparelho para outro.

**O que você ajustou no aparelho volta pelo backup do Zen Studio.** Na mesma
tela, **Importar backup do Cronus (.znbk)** cria um jogo novo para cada slot
com MODs do D-Sig, lidos da EEPROM daquele slot, na ordem em que o OLED os
mostra. Não vêm junto, porque não estão na EEPROM: nome dos domínios, cores,
anotações, ZETA, GAMA BLOK e FINALIZA. Um slot cujo script ainda não rodou no
aparelho tem as 64 SPVARs zeradas e é pulado, com o motivo.

---

## Atualizando de uma versão anterior

O repositório passou de `sigrouter` para `D-Sig`, então o endereço mudou:
o app agora vive em `https://cdanv.github.io/D-Sig/`. Duas consequências,
e as duas pedem a mesma coisa — **exportar antes**:

- O app instalado aponta para o endereço antigo. O GitHub redireciona o
  endereço de um repositório renomeado, mas o service worker antigo
  continua servindo a versão que ele guardou, do cache, mesmo online.
  Instalar de novo a partir do endereço novo é o caminho limpo.
- A biblioteca é guardada no navegador sob uma chave, e a chave mudou de
  nome junto com o projeto. Não há leitura da chave antiga — foi uma
  escolha, para que nenhuma referência ao nome anterior ficasse no
  código.

**A ordem, em cada aparelho:**

1. Abra o app **antigo**, ainda instalado: **Exportar / importar →
   Exportar**. Guarde o arquivo (WhatsApp para si mesmo serve).
2. Desinstale o app antigo.
3. Abra `https://cdanv.github.io/D-Sig/` e instale. A biblioteca aparece
   **vazia** — é esperado.
4. **Exportar / importar → Importar** o arquivo do passo 1.

Rede de segurança: o navegador guarda os dados por **domínio**, não por
pasta, e o domínio não mudou. Se o arquivo do passo 1 se perder, os dados
antigos ainda estão ali sob a chave `sigrouter` — recuperáveis pelo
console do navegador com
`localStorage.setItem('dsig', localStorage.getItem('sigrouter'))`.

**A EEPROM do Zen é preservada.** O layout de bits não mudou (segue em
**5**), então os MODs já gravados continuam valendo, e o selo da
configuração também não muda de lugar. Nada a regravar.

**O cache do app se limpa sozinho** dentro do endereço novo: o
`activate` do service worker apaga todo cache cujo nome seja diferente
do atual, na primeira abertura.

---

## Gravar no Cronus

1. Configure o jogo no app.
2. **Gerar código → Baixar o D-Sig completo (.gpc)**.
3. Abra no ZenStudio, compile e grave num slot.

O script traz um selo. Ao ligar, se o selo do código diferir do
gravado, a configuração é aplicada e o selo registrado. Nos boots
seguintes nada é sobrescrito — então o que você editar pelo OLED e
salvar continua valendo. Gerar configuração nova muda o selo, e ela
volta a ser aplicada.

O Cronus tem 8 slots, mas o limite é de **memória**: 256 KB de
bytecode, e cada D-Sig compila entre 52.032 e 53.216 bytes conforme
os MODs. Cabem **4** com folga (os quatro gravados em 10/11 somam
209.584 bytes). Um 5º só cabe se os cinco somarem até 262.144 bytes —
com os jogos de hoje, o Cities Skylines caberia e o Mad Max não. A
biblioteca do app é ilimitada.

---

## Como a memória é usada

Cada MOD ocupa **3 SPVARs** de 32 bits — 96 bits, todos em uso. Com 20
MODs isso são 60 das 64 SPVARs. As quatro restantes:

| SPVAR | conteúdo |
|---|---|
| 61 | permutação, slots 1-7 (base-21) |
| 62 | permutação, slots 8-14 (base-21) |
| 63 | permutação, slots 15-20 + nibble de guarda (bits 27-30) |
| 64 | migração (bit 0) + selo da configuração (bits 1-31) |

**Nenhuma está livre.** O teto era 21 MODs até a 1.0i; caiu para 20 na
1.0.10 porque as SPVARs 61-63 passaram a guardar a **permutação** — qual
posição original da tabela do app cada slot ocupa hoje. Sem ela o ZETA
sai errado depois de deletar ou reordenar MODs no aparelho. O preço foi
um MOD, e a conta fechou exatamente: 60 + 3 + 1 = 64.

### O `init` só lê e agenda

Nem grava, nem desenha. As duas saídas foram pagas com problema real:

| saiu do `init` | quando | quem faz agora |
|---|---|---|
| **gravar** na EEPROM | 1.0 | `Boot_Persistir`, primeira chamada do `main` |
| **desenhar** no OLED | 1.0c | `Tela_Manter`, na primeira volta do `main` |

Tirar o desenho foi de graça: o `Tela_Manter` compara `CurrentMode` com `LastMode`, e
os dois nascem **diferentes de propósito** — `0` e `-1`. A primeira volta do `main` pinta
a tela, ~10 ms depois do boot.

> **Igualar os dois apaga a tela inicial do aparelho e mais nada quebra** — regressão
> silenciosa, a única que este projeto não tolera. O `embutir.py` recusa publicar se
> `CurrentMode` e `LastMode` nascerem iguais, se o redesenho sair do `Tela_Manter`, ou se
> qualquer `set_pvar`, `print`, `line_oled`, `rect_oled` ou `image_oled` voltar ao `init`.
> O `cls_oled` é a única exceção: limpar não é desenhar, e é ele que apaga o display do
> firmware.

**Efeito colateral, e é ganho:** ligado só ao PC, onde o `main` não roda, o OLED fica
apagado. Antes mostrava a tela de identidade, desenhada pelo `init` — aparência que
sugeria "o script está rodando" quando só o `init` havia rodado. Agora **tela acesa
significa `main` rodando**, e isso é informação verdadeira.

### Gravação: nunca no `init`

A EEPROM do Cronus é frágil — a documentação a descreve como *rated for
1000's of* ciclos de leitura/gravação — e gravar nela é lento. Duas
regras, as duas nascidas de uma pane real:

1. **O `init` não grava.** Ele só lê e **agenda**. Quem grava é o
   `Boot_Persistir`, na primeira linha do `main`: uma instância (3
   SPVARs) por volta, e o selo mais a permutação no fim. As 20 levam ~200 ms.
2. **Só se grava o que mudou.** Todo `set_pvar` passa pelo `Grava_Spv`,
   que lê antes e desiste se o valor já está lá. Leitura não desgasta.

**O que isso NÃO resolve:** a pane com a mensagem **"Zen Bootloader
E3002"**. Esse código significa, na documentação do Cronus, que *o
firmware está corrompido ou ausente* — causado por gravação de firmware
interrompida, **perda de energia durante gravação**, ou arquivo corrompido.
Um script GPC não alcança a imagem do firmware; quando o bootloader
falha, o script nem chega a rodar. Se isso acontecer: botão de reset
embaixo do aparelho segurado ao conectar na porta CONSOLE/PC, depois
`firmware.modcentral.ca` no Chrome ou Edge. Falhando a gravação, a causa
usual é **alimentação USB insuficiente** — conecte também a porta PROG,
do lado direito.

O que a gravação diferida resolveu: depois de uma **limpeza de slots** a
EEPROM fica zerada, e nesse boot os dois caminhos de gravação do `init`
entravam juntos — 64 gravações seguidas no script avulso, 128 no script
do app, sem devolver o controle ao firmware. O Cronus travava piscando
vermelho e só voltava com hardreset. Do segundo boot em diante não havia
gravação nenhuma, e era por isso que o hardreset parecia "resolver".

| cenário | antes | depois |
|---|---|---|
| EEPROM zerada, avulso ou InLoco | 64 | **1** |
| EEPROM zerada, app com 20 MODs | 128 | 63, em 20 voltas |
| migração de layout antigo | 64 | **4** |
| regerar script com 1 MOD alterado | 64 | **2** |
| boot normal | 0 | 0 |
| **pico numa só passagem** | **128** | **3** |

Precisando espaçar ainda mais, o passo a dividir é o `Boot_Persistir`:
um SPVAR por volta em vez de três levaria 63 voltas (~630 ms) e exigiria
um dispatch por SPVAR.

O `Salvar_Tudo`, que gravava as 20 de uma vez, deixou de existir — era
ele que o `init` chamava nos dois pontos que causavam a pane.

## O que não é gravado na EEPROM

Quatro coisas vivem em RAM: as relações **ZETA**, o botão do **GAMA
BLOK**, o **modo FINALIZA** dos gatilhos e, desde a 1.0.23, a opção de um
gatilho **enxergar o DELTA** de outro MOD.

Se o script vier do app, eles são reaplicados a cada boot — a
configuração do app funciona como o padrão deles. Configurando só
pelo OLED, se perdem ao desligar.

O app marca esses MODs com a etiqueta **RAM**.

---

## Como o script é organizado

O `D-Sig.gpc` tem **19 seções numeradas na ordem física do arquivo**, e
o índice está no cabeçalho dele. Três regras valem para tudo:

- **`main` é um índice.** Nove chamadas, nenhuma lógica, e a ordem
  delas é funcional — a última, `Saidas_Manter`, existe para que o que
  ela escreve não possa ser sobrescrito por ninguém na mesma volta.
- **Não há combo nenhum.** Toda saída com duração é um contador em ms
  que perde `get_rtime()` (seção 18). Combo tem relógio próprio, uma
  instância só, e `combo_run` num combo em curso não reinicia nada —
  o que vira bug no dia em que o comando é repetido rápido.
- **Todo tempo é um `define` na seção 2**, com o nome do que mede.

Mexendo no script: seção nova entra no índice do cabeçalho, e o número
segue a ordem física.

---

## A arte do OLED

Três telas desenhadas, e o nome delas no script diz onde vivem:

| função | quando aparece | o que mostra |
|---|---|---|
| `Tela_Identidade` | nenhum domínio ativo | o timbre "D-Sig" + régua + nome do jogo em duas linhas |
| `Tela_Dominio(n)` | domínio 1 a 4 | quatro blocos, o ativo em **vídeo invertido**, e a derivação ativa no rodapé |
| `Tela_Status` | menu do OPTIONS | as réguas do título e da versão + o motivo do **sinal cortado** |

O motivo do sinal aparece **só onde carrega informação** — no domínio diz qual saída
está ativa, no status diz que o sinal está interrompido. Na tela de identidade seria
papel de parede, e papel de parede em 128×64 é desperdício de um espaço que não existe.

### Primitiva, não bitmap

Há **uma única imagem** no script, o timbre (`DS_TIMBRE`, 88×29, 319 bytes), e ela se
justifica sozinha: o `print` só tem fonte 0 (10px) e fonte 1 (17px), e aquele "D-Sig"
tem 30px de altura. Todo o resto é `line_oled` e `rect_oled`.

Os dois custos, **medidos no compilador** e não estimados:

| | custo |
|---|---|
| `const image` | 1 byte de binário por byte de dado |
| chamada de primitiva | ~12,3 bytes |

Daí a regra: **imagem compensa quando substitui mais de `bytes_da_imagem / 12` primitivas.**
As sete telas em bitmap davam 5.849 bytes; em primitiva dão ~742. O ganho maior está nos
domínios — quatro telas que diferem em dois detalhes viram **uma função parametrizada**
pelo `Igual(n, k)`, 252 bytes contra 3.488. Bitmap não sabe parametrizar.

### O formato do `const image`

Quem o fixou foi o compilador, não a documentação, que não menciona `image_oled` nem o
tipo `image`. A mensagem **GPC5116** diz que o número de valores é
`2 + ceil(larg * alt / 8)` — ou seja **fluxo contínuo de bits**, MSB primeiro, sem
enchimento no fim da linha.

Toda largura de imagem é **múltipla de 8**, de propósito: aí o empacotamento por linha e
o contínuo produzem os mesmos bytes, e a ordem dos bits no cruzamento de linha deixa de
ser uma pergunta. Custa no máximo 7 colunas de preto e compra a garantia.

### A faixa de texto é proibida, e a conferência é do `embutir.py`

`print(x, y, tam, 1, ...)` pinta fundo preto próprio: **apaga o que estiver embaixo**.
Desenhar ali não é só desperdício, é invisível — ninguém descobre o erro olhando a tela.

O `embutir.py` extrai as faixas **do próprio publicado**, lendo as chamadas de `print`
das funções de tela, e recusa publicar se qualquer `line_oled`, `rect_oled` ou
`image_oled` cair dentro de uma. Para as strings que o app substitui (nome do jogo,
nomes de domínio) a faixa vai até a margem, porque o conteúdo é desconhecido na hora de
publicar; para as fixas no script, é o tamanho real do texto.

> Esta checagem nasceu de uma falha: existia uma conferência com a mesma finalidade, e
> ela **aprovou 343 pixels** de desenho que o `print` ia apagar. As faixas que a
> alimentavam estavam num dicionário digitado à mão — duas faixas, onde o script
> imprimia quatro linhas. Conferência vale o que vale o dado que a alimenta.

### O nome do jogo tem duas linhas

Eram quatro até a 1.0b, e as duas últimas estavam **mortas por construção**: o app corta
o nome em 20 caracteres (`slice(0,10)` e `slice(10,20)`) e sempre gravava `""` nelas.
Reservavam `y 35..59` da tela inicial para não mostrar nada — e é nesse espaço que o nome
mora agora, com o timbre em cima. Foram **duas âncoras a menos** na lista do `limpar.py`.

---

## O relógio do firmware — medido, e RESOLVIDO

**Os tempos estão corretos.** Com o `VM SPEED` em 10 ms, uma duração configurada em
150 ms sai em **149,8 ms** e uma pausa de 50 ms sai em **50,1 ms**.

### O que parecia errado

Em 27/09 as medidas davam **1,63× mais longo que o configurado**, de forma consistente:
16 medidas, fator médio 1,630, desvio padrão 0,030. A conclusão registrada aqui era que
o `get_rtime()` mentia, reportando os 10 ms nominais enquanto a volta durava 16,3 ms.

**Estava errada** — ou melhor, estava certa sobre aquela sessão e errada sobre o script.

### Como se descobriu

Repetindo a medição em 01/10 com o `VM SPEED` em 10 ms e em 40 ms, e medindo a **largura
da rampa** do traço, que é um intervalo de amostragem (o PLOT liga dois pontos com reta,
e o botão é binário — a subida de 0 a 100 ocupa exatamente uma amostra):

| | rampa | amostras/s | ms por volta | pulso (150 ms) | pausa (50 ms) |
|---|---|---|---|---|---|
| captura de 27/09 | 22 px | 67 | **14,9** | 242,9 ms | 81,7 ms |
| 01/10, VM SPEED 10 ms | 12,2 px | 102 | **9,8** | **149,8 ms** | **50,1 ms** |
| 01/10, VM SPEED 40 ms | 43,6 px | 28,6 | **34,9** | 159,9 ms | 79,4 ms |

Na captura antiga o pulso mede **15,06 voltas** e a pausa **5,06** — exatamente as 15 e 5
voltas que 150 e 50 ms pedem a 10 ms. **O script sempre contou certo.** O que variou foi
a duração da volta: 16,1 ms naquela sessão, 10,0 ms depois.

Com 40 ms o pulso sai em 160 ms e a pausa em 80 — que são **4 e 2 voltas de 40 ms**. É
quantização, não erro: 150 ms só é alcançado na 4ª volta. E a razão dos períodos,
240 ÷ 200 = 1,20, bate com a previsão da quantização, 1,20.

### O que isso impediu

A alternativa em cima da mesa era **compensar as tabelas `TLAT` e `TPASSO`** dividindo-as
por 1,63. Com a VM a 10 ms isso produziria tempos 63% **curtos**. A medição serviu para
impedir uma mudança, não para autorizar uma.

### O que fica em aberto

**Por que a VM rodou a 16,1 ms naquela sessão.** Não se sabe, e não é reproduzível. O
script não mede a própria velocidade — foi a razão declarada para remover o painel de
diagnóstico da 1.0d, e continua valendo: medindo-se por dentro, ele não detecta um
`get_rtime()` mentiroso.

**O sintoma, e como conferir:** se um dia os tempos saírem longos, a primeira coisa a
olhar é a **largura da rampa no PLOT**, não o script. Rampa larga = volta longa.

### Um erro de método que vale registrar

O primeiro teste proposto era ler o **FPS do PLOT** com o `VM SPEED` em 40 ms, esperando
que caísse de 62 para 25. Caiu — e **não provou nada**: 62 também é, aproximadamente, a
taxa de atualização da tela do navegador, então as duas hipóteses previam 25. O que
separou foi a rampa, que mostrou 102 amostras/s a 10 ms — número que a hipótese "o PLOT
trava em 62" não produz.

*Teste que confirma as duas hipóteses não é teste.*

---

## PASSIVO engole os botões do GAMA

O `Suprime_Gatilhos()` zera **todos** os botões de GAMA de um MOD passivo — BLOK, 2CLK,
TOGGLE, HOLD e AFTER —, inclusive os marcados como **FINALIZA**, que só desligam. É a
supressão da ENTRADA, e ela vale para o botão, não para o MOD: o MOD responde
normalmente; o que não chega ao jogo é o botão.

A saída do DELTA sobrevive: o `Aplicar_Acc()` roda **por último** no `Run_Pipeline()`,
depois de toda supressão. Então um MOD pode escrever num botão que outro MOD passivo
suprime, e a escrita vale.

> Isto foi relatado como bug — *"no Mad Max o TRIANGLE não funciona"*. O `MOD_07`
> estava em PASSIVO com o TRIANGLE no AFTER. O comportamento estava certo; faltava a
> tela dizer. Desde a 1.0f o app mostra a observação, com o nome dos botões e dos
> domínios afetados.

---

## O ZETA e a permutação

Até a 1.0i, deletar ou reordenar um MOD **no aparelho** acertava as relações ZETA em RAM
e as perdia no desligamento seguinte. Medido no simulador: deletar o MOD_05 do Mad Max
deixava **12 de 14 slots com ZETA errado** depois de religar, cada slot herdando a fiação
do seu antecessor.

### A causa

O `Config_Zeta()` é gerado pelo app com a numeração **fixa** dos MODs e roda a **cada
boot**:

```gpc
DS_F1_EXCL_07=8; DS_F1_ASSOC_07=0; DS_F1_BLOQ_07=0;
```

Enquanto só o app edita a lista, isso funciona. No instante em que o aparelho também pode
deletar ou reordenar, reaplicar por posição está **errado por construção** — não é um
descuido, é uma premissa que deixou de valer. O boot carimbava a fiação antiga sobre a
lista já deslocada.

As máscaras ZETA não cabem na EEPROM: são 3 × 20 bits por MOD, e as três palavras de cada
MOD já estão com os 96 bits ocupados. Por isso elas sempre foram reaplicadas a cada boot.

### O conserto

Três palavras guardam **qual posição original cada slot ocupa hoje** (dígito 0 = MOD
criado no aparelho, que não existe na tabela do app), e o app passou a declarar de quem é
a relação em vez de escrever no slot:

```gpc
Zeta_Limpar();              // original deletado tem de deixar o slot limpo
Zeta_Um(7, 8, 0, 0);        // "o original 7 tinha estas relações"
Zeta_Fin(7, 10);
```

O script resolve o destino com `Perm_Onde(7)` e remapeia os bits da máscara pela mesma
conta. **Cada original é escrito uma vez, no lugar certo, direto da constante do app** —
nada é lido de volta, nada se atropela. Permutar as máscaras depois exigiria rascunho, e
não há vetor para rascunho nesta linguagem.

### Base-21, e por quê

5 bits por dígito dariam 6 dígitos por palavra — 18 em três palavras, faltariam dois.
Base-21 dá **7 por palavra**, porque 21⁷ = 1.801.088.541 ainda cabe em 31 bits. E 21
valores são exatamente o necessário: 20 posições mais o zero. Base-22 estouraria com 7
dígitos.

O bit 31 fica **fora**: ligado, a palavra vira negativa e a divisão com sinal desmonta a
base-21 errado. O nibble de guarda mora nos bits 27-30 da palavra 63, que só usa 27.

### A migração é determinística

O selo é `hash(JSON.stringify(j.mods) + j.nome)`, e `j.mods` passou de 21 para 20
entradas — então o selo **muda para todos os jogos**, obrigatoriamente, e o
`Config_Inicial()` escreve a permutação identidade no primeiro boot.

O nibble de guarda é a segunda linha: protege o jogo de selo 0 (o InLoco) e o caso de
voltar a uma versão de letra e subir a 1.0.10 de novo, quando as SPVARs 61-63 chegam com
configuração do antigo MOD 21. Testado nos três estados — zeradas, com configuração de
MOD e com lixo: nos três a identidade entra.

### Três armadilhas evitadas de propósito

1. **Contador de laço compartilhado.** A linguagem não tem variável local, então todo
   contador é global. `Perm_Mapear` roda um `while` e chama `Perm_Onde`, que roda outro,
   que chama `Perm_Carga`. Três níveis, três conjuntos de auxiliares distintos. Um nome
   repetido ali é um laço que nunca termina.
2. **Escrita no `init`.** O `Perm_Carregar()` não grava: quando a permutação é inválida
   ele conserta a RAM e **agenda**, e quem grava é o `Boot_Persistir`, no `main` — o mesmo
   caminho que a configuração do app já usava.
3. **Função órfã no script GERADO.** As chamadas-âncora estavam no `Config_Zeta` do
   template, mas o app substitui essa função **inteira** — elas sumiam em todo script
   gerado, e a auditoria só olhava o avulso. Quatro Builds deram 1, 1, 0 e 5 avisos
   GPC3005. Agora o **app** emite as âncoras, e o portão tem um molde de jogo **sem
   nenhum MOD** — porque o Mad Max usa ZETA, FIN e BLOK ao mesmo tempo e por isso nunca
   produz órfã. *Molde que não consegue reprovar não prova nada.*

---

## Apagar um MOD: app e script com a mesma semântica

Até a 1.0e o app fazia `j.mods[md] = modVazio()` — zerava o slot e ficava na tela. O
script sempre fez outra coisa (`Ajustar_Refs`, `Compactar_Lista`, `Zerar_Posicao`), e a
diferença foi **medida, não suposta**:

| | app até a 1.0e | script, e app desde a 1.0f |
|---|---|---|
| a lista | deixava **buraco** | **compacta**: o MOD_11 vira MOD_10 |
| as relações ZETA | mantinha os índices velhos | tira o apagado e **desce os de cima** |
| a tela | ficava no editor, agora em branco | **volta para o jogo** |

O buraco tinha consequência: gerando o script depois de apagar o MOD_10, os slots usados
saíam `1..9, 11..17`. O `Count_Instances` conta 16, o `Print_Inst_Row` desenha as linhas
1 a 16, a linha do slot vazio sai em branco e **o último MOD roda mas fica fora da
lista** — inalcançável para editar ou apagar pelo OLED.

E a tela que não mudava era o que fazia parecer que nada havia acontecido. Funcionava, e
parecia não funcionar — foi assim que chegou como *"a função de deletar não está
respondendo"*.

---

## O timbre

Até a 1.0e era a fonte bitmap de 10 px do gerador **ampliada 3×** com NEAREST: cada pixel
virava um quadrado de 3×3, então toda curva ganhava degrau de 3 px e todo traço tinha 3 px
de espessura por acidente. **Ampliar não é desenhar** — a letra de 10 px foi projetada
para 10 px.

Desde a 1.0f é **DejaVu Sans Bold rasterizada em 30 px** e limiarizada em 128. A escada
que sobra é a que o desenhista da fonte previu para este corpo. Custa **319 bytes contra
300** — 19 bytes.

> Antes disso eu tentei desenhar as letras à mão, pixel por pixel, com espessura constante
> e cantos chanfrados. Ficou **pior** que o original: o S virou um 5 e o g não fechou a
> tigela. Desenhar tipo é trabalho de quem desenha tipo; usar uma fonte feita não é a
> saída preguiçosa, é a correta.

---

## Versionamento e publicação

A versão vive em **um lugar só**, no `D-Sig.fonte.gpc`:

```gpc
const string DS_VERSAO    = "D-Sig 1.0.10";
```

São três números: `maior.menor.publicação`. O último muda em **toda**
publicação. Dessa string saem, automaticamente:

- o que aparece no **OLED**, no menu de status (OPTIONS);
- o título e a tela de Informações do **app**, que lê a string do próprio
  template embutido;
- o nome do cache do service worker (`dsig-1.0.10`).

Assim os três nunca discordam. Se o OLED diz `1.0.10` e o app diz
`1.0.11`, o Cronus está com uma versão anterior gravada — e a resposta é
olhar a tela, não abrir arquivo.

### De letra para número

As publicações 1.0a até 1.0i usavam letra. O problema não era estética:
com letra, a regra "nunca anda para trás" **não era verificável** — o
`embutir.py` só conseguia pegar *"mesma letra, conteúdo diferente"*. A
regra estava escrita aqui como se valesse, e era intenção, não auditoria.

Com número a comparação é aritmética, e o `embutir.py` **exige** que a
nova seja estritamente maior. A sequência fecha: `a`…`i` são 1 a 9, e a
seguinte é a 10. O formato de letra ainda é lido para comparar com o
histórico, e recusado para publicar.

| `DS_VERSAO` | decisão |
|---|---|
| `D-Sig 1.0i` | recusa — formato aposentado, sugere `1.0.10` |
| `D-Sig 1.0.8` | recusa — anterior ao publicado |
| `D-Sig 1.0.9` com conteúdo novo | recusa — mesma versão, conteúdo diferente |
| `D-Sig 1.0.9` com conteúdo idêntico | aceita — republicação sem mudança |
| `D-Sig 1.0.10` | aceita → cache `dsig-1.0.10` |

### A versão nunca anda para trás

A **1.0e era idêntica à 1.0c**: a 1.0d acrescentou um painel de diagnóstico ao menu de
status e ele foi removido. Mesmo assim a versão avançou, em vez de a 1.0c ser
republicada — e a razão é a função dela.

**A versão não identifica o conteúdo. Identifica a publicação.**

Republicar a 1.0c faria um Cronus com a 1.0d gravada mostrar `1.0d` no OLED enquanto o
app mostra `1.0c` — versão **maior** no aparelho que no app. E este documento diz que
versão maior no aparelho significa *app desatualizado*, que seria o contrário do que
aconteceu. O selo passaria a mentir exatamente na pergunta que ele existe para
responder: **qual build está gravada neste Cronus?**

Reverter conteúdo é normal. Reverter a versão quebra o único instrumento que responde
essa pergunta sem abrir arquivo.

O mesmo aconteceu entre a 1.0g e a 1.0h: a 1.0g foi a poda de 21 para 20 MODs, publicada
sozinha para ser verificada isolada, e a 1.0h trouxe a permutação. Duas publicações para
uma entrega — o preço de fazer em duas etapas, e valeu: se o portão tivesse reprovado
depois da segunda, saber-se-ia na hora se o defeito estava na poda ou na lógica nova.

**Publicar:**

1. Mexa no `D-Sig.fonte.gpc` — nunca no `D-Sig.gpc`.
2. **Incremente o último número** em `DS_VERSAO`.
3. Rode `python3 embutir.py`.

O passo 3 limpa, embute, propaga a versão para o `sw.js` e **recusa
publicar** se o conteúdo mudou e a versão não — ele guarda o SHA-256 da
última publicação em `publicado.json` e compara. Mudança só de
comentário não conta, porque não altera o publicado.

---

## Versões

O **script**, o **layout de bits** e o **cache do app** têm numeração
separada.

A versão corrente do script está no [`README.md`](README.md), que é de onde o portão a
lê — repeti-la aqui criava uma segunda fonte de verdade, e ela ficou parada na 1.0.27
enquanto o script seguiu. O `LAYOUT_VER` está em **6** desde que as
SPVARs 61-63 deixaram de guardar o MOD 21 e passaram a guardar a
permutação. Incremente o `LAYOUT_VER` apenas quando um campo mudar de
posição ou tamanho — e, ao fazer isso, atualize o app junto. App e
script divergindo em silêncio é o único jeito deste sistema falhar sem
dar sinal.

### 1.0.10 — validada em hardware (06/10/2026)

Compilada nos quatro scripts com **0 erros e 0 avisos**, e aprovada no
Cronus: deletar e reordenar MODs no aparelho sobrevivem ao
desligamento, que era o último defeito conhecido.

| | binário | % do limite |
|---|---|---|
| InLoco | 52.032 | 79,42% |
| Cities Skylines | 52.336 | 79,88% |
| Football-FIFA-eFoot | 52.400 | 79,98% |
| Mad Max | 52.656 | 80,37% |

`Variable slots` 481/1024 (47,16%) e `peak stack` 512/1024 (50,00%) em
todos — são as globais, que não dependem do jogo.

### 1.0.11 — o nome dos domínios (06/10/2026)

Os quatro domínios eram `D1`..`D4` no OLED, e nada mais. Quem usa dois ou três
contextos no mesmo jogo não lembra qual é qual — "a pé" e "no veículo" não cabem
num rótulo que diz `D2`.

O app ganhou um campo de nome por domínio, de **9 caracteres** (o que cabe na
linha do OLED ao lado do rótulo), saneado igual ao nome do jogo: sem `"`, sem `\`
e sem `//`, que quebrariam a `const string` gerada.

O que isto revelou, e é o motivo de a mudança valer o parágrafo: o gerador tem
**duas vias** — o `scriptCompleto()`, do botão de baixar, e o `codigo()`, do
"colar à mão". A segunda ainda emitia `GAME_NAME_3` e `GAME_NAME_4`, que **não
existem no script desde a 1.0b**, e emitia os `MODE_S` como `"D1".."D4"`,
divergindo da primeira. Quem seguisse a instrução colava duas linhas sem destino.
Duas vias para o mesmo dado é defeito esperando a hora; o portão passou a conferir
as duas (`testa_dom.js`).

### 1.0.12 — a auditoria (06/10/2026)

Uma varredura do app e do script inteiros, antes de ir a público. Oito defeitos,
três deles com consequência real:

1. **`THR_OUT = 100` gravava uma janela diferente da escolhida.** O empacotamento
   é `a*R+b`, e o operando limitado pelo rádix é o **b**. Com `THR_IN = 5` e
   `THR_OUT = 100`, `5*20+20 = 120` transbordava o campo e o aparelho lia
   `THR_IN = 30, THR_OUT = OFF`. O app mostrava uma coisa e o Cronus fazia outra —
   a forma de falha mais cara que este projeto tem.
2. **A seta de descer no MOD_20 corrompia a biblioteca.** `trocaMod(19,20)`
   lançava exceção no meio da troca e deixava `mods.length = 21` com
   `mods[19] = undefined`.
3. **O importador do backup não passava por nenhuma das sete normalizações** que
   o carregamento normal aplica. Um JSON de uma versão anterior entrava cru.

Cada um foi **reproduzido antes de consertar** — rodando o código, não lendo —
e reprovado de novo depois do conserto.

Entrou também o que a auditoria achou de acessibilidade, que num app usado no
celular com o controle na outra mão não é conformidade e sim configuração errada
gravada no Cronus: o botão de voltar e as setas de reordenar tinham ~29x33 px
contra os 44 px da diretriz; o `<select>` da cor do LED e o `<textarea>` do backup
não tinham nome acessível nenhum; e as cores de domínio na lista de jogos eram o
**único** canal da informação — invisíveis a leitor de tela e indistinguíveis em
várias formas de daltonismo.

Duas coisas que a auditoria ensinou sobre os próprios testes:

- **O molde que não consegue reprovar não prova nada.** A verificação de função
  órfã passava num script sabotado, porque o jogo do molde (Mad Max) é justamente
  o que usa todos os recursos. Precisou de um molde de **jogo vazio** para
  conseguir reprovar.
- **O nome acessível é calculado na árvore de acessibilidade, não no texto-fonte.**
  Meu verificador aceitava o `textContent` de um `<select>` como nome — e o
  `textContent` de um `<select>` são as suas *opções*. Tirar o `aria-label` da cor
  do LED passava. Só a sabotagem mostrou.

O portão foi de 12 para **15 verificações** — e para 16 com a verificação de que o README não contradiz o código, que entrou junto da documentação pública.

### O molde do portão virou sintético (06/10/2026)

O molde era o **Mad Max**, tirado da biblioteca do Daniel. Funcionava, e indo a público
trazia dois problemas. O menor é que configuração de jogo dele não é projeto — e o GitHub
Pages serve tudo o que está no repositório como arquivo publicamente legível.

O maior é que **ninguém sabia por que cada MOD daquele estava ali**. Molde herdado de um
jogo real cobre o que aquele jogo precisava, não o que o portão precisa verificar. A
cobertura era coincidência — e coincidência não se mantém: bastava o Daniel reconfigurar
o Mad Max para o portão passar a verificar outra coisa, sem avisar.

O `gera_molde.py` troca o dado achado por um dado **projetado**. Cada um dos 20 MODs tem
escrito ao lado o motivo de existir, e no fim o script **conta a cobertura** — 34 itens —
e reprova se perder um. As quatro sabotagens que fiz nele (alterar o TURBO medido, tirar o
BLOK, tirar o PASSIVO, zerar TURBO_MODO e CICLOS) reprovaram todas, nomeando o item.

O MOD_11 é declarado **intocável**: `tmp=[4,4,4,5]`, `lat=5`, 2CLK no CROSS. É o único
número do projeto medido no PLOT do Device Monitor com o Cronus na mão (149,8/50,1 ms
contra 150/50 configurados). Mexer nele cega a única ponte entre o simulador e o aparelho.

**Três defeitos que a troca de molde revelou**, e é por isso que ela valeu:

1. **O `testa_a11y.js` procurava o jogo por nome** — `findIndex(x => x.nome === 'Mad Max')`
   — e o MOD por índice fixo (`md = 6`). Trocar o molde o derrubou com
   `Cannot read properties of undefined`. Teste que depende do **nome do dado** não testa
   o app, testa o dado. Agora pega o primeiro jogo e, dentro dele, o MOD com mais campos
   de GAMA preenchidos, e reprova se o melhor tiver menos de dois.
2. **O teste de deletar aprovava vazio.** "Nenhum slot divergiu" é verdade também quando
   nenhum slot tem relação: um molde sem ZETA passava sem exercitar uma linha da
   permutação. O teste de *reordenar* já tinha essa guarda (`len(mexeu) >= 2`); o de
   deletar não, e a diferença só ficou visível ao trocar de molde. Provado com um molde
   sem nenhuma relação, que agora reprova nos dois.
3. **O tripwire do hash distinguiu certo**, e isso é notícia boa: o hash do **avulso**
   ficou inalterado e só o do **configurado** mudou. Ou seja, o script não mudou; o molde
   mudou. Era exatamente o que tinha de acontecer, e a linha de base nova foi registrada
   de propósito.

A verificação 17 fecha o círculo: o portão **regenera o molde e compara** com o
`sim_cfg.json`. Molde editado à mão mantém a aparência e perde a cobertura em silêncio —
provado tirando um `gHoldM`, mudança mínima e plausível, que reprovou.

O `sim_cfg_vazio.json` continua existindo e continua sendo necessário: **ele** é o molde
que *consegue* reprovar na verificação de função órfã. O sintético nunca reprovaria ali,
porque usa todos os recursos — e molde que não consegue reprovar não prova nada.

### 1.0.13 — o importador do backup do Cronus (10/11/2026)

O que se ajusta no aparelho agora volta para o app. **Exportar / importar →
Importar backup do Cronus (.znbk)** lê o arquivo que o Zen Studio salva e cria
um jogo por slot. **O script não mudou** — só o `DS_VERSAO`, para o cache do
app trocar e o importador chegar a quem já o tem instalado.

O formato, lido de backups reais: o `.znbk` é um ZIP. O `manifest.json` diz qual
script está em cada slot, e `slot-N/spvars.json` traz as 64 SPVARs **daquele
slot** (`index` 0 é a `SPVAR_1`). Cada slot do Cronus tem as suas; por isso um
jogo por slot, e não um por backup. O app lê o ZIP pelo diretório central e
descomprime com o `DecompressionStream` do navegador, sem biblioteca.

A prova em hardware: no backup de 10/11, as 9 SPVARs dos 3 MODs do slot do
GPs e Rally são **idênticas** ao `Config_Inicial` do script gravado, e a
SPVAR_64 guarda o mesmo `Cfg_Selo`. Os outros slots vieram **zerados** — o
script nunca chegou a rodar o `Boot_Persistir` ali. Slot zerado é pulado com o
motivo, não importado como jogo vazio.

São agora três leituras do mesmo mapa de bits: `spvars()` codifica, `deSpvars()`
decodifica no app, e o `decodifica.py` (que tinha se perdido e foi reescrito)
decodifica na bancada. A verificação 18 do portão exige que as três concordem
campo a campo, em 80 MODs que cobrem a faixa de todo campo, passando por um
`.znbk` montado pelo Python. Sabotagem: trocar a ordem do trio de botões no
`deSpvars()` reprovou nela.

Achado de passagem: o comentário do pack de THR dizia `20 x 20 = 400`. O
`THR_IN` vai até 20 (100%), então o campo vai a 419. O script sempre leu certo;
o comentário foi corrigido, e o decodificador aceita a faixa inteira.

### 1.0.14 — quantos scripts cabem no Cronus (10/11/2026)

O app dizia "o Cronus comporta 5 scripts D-Sig", e travava o 6º. Medido ao
gravar a 1.0.13: o limite não é de slots (são 8), é de **memória** — 256 KB
de bytecode, e cada D-Sig compila entre ~52.000 e ~53.200 bytes. Quatro
cabem sempre; o 5º só se os cinco forem dos menores.

O app agora conta "N de 4", aceita o 5º com um aviso de que pode não caber, e
continua recusando o 6º. Os números moram numa constante só (`ZEN_FOLGA`,
`ZEN_MAX`, `ZEN_TXT`), que a trava, o contador e a tela de Informações leem.

O script não mudou, só o `DS_VERSAO`, pela regra do `sw.js`. Os scripts
gravados como 1.0.13 se comportam igual aos da 1.0.14.

### 1.0.16 — auditoria no compilador real (10/11/2026)

Dez scripts compilados no compilador do Zen Studio: os seis jogos, o avulso e
três de teste gerados pelo app — o molde do portão, um jogo sem MOD e um
**extremo**, com os 20 MODs em todos os domínios, TURBO de 4 destinos, tudo no
máximo e relação ZETA para todos os outros. Todos com **0 erros e 0 avisos**,
481 slots de variável e pilha 512/1024. O extremo, pior caso possível, dá
53.216 bytes (81,22% do limite); o menor, o avulso, 52.032. No simulador o
extremo passou 16 × 2 milhões de voltas de fuzz e 20 deletes e 4 movimentos
de ZETA com relação em 19 slots, sem divergência após religar.

Achados, nenhum no script:

1. **O `verificar_gpc.py` contava parêntese dentro de string.** O nome do molde
   vazio, "VAZIO (molde do portao)", é partido pelo app em duas `const string`
   com um parêntese sozinho em cada, e o verificador acusava parênteses
   desbalanceados e "chamada sem definição: VAZIO". Um `/*` num nome de jogo
   apagaria código de verdade. Agora varre caractere a caractere, sabendo o que
   é string e o que é comentário. O portão não via porque a verificação 19
   rodava antes de o script vazio existir: agora roda depois, sobre o avulso, o
   gerado e o vazio — e o verificador antigo reprova nela.
2. **A tela de Informações dizia que o app é o único registro** e que nada sai
   do Cronus. Desde a 1.0.13 os MODs voltam pelo `.znbk`; o texto agora diz o
   que volta e o que não volta.
3. **A faixa de tamanho escrita na 1.0.14** (~52.300 a ~52.700 bytes) era
   estreita demais; medida, vai de 52.032 a 53.216. A conclusão — 4 cabem
   sempre, o 5º só se forem dos menores — não muda.

O que esta auditoria **não** fez: rodar os scripts de teste no aparelho. O
"Build & Run" executa no Cronus e o script grava a EEPROM no primeiro boot,
o que poderia sobrescrever a de um slot real; e os MODs só reagem a botões
apertados no controle. O comportamento em hardware segue validado pelas
medições da 1.0.10 em diante, e o script não mudou desde a 1.0.12.

### 1.0.15 — a bateria de testes (10/11/2026)

Uma bateria além do portão: o verificador estrutural em todos os scripts,
fuzz de 16 sementes × 2 milhões de voltas no avulso e nos 6 jogos, os
cenários de ZETA (deletar cada slot, trocar posições, religar) nos jogos
reais, 20 arquivos `.znbk` de ataque importados pelo **botão** do app, e a
prova ponta a ponta: backup real → jogo importado → script gerado pelo app →
as mesmas 60 SPVARs do backup. Achou quatro defeitos, nenhum no script:

1. **Um `spvars.json` corrompido abortava a importação inteira.** Agora só
   aquele slot é pulado, com o motivo.
2. **Um slot listado sem `spvars.json` sumia calado.** Agora aparece em
   "Pulados". (Os dois também no `decodifica.py`, que ainda dava traceback
   para arquivo que não é ZIP.)
3. **Sem nome no manifesto, o jogo saía "slot 0"**, contando de zero, contra
   o "slot 1" do resto do app; slot repetido no manifesto virava dois jogos.
4. **O `verificar_gpc.py` reprovava todo script** por não conhecer as nativas
   `line_oled` e `image_oled`. Fora do portão, ninguém via.

A verificação 18 passou a incluir um slot corrompido e um sem arquivo —
provado contra o app de antes da correção, que reprovou nela.

Logo depois o `verificar_gpc.py` **entrou no portão**, como verificação 19,
sobre o avulso e o script gerado pelo app. Envelheceu por estar de fora;
dentro, uma nativa nova no script reprova no dia em que entra. Sabotagem:
o verificador sem `line_oled` e `image_oled` reprovou nela, apontando as duas.

### 1.0.17 — a quebra do nome e o ícone (11/11/2026)

Daniel mostrou a tela do Cronus: `Football-F / IFA-eFoot`, `GPs e Rall / y`,
`Tomb Raide / n`. O corte era cego — `slice(0,10)` e `slice(10,20)` — e partia
palavra no meio.

**Ao medir para consertar, apareceu o defeito maior: o 10 era herança.** Até a
1.0b eram QUATRO linhas de nome; quando viraram duas, o corte de 10 ficou como
estava e ninguém releu. A fonte 0 tem 7 px por caractere e a linha começa em
x=4: cabem `(128-4)/7 = 17`, terminando em x=123 — o 18º sairia da tela. O app
usava 10, jogando fora **41% da linha** por um número herdado.

A regra nova, nesta ordem: cabe em 17 → uma linha só; senão quebra na última
separação que couber (no espaço, que não fica em nenhuma das duas; ou depois do
hífen, que fica na primeira, porque `Football-` lê melhor que `Football`); e se
a quebra bonita deixar a segunda linha maior que 17, **volta ao corte cego** —
nunca vale perder texto para ganhar elegância.

Com os seis jogos dele, quatro passaram a caber em **uma linha**. O único longo
quebra no hífen: `Football-FIFA-` / `eFoot`.

O corte estava duplicado nas duas vias do app, que é onde a divergência dos
`MODE_S` morava na 1.0.11. Agora as duas chamam o mesmo `quebraNome()`, e o
`testa_dom.js` passou a conferir o nome do jogo além dos domínios — 14
comparações, as duas vias, mais a guarda de que nenhuma linha passa de 17.

**A sabotagem achou um buraco no meu próprio teste.** Das três que fiz, a
terceira — desligar a volta ao corte cego — *passou*: nenhum caso da bateria
exercitava essa regra. Faltava um nome com separador cedo e sobra longa
(`AB CDEFGHIJKLMNOPQRSTU`). Acrescentado, a sabotagem reprovou. Teste que não
consegue reprovar não prova nada, e isso vale para o teste que acabei de
escrever.

De passagem: o campo do nome no app não tinha `maxLength`. Dava para digitar 80
caracteres e perder 46 em silêncio na geração. Campo que aceita o que não cabe
é campo que mente.

**O ícone** ganhou separação RGB de três canais no lugar dos dois (ciano e
magenta) que tinha. Três cópias do mesmo traço a 120° uma da outra, somadas
canal a canal: onde duas se cruzam nasce a secundária, onde as três se cruzam
nasce o branco. É a soma que a luz faz, não paleta escolhida à mão. O
deslocamento — 1,4% do lado — foi calibrado contra o traço: a 3% o branco
central some e o desenho vira ruído. O desenho não mudou. O gerador é o
`ferramentas/oled/icone.py`, e os três PNG saem dele.

### 1.0.18 — a auditoria externa (15/11/2026)

Uma varredura do script e do app inteiros, feita **só no simulador**. Esta versão
**não passou pelo compilador do Zen Studio nem pelo aparelho** — é a primeira desde a
1.0.10 publicada assim, e por isso o README diz que a última validada em hardware é a
1.0.17. Antes de gravar: Build, e conferir 0 erros e 0 avisos. Duas coisas são novas
para o compilador e merecem o olhar: a função `Gatilho_Btn_Um`, e o `define VA_NADA`.

Cada defeito abaixo foi **reproduzido antes de consertar** e reprovado de novo depois.
O hash de comportamento do molde **não mudou** (avulso e configurado): os quatro
consertos do script estão em ramos que o molde não exercita — o que explica também por
que o portão não os via.

**No script, quatro:**

1. **`DIRECT` sem ALFA com dois gatilhos em botões diferentes só respondia a um.** O
   `Gatilho_Btn_Val` devolvia o botão do *primeiro gatilho configurado* (2CLK, HOLD,
   TOGGLE, AFTER, nessa ordem), não o do que ligou o MOD. Com 2CLK no CROSS e TOGGLE no
   SQUARE, apertar o SQUARE ligava o MOD e, na mesma volta, a função lia o CROSS — solto —
   e o autoencerramento o desligava: 0 ms de saída. Agora vale o maior valor entre os
   gatilhos que **ligam** (os marcados como FINALIZA ficam de fora).
2. **Um órfão `DIRECT` passava a emitir 13% no lugar de 100%.** O valor do gatilho ficava
   na `Work_D`, e o `Valor_Alvo_Assoc` chamado logo depois a reescreve por dentro com o
   *número do tipo da fonte* do alvo. Quando o alvo era um `STATIC` travado com o botão já
   solto, era esse número que ia para o destino: 13 com o alvo no CROSS, 11 no R2. Num
   botão digital passa despercebido; no R2 ou num eixo é 13% de curso. O valor mora
   agora numa variável dedicada (`Gb_V`).
3. **Órfão com gatilho em FINALIZA e alvo sem ALFA nunca subia.** Mesma função do item 1:
   o único gatilho configurado era o FINALIZA, o botão dele estava solto, e o órfão
   morria na volta em que era adotado. A tela de Informações promete o contrário (*"um
   GAMA em FINALIZA consegue derrubá-lo"*), e só valia quando o alvo tinha ALFA.
4. **O modo FINALIZA e o botão do BLOK não acompanhavam o MOD ao deletar ou reordenar.**
   Os dois vivem por slot em RAM, e o `Swap_Pos`, o `Compact_Pos` e o `Zerar_Posicao`
   moviam as três máscaras ZETA e os esqueciam. Depois de deletar o MOD_05 do molde,
   **sete slots** ficavam com o FINALIZA e o BLOK do vizinho até o boot seguinte, quando o
   `Config_Zeta` os repõe pela permutação. Um MOD criado numa posição reusada herdava os
   do antigo ocupante.

De passagem: a sentinela "não há de onde herdar" do `Valor_Alvo_Assoc` era `-1`, que é um
valor possível (eixo em −10..−19 com MULT x0.1). Virou `VA_NADA = 999`, fora da faixa.

**No app, cinco:**

1. **`/*` num nome truncava o script gerado.** O `limparGpc` procurava comentário de
   bloco sem olhar as aspas. Um jogo chamado `AC/*Origins` gerava um `.gpc` de **duas
   linhas**; num nome de domínio, quatro; na anotação de um MOD, o script parava no meio
   da `Config_Inicial` — e com um `*/` numa anotação seguinte, os MODs entre as duas
   sumiam calados. O limpador virou uma varredura de quatro estados, e o saneamento dos
   nomes passou a ser uma função só (`asciiOled`).
2. **Letra acentuada ia crua para o OLED.** O `print` do Cronus só desenha ASCII. "A pé" e
   "no veículo" — os exemplos de nome de domínio deste arquivo — sairiam com dois símbolos
   no lugar da letra. Agora o acento cai e a letra fica; o campo do domínio mostra o que a
   tela vai mostrar, e o do jogo ganhou uma **prévia das duas linhas do OLED**.
   *Não confirmado no aparelho:* é o comportamento esperado de uma fonte ASCII, não uma
   medição.
3. **`THR_OUT = 100` continuava sendo gravado errado em quem já o tinha salvo.** A 1.0.12
   tirou o "100" da tela, não da biblioteca: o valor 20 seguia no MOD, a tela mostrava
   OFF, o resumo dizia "até 100" e o aparelho recebia `THR_IN + 5` sem teto. A carga
   agora o converte em OFF — e o selo desses jogos muda, de propósito.
4. **Backup com campo fora da faixa travava a tela ou gravava outra coisa.** A
   normalização completava o que faltava e não conferia o que estava presente. Um MOD sem
   `dst` derrubava o desenho — e como a importação grava antes de desenhar, o app não
   abria mais; `fonte: 40` virava L2 no Cronus sem aviso. Cada campo é conferido agora
   (`normMod`), **no lugar** e só onde está errado, para o selo dos jogos válidos não
   mudar — conferido: mesmo selo e mesmo script, byte a byte, para os dois moldes.
5. **Biblioteca ilegível era tratada como biblioteca vazia**, e a primeira edição gravava
   a lista vazia por cima. O texto original agora é guardado em `dsig_ilegivel` antes de
   qualquer gravação, e o app avisa.

**Melhorias:** backup em arquivo (`Baixar backup (.json)` e `Importar arquivo`); a
importação pergunta antes de substituir a biblioteca; alerta para `DIRECT` sem ALFA com
gatilho que só dispara ao soltar (HOLD em ATE, AFTER), que nunca produz saída; o foco do
teclado sobrevive ao redesenho da tela; o botão Copiar funciona fora de contexto seguro e
avisa quando falha; falha de gravação no navegador deixa de ser engolida; o `Atualizar`
recarrega quando o service worker novo assume, em vez de esperar 300 ms e torcer.

**No portão:** foi de 19 para **20 verificações**. A nova monta um molde próprio com as
três combinações de `DIRECT` sem ALFA e reprova no script da 1.0.17 nas três. As duas do
ZETA passaram a fotografar também o FINALIZA e o BLOK (reprovam na 1.0.17: 7 slots no
delete, 2 na troca), e a dos nomes ganhou os casos de acento, de `/*` e de anotação.

**O método que achou três dos quatro:** todos são a mesma família — variável de trabalho
global reescrita por uma chamada, ou estado por slot esquecido numa cópia. O TURBO, que é
a parte mais intrincada, bateu com um modelo independente em 160 configurações
aleatórias de 160.

### 1.0.19 — o voltar do Android e o ícone (15/11/2026)

**O script não mudou**, só o `DS_VERSAO`, pela regra do `sw.js`.

**O voltar do sistema fechava o app, de qualquer tela.** A navegação era uma variável
(`tela`) e nunca entrava no histórico do navegador: para o Android havia uma página só, e
voltar saía dela. Agora cada nível de tela é uma entrada do histórico — lista de jogos (0),
jogo / exportar / informações (1), MOD / código (2). O `render()` mantém o histórico na
profundidade da tela, e o voltar do sistema sobe um nível, igual ao `‹` do app. Na lista
de jogos continua fechando, que é o certo. Conferido no Chromium, não num Android: descer
até um MOD e voltar três vezes passa por MOD → jogo → lista; alternar entre o `‹` e o
voltar do sistema não deixa entrada sobrando.

**O desenho do ícone cresceu 22%** e foi centrado (estava 24 px à esquerda). No maskable —
o que o Android põe na tela inicial — o desenho ia a 32% do lado e foi a 45%; a tinta
chega a 29% do centro, com a zona segura em 40%, e o `icone.py` reprova se passar. O
deslocamento dos três canais cresceu **na mesma proporção** do traço: é a razão entre os
dois que faz o prisma, e crescer só o traço afinaria a franja colorida.

O gerador deixou de ler o traço do ícone publicado. O branco do ícone é a *interseção* das
três cópias, mais fina que o traço — cada geração a partir da anterior afinava o desenho,
e um aumento se aplicaria de novo a cada rodada. O traço original está agora em
`ferramentas/oled/traco.png`, recuperado do canal vermelho do ícone da 1.0.17 e conferido:
com `ESCALA = 1` ele devolve aquele ícone pixel a pixel.

### 1.0.20 — copiar e colar um MOD (15/11/2026)

**O script não mudou**, só o `DS_VERSAO`.

Pedido do Daniel: muitos MODs de um jogo são quase iguais, e refazer cada um do zero para
mudar dois campos é o tipo de trabalho que o app existe para tirar. **Copiar este MOD**
fica ao lado do Apagar, no fim da tela do MOD; **Colar MOD copiado** aparece na tela do
jogo enquanto houver algo copiado, e serve para o mesmo jogo ou para outro.

A versão ingênua — `j.mods[k] = COPIA` — tem quatro defeitos, nenhum dos quais dá erro:

1. **Cópia e original seriam o mesmo objeto.** Editar um editaria o outro. A cópia é um
   clone tirado na hora de copiar, e cada colagem é outro clone: o que se cola é o MOD
   como estava *ao copiar*, mesmo que o original tenha mudado depois.
2. **O ZETA por número aponta para o MOD errado** se alguém apagar ou reordenar entre
   copiar e colar. A cópia guarda os próprios MODs-alvo e, na colagem, pergunta em que
   posição cada um está hoje. Alvo apagado sai, e a colagem avisa.
3. **Em outro jogo o ZETA não vai.** Lá os mesmos números são outros MODs. A colagem diz
   quantas relações ficaram para trás.
4. **A lista não pode ter buraco** (ver *Apagar um MOD*). A cópia entra sempre na primeira
   vaga; com os 20 MODs usados o botão fica desligado e a tela diz por quê.

A anotação da cópia ganha "(cópia)" no fim, para as duas linhas não ficarem iguais na
lista. A cópia vive na memória do app e some ao fechá-lo.

**O teste ensinou duas coisas sobre si mesmo.** Das seis sabotagens que fiz no app, duas
*passaram*: copiar sem clonar (faltava mexer no original entre copiar e colar) e levar o
ZETA para outro jogo (o jogo de destino era vazio, e num jogo vazio nenhum alvo existe —
o número só engana onde há um MOD naquela posição). Consertado o teste, as seis reprovam.
O portão foi a **21 verificações**.

### 1.0.21 — o disparo único, os alertas e o logo novo (16/11/2026)

Saiu de uma auditoria dos cinco jogos do Daniel: os GPCs gerados pelo app conferidos
contra a biblioteca (selo, arquivo byte a byte, 1.380 campos decodificados por fora do
app) e 123 cenários no simulador. **Nenhuma divergência entre app e GPC**, e nenhum
defeito no motor; o que apareceu foram combinações em que o MOD fazia o configurado e
não o desejado. Duas viraram mudança no script, **que não passou pelo Zen Studio nem
pelo aparelho**.

**O disparo único.** É o MOD sem ALFA com TURBO de ciclos contados e gatilho que liga: o
Passe, o Pulo, o Nitro. O motor o tratava como estado que alterna, e ele é um comando.

1. **O segundo toque reinicia a sequência, em vez de cancelá-la** (decisão do Daniel).
   Medido antes: dois toques rápidos no L3 do "Mudar jogador" davam L1 por 80 ms e o R3
   nem saía. Quem cancela continua sendo o gatilho em FINALIZA, o EXCL e o fim dos ciclos.
2. **O toque vetado pelo ZETA ASSOC é descartado, e a sequência interrompida não
   retoma.** Antes o MOD ficava *armado*: o Pulo do Mad Max, tocado parado, disparava
   sozinho ao começar a andar (medido: 2,7 s depois), e o Nitro tocado sem o acelerador
   travado soltava 4 s de CROSS quando ele fosse travado. Escolhi cancelar também a
   sequência interrompida no meio: um pulo que termina sozinho depois é pior que um pulo
   perdido.

O que **não** muda: MOD com ALFA, STATIC, DIRECT e TURBO contínuo seguem alternando e
seguem armados sob ASSOC — a Corrida do Mad Max depende disso. O BLOQ segue suspendendo e
retomando, inclusive o disparo único. O hash de comportamento do molde não mudou.

**No app:** o resumo do MOD diz quando ele é disparo único e que o EXCL só vale na
subida do alvo; alerta para gatilho que fica armado (os que ainda ficam: STATIC, DIRECT e
TURBO contínuo sem ALFA com ASSOC); alerta para MOD que usa L3 ou R3, porque L1 + L3 e
R1 + R3 são os comandos de domínio (medido: L1 segurado + dois toques no L3 desliga o
domínio); e, na tela do jogo, o quadro dos **botões que não chegam ao jogo** em cada
domínio, com quem os engole e quem os reescreve pelo DELTA. Um texto corrigido: o app
dizia que o LY "não chega ao jogo" num MOD cujo destino é o próprio LY.

**O logo é outro.** A letra D como corpo do roteador: um nó de entrada, um pulso
atravessando o D por dentro e três saídas sobre o arco. O efeito das três cores é o
mesmo. A outra proposta (o D só com o pulso) ficou em `oled/traco-alternativa.png`.

O portão foi a **22 verificações**: a nova prova as três regras do disparo único e
reprova no script da 1.0.20 nas três.

**Em aberto, pedido pelo Daniel:** no Tomb Raiden ele esperava que o AFTER no R2 do
"Mirar arma" enxergasse o R2 escrito pelo DELTA do "Disparo". Não enxerga: todo gatilho
lê o botão FÍSICO. Fazer os gatilhos lerem as saídas dos outros MODs mudaria os jogos que
já existem (no FIFA o L1 do "Mudar jogador" dispararia a "Enfiada"; no Mad Max a mira se
auto-encerraria), então precisa ser uma opção por gatilho, não uma regra.

### 1.0.22 — o logo com o raio (16/11/2026)

**O script não mudou**, só o `DS_VERSAO`, para o cache trocar e o ícone novo chegar a
quem já tem o app instalado.

O logo da 1.0.21 ficou carregado: pulso quadrado por dentro e três saídas. O Daniel pediu
mais limpo e com um raio no lugar do pulso. Ficou o D, um raio sólido dentro dele, uma
entrada e uma saída. As outras duas versões estão em `ferramentas/oled/`
(`traco-alternativa.png`, só o D e o raio; `traco-roteador.png`, o da 1.0.21).

### 1.0.23 — o gatilho que enxerga o DELTA (16/11/2026)

**O script mudou, e não passou pelo Zen Studio nem pelo aparelho.**

O caso veio do Tomb Raiden do Daniel. A "Mirar arma" trava o L2 e tem um AFTER no R2 em
FINALIZA, para a mira cair depois do tiro. Só que o tiro é outro MOD: um toque no TOUCH
escreve R2 por 150 ms. Todo gatilho do GAMA lê o botão **físico**, o R2 do tiro nunca
passou pelo dedo, e a mira ficava de pé.

Fazer todo gatilho enxergar o que os MODs escrevem quebraria os jogos que existem: no FIFA
o L1 do "Mudar jogador" dispararia a "Enfiada"; no Mad Max a mira, que escreve L1 e tem um
TOGGLE no L1 em FINALIZA, se encerraria sozinha. Por isso é uma **opção por gatilho**:
no app, cada gatilho ganhou o campo `· enxerga`, com `FISICO` (o padrão, igual a antes) e
`FISICO + DELTA`.

- **Onde mora.** Nos bits 4 a 7 do mesmo número que guarda o FINALIZA (`Fin_NN`, bits 0 a
  3), na mesma ordem: 2CLK, TOGGLE, HOLD, AFTER. Nenhum bit de EEPROM e nenhuma variável
  por MOD. Vive em RAM, o app a reaplica a cada boot pelo `Zeta_Fin`, e leva a etiqueta RAM.
  Pelo OLED não aparece; o menu do aparelho carrega e devolve o número inteiro, então a
  preserva.
- **O que o gatilho vê.** O botão físico **ou** o que os MODs escreveram nele na volta
  anterior. Uma volta de atraso, 10 ms. O 2CLK e o HOLD usam a borda e o tempo de aperto do
  sinal combinado, não os do físico.
- **Um MOD nunca enxerga o próprio DELTA.** Se o botão do gatilho é destino do próprio
  MOD, a opção é ignorada naquele gatilho, e o app avisa. A regra é pela configuração, não
  por quem escreveu de fato: o acumulador guarda o maior valor, não o autor.
- **TOUCH e SHARE ficam de fora**, porque nenhum MOD escreve neles. O BLOK e o espelho do
  DIRECT sem ALFA continuam lendo só o físico.
- **O custo por volta é zero para quem não usa.** Uma máscara estática diz quais MODs têm
  a opção; os outros não consultam nada a mais, e o fechamento da volta sai na primeira
  linha. O hash de comportamento do molde não mudou.

**O selo dos jogos não muda.** As quatro chaves novas (`ve2clk`, `veTog`, `veHold`,
`veAfter`) só existem no MOD em que a opção foi marcada: não estão no `modVazio()` e a
normalização não as cria. Uma chave nova em todo MOD mudaria o selo de todo jogo e faria o
Cronus reaplicar a configuração por cima do que foi ajustado no aparelho. Conferido nos
seis jogos do Daniel: mesmos selos; marcar e desmarcar a opção devolve o selo original.

Medido no Tomb Raiden com o AFTER da mira em `FISICO + DELTA`: toque no TOUCH, R2 por
150 ms, e o L2 da mira cai 60 ms depois de o R2 terminar (os 50 ms do AFTER mais a volta
de atraso). O R2 físico continua derrubando a mira como antes.

O portão foi a **23 verificações**. A nova monta a mira, o tiro, uma mira de controle sem
a opção e uma com o gatilho no próprio destino, e reprova no script da 1.0.22.

### 1.0.24 — o D mais gordo (17/11/2026)

**O script não mudou**, só o `DS_VERSAO`, para o cache trocar e o ícone chegar a quem já
tem o app instalado.

O Daniel pediu o D do logo mais "gordinho", sem as cores perderem destaque. A espessura
do D foi de 26 para 40 px; a entrada, a saída, os nós e o raio cresceram junto. O
deslocamento das três cores subiu de 1,6% para 2,4% do lado, que mantém a razão entre a
franja colorida e a espessura do traço (0,31): o mesmo destaque num traço mais largo.
Acima disso (2,6%) o miolo branco do raio some.

O traço deixou de ser um PNG sem fonte. Ele sai agora do `ferramentas/oled/traco.py`, com
cada medida num parâmetro; o `icone.py` continua aplicando as cores sobre ele.

### 1.0.25 — o ícone que não atualizava (17/11/2026)

**O script não mudou**, só o `DS_VERSAO`.

O Daniel publicou a 1.0.24, mandou atualizar e não viu diferença. Dois motivos, nenhum
deles no desenho:

1. **O logo não aparecia em lugar nenhum dentro do app.** Ele só existia como ícone da
   tela inicial; o cabeçalho era texto. Atualizar o app trocava tudo menos a única coisa
   que ele foi olhar. Agora o logo fica no cabeçalho da tela inicial e na aba do navegador.
2. **O ícone trocou três vezes com o mesmo nome de arquivo.** O Android só refaz o ícone
   da tela inicial quando o `manifest.json` muda, e um manifest que aponta para o mesmo
   `icone-512.png` não mudou. O `embutir.py` passou a pôr a versão no endereço
   (`icone-512.png?v=1.0.25`) no manifest, no `sw.js` e no `index.html`.

O que isso **não** resolve: o Android confere o manifest de um app instalado no máximo
uma vez por dia, e troca o ícone depois, quando o aparelho está ocioso. Desinstalar e
instalar de novo troca na hora.

### 1.0.26 — a mascote (17/11/2026)

**O script não mudou**, só o `DS_VERSAO`.

O projeto ganhou uma mascote: a **vespa-marinha**. A ideia foi do Daniel, a partir do
polvo que eu tinha proposto, e ela encaixa melhor: é uma água-viva em forma de cubo, com
os tentáculos saindo dos **quatro** cantos (quatro destinos, quatro domínios); não tem
cérebro central, e sim quatro centros nervosos que decidem cada um por si, como os MODs; e
o toque dela é uma descarga, o raio do logo.

Entre as versões desenhadas o Daniel escolheu a de olhos fechados em arco, com o raio no
peito. **Ela não substitui o ícone**: em 48 px o rosto some e sobra a silhueta, e o D com
o raio se lê melhor nesse tamanho. Ela aparece onde há espaço — na tela vazia do app, na
tela de Informações e no README.

O desenho sai do `ferramentas/oled/mascote.py`, que usa as cores do `icone.py` com os
mesmos parâmetros. Os olhos têm o traço fino de propósito: ali as três cores não chegam a
se sobrepor em branco e saem como dois pequenos arco-íris.

### 1.0.28 — o VE no aparelho e o AFTER com alvo (30/11/2026)

**O script mudou.** A 1.0.26 é a última que o Zen Studio compilou; a 1.0.27 e esta ainda
não passaram por ele nem pelo aparelho.

Duas correções, as duas achadas numa auditoria pedida pelo Daniel depois de testes dele
no Cronus. Nenhuma das duas era coberta pelas 25 verificações que o portão tinha — o que é,
por si, o terceiro achado. Agora são 27: cada correção trouxe a sua, e as duas foram
provadas contra o script da 1.0.27, que reprova nas duas.

#### O campo que existia e não tinha tela

O Daniel relatou que os GAMA com `FISICO` ou `FISICO + DELTA` não ofereciam essas
alternativas no Cronus. Estava certo, e o diagnóstico foi mais estreito do que parecia: o
campo funciona de ponta a ponta — vive em `Get_Fin`, bits 4-7 (`SHIFT_VE`), o app o escreve
no script via `Zeta_Fin`, o motor o lê em `Ve_Liga`, e a verificação 23 do portão prova o
comportamento. O que não existia era a **linha na tela**: a `Mnu_Gama_Cfg` (MenuDin 103)
tinha a contagem de campos fechada em 1/2/3/4 por tipo, nenhum deles o VE, e não havia
nenhuma `const string` com a palavra FISICO em todo o arquivo. No aparelho a opção
simplesmente não existia: não se via em que modo o gatilho estava, nem se mudava.

O valor do app nunca foi destruído por isso — `Load_Wz_Gatilho` lê a palavra inteira e o
`Commit_Wz_Gatilho` a devolve inteira, então editar o ALT/FIN no OLED preservava os bits
do VE. Ele era invisível, não volátil.

**A janela deslizante voltou.** Com o VE, o HOLD chegou a cinco campos (botão, tempo,
APOS/ATE, ALT/FIN, VE) e cinco não cabem nas quatro linhas de 13 px que a v7 fixou em
13/26/39/52 — essa tela já tinha abrido mão do rodapé para caber a quarta. A saída foi a
mesma da v3z8, agora feita como as outras quatro telas de rolagem fazem: `Wz_ScrTop`, com
janela de **quatro** linhas em vez de duas, porque aqui o passo é o denso.

E a tela deixou de ser indexada por número de linha. Duas funções respondem tudo:

| | |
|---|---|
| `Gc_Ultimo(t)` | quantas posições a tela tem, por tipo de gatilho |
| `Gc_Campo(t, p)` | qual campo vive na posição `p` — 0 botão, 1 tempo, 2 APOS/ATE, 3 ALT/FIN, 4 VE |

Separar "onde o cursor está" de "o que ele edita" é o que permite **uma** cadeia de
`else if` válida para os cinco tipos. Indexar por linha foi a origem do ramo órfão da v7h
(um `else` sem `if`, que só o compilador acusaria) e do B15 da v7j.

O desenho virou `Print_Gama_Cfg_Row(t, p, y)`, e o tipo e a posição entram por
**parâmetro**. Isso não é estilo: o `Print_Hphold_Tempo`, chamado ali dentro, usa `Work_C`
de rascunho para os dígitos decimais, e guardar o tipo num `Work_` já apagou a linha
seguinte desta tela duas vezes (v3zb e B15). Parâmetro nenhuma outra função alcança. Pelo
mesmo motivo a navegação trocou `Work_C`/`Work_D` por `Gc_Tipo`/`Gc_Lim`/`Gc_Cp`, e o
desenho usa um `Gc_Dcp` próprio — o `Update_OLED` roda no meio da navegação, e o LEFT e o
RIGHT leem o campo deles depois disso.

Três detalhes de layout, cada um pago por uma colisão real:

1. O rótulo do MOD saiu de `x=78` para `x=72`. A seta de rolagem fica em `x=120` — o mesmo
   lugar da lista de MODs —, e "MOD_07" começando em 78 termina justamente em 120.
2. **Um só** indicador, no canto do cabeçalho, com `else if`. As quatro linhas de dados
   vão até `x=124` (o FINALIZA, 8 caracteres em `x=68`) e não sobra onde pôr seta. Com
   cinco campos e janela de quatro, as duas setas seriam mutuamente exclusivas de todo
   jeito; o `else if` mantém a leitura certa se a tela um dia passar de cinco.
3. A 103 entrou na lista de telas que o `Update_OLED` **ancora** em `Wz_ScrTop = 0` no
   `Wz_Entrando`. Sem isso ela seria desenhada uma vez com o topo da tela anterior — o
   sintoma 2 do v3z7, linhas em branco.

O valor aparece como `VE: FISICO` ou `VE: +DELTA`. O nome é o do próprio código
(`Ve_Liga`, `Msk_Ve`), e em `x=68` cabem 8 caracteres.

#### O AFTER finalizava às cegas

O segundo relato do Daniel, no MOD_07 do GTA VI ("Mirar arma", AFTER no R2 com 1 s): se o
R2 fosse apertado com o MOD **desligado**, e o MOD passasse a ligado ainda dentro da janela
de 1 s, ele era desligado no fim da contagem. A finalização pegava uma janela em andamento
que não era dele.

A causa, no `BTN_FN_FinalAfter_v3`: a função **armava, contava e desligava sem nunca
perguntar se havia o que finalizar**. `Work_B = 1` no aperto, `After_Ms(...)` na soltura e
`Inst_Ativa &= ~bit` no fim, os três incondicionais.

Os dados do MOD_07 explicam por que ele foi o caso que apareceu: `fonte = ---`, AFTER
marcado FINALIZA (então `Gatilho_Alterna_G` devolve 0 — só desliga) e quem o liga é o HOLD
no TOUCH, que alterna. Uma janela aberta no vazio ficava de pé esperando a próxima subida.

**Duas guardas, e as duas são necessárias:**

| onde | o que faz |
|---|---|
| no aperto | só arma se `Inst_Ativa` tiver o bit — janela sem alvo não se abre |
| na contagem | se o alvo cair antes do fim, a janela fecha sem efeito |

A primeira sozinha não basta: MOD ativo no aperto, que cai e torna a subir dentro da
janela, seria morto por uma contagem que já não se refere a ele.

As duas valem **só em modo FINALIZA**. Em ALTERNA o gatilho é o único caminho para ligar,
e exigir que já estivesse ligado o deixaria sem função nenhuma — foi a primeira coisa que
a correção precisou separar.

A renovação que o Daniel descreveu — a janela recomeça a cada chamada do agente — já
existia e não mudou: o aperto cancela a contagem em curso e rearma.

#### O que a auditoria mediu e não virou correção

- **Alinhamento app ↔ scripts: 1 divergência em 140 MODs**, e ela está certa. O MOD_17 do
  GTA VI tem o AFTER no TOUCH com `veAfter` marcado, e o bit não vai para o script: TOUCH
  não está na lista de DESTINOS, logo nenhum MOD jamais escreve nele. O `veReal()` do app
  e o `Ve_Liga()` do script recusam pela mesma regra (`b > 13`), e o app **já avisa** —
  o aviso está na `alertas()` desde a 1.0.23, e foi conferido contra a biblioteca.
- **Onde estão os bytes**, medido no GTA VI gerado: desenho do OLED 13,9%, menu/wizard
  12,4%, dispatch de estado por MOD 7,6%, campos de bits 7,2%, motor 5,7%, **persistência
  5,2%**, dispatch de SPVAR 3,2%, config do app 1,2%. A repetição por MOD é 35,7% do
  arquivo: **~3.487 bytes de fonte, ~950 compilados, por MOD**.
- **Slots de variável: 481 de 1024**, e 14 ints por MOD — não é parede. A parede, se o teto
  de 20 MODs sair da EEPROM, é a **largura das máscaras**: um bit por MOD num int de 32,
  seguro até 31.

### 1.0.27 — o BETA sem ALFA (17/11/2026)

**O script mudou.** A 1.0.26 compila com 0 erros no Zen Studio (confirmado pelo Daniel);
a 1.0.27 ainda não passou por ele nem pelo aparelho.

A ideia é do Daniel. Sem ALFA quem liga o MOD é o GAMA, e a resposta do DELTA saía sempre
a 100% — ou, no DIRECT, espelhando o botão do gatilho. O BETA só aparecia com ALFA de eixo,
gatilho ou touch. Mas o MULT faz sentido sem ALFA: é a **intensidade da resposta**. Travar
um botão, um eixo ou um gatilho em 50% num STATIC era impossível.

**Nenhum bit novo.** O MULT e o DIR já estão no SPVAR_B de todo MOD; sem ALFA eles só não
eram lidos.

| campo do BETA | sem ALFA | por quê |
|---|---|---|
| MULT | **vale**: escala a resposta, com teto em 100 | é a intensidade |
| DIR | **vale** como **SINAL** dos destinos de eixo, no STATIC e no DIRECT | sem ALFA o STATIC em eixo travava sempre no positivo — no LY, "para trás" |
| THR_IN, THR_OUT | **não vale** | compara a fonte com uma janela, e sem ALFA não há fonte. O botão do GAMA já decide; uma janela sobre ele brigaria com o 2CLK, o HOLD e o AFTER |

Por tipo de DELTA:

- **STATIC**: trava em 100 × MULT, e nos eixos com o sinal do DIR. x0.5 NEG no LY dá −50.
- **DIRECT**: acompanha o botão do gatilho × MULT. Aqui MULT acima de x1.0 faz diferença,
  porque L2 e R2 são analógicos. O **autoencerramento decide pelo valor cru**, antes do
  MULT: um L2 leve com x0.1 pode dar zero na conta, e isso não é soltar o botão.
- **TURBO**: pulsa a 100 × MULT. O sinal dos eixos continua sendo o do MODO (ABS, POS, NEG,
  ABSF); o DIR não entra.
- **Órfão adotado**: herda a intensidade do alvo, e o MULT dele escala por cima; o sinal
  fica o do alvo.

**No OLED**, o "---" deixou de pular o BETA: a tela tem duas linhas, MULT e SINAL (NEG ou
POS). Isso entrou por uma categoria só do menu (`CAT_NENHUMA`, pelo `Beta_Cat`); o motor
continua tratando o "---" como botão em todo o resto. De passagem, o `Mnu_Beta` deixou de
guardar a categoria e o último cursor na Work_C e na Work_D, que o Update_OLED reescreve no
meio da função.

**No app**, o "---" ganhou a seção BETA com MULT e SINAL; a lista mostra o MULT e o NEG ao
lado do DELTA; o resumo diz o número que vai sair ("trava em 50%"); e há observação para
combinações que não fazem nada (MULT acima de x1.0 num STATIC ou TURBO, SINAL NEG sem
destino de eixo ou num TURBO).

**Nada muda no que já existe**, e isso foi conferido antes: nos seis jogos do Daniel e nos
dois moldes do portão nenhum MOD sem ALFA tem MULT ou DIR fora do padrão (x1.0 e ABS). Os
selos não mudam, porque nenhum campo é novo. O hash de comportamento dos moldes não mudou.

**Um defeito antigo do app achado de passagem:** o alerta "DELTA STATIC em eixo" testava os
destinos 12 a 15 — LY, RX, RY e UP —, deixando o LX de fora e avisando num UP. Os eixos são
11 a 14.

O portão foi a **25 verificações**. Uma liga três MODs sem ALFA pelo L2 (um STATIC, um
DIRECT, um TURBO) e confere a intensidade e o sinal de cada um; a outra (`sim/beta.c`)
navega pelo menu do OLED com o controle simulado — abre o MOD, entra no BETA, ajusta MULT
e SINAL, sai e confere o que foi gravado e o que o MOD faz. As duas reprovam no script da
1.0.26.

**A auditoria, além do portão:** os 109 cenários dos cinco jogos do Daniel dão o mesmo
resultado da 1.0.23; boot, EEPROM e 800 mil voltas de fuzz por jogo, idem; 240
configurações sem ALFA sorteadas batem com um modelo independente; o órfão, o
autoencerramento com valor pequeno e o teto de 100 conferidos à parte; e 1,6 milhão de
voltas com 20 MODs sem ALFA sorteados, sem saída fora da faixa nem gravação na EEPROM.

### 1.0.52 — o MODO por entrada do GAMA (09/12/2026)

Um MOD em PASSIVO cala a fonte **e os botoes dos seus gatilhos** — um interruptor so, num
MOD que pode ter quatro gatilhos e um BLOK. Desta versao em diante cada uma dessas cinco
entradas tem o seu proprio ATIVO/PASSIVO.

#### De onde veio o escopo

Nao de teoria: da biblioteca do Daniel, 61 MODs em 7 jogos, **contados**.

| | quantos |
|---|---:|
| MODs em PASSIVO | **30** (6 com ALFA, 24 sem) |
| que calam **uma** entrada | 26 |
| que calam **mais de uma** | **4** |
| silenciadores puros (ALFA + PASSIVO, sem gatilho e sem DELTA) | **0** |

Nos quatro, a entrada extra e carona — e num deles a carona e o `TRIANGLE`, que e o gatilho
de outro MOD do mesmo dominio. Zero silenciadores puros e o que decidiu o escopo: o campo
contem **so as entradas que o MOD ja toca**. A leitura larga, de qualquer uma das 22, nao
foi pedida e **ja existe**: a cena 1 deste banco e `fonte=CROSS, passivo=1, dst=[0,0,0,0]`
e devolve "NADA chega ao jogo" — um silenciador permanente custa **um slot de MOD e zero
linha de codigo**.

#### Onde mora, e por que nao custou nada

| | a alternativa medida | o que entrou |
|---|---|---|
| onde | `Sup_nn`, 30 inteiros novos | **bits 10-14 do `Fin_NN`**, que ja existia |
| indexacao | arvore `Get_Sup`/`Set_Sup` nova | `SHIFT_SUP + Gatilho_Idx(g)` — a conta do VE |
| custo | **+1.088 B, +30 slots, +30 de pilha** (sonda do Build de 08/12) | **+80 B, 0 slot, 0 pilha** (Build de 09/12) |
| migracao | — | **nenhuma** |

A funcao e uma linha, `Sup_Passa(num, g)`, e e **pura** — so le o `Fin_NN`, nao suja
nenhuma `Work_`. E por isso que ela pode ser chamada dentro da propria condicao do
`Suprime_Gatilhos`, com o `Work_N` ja carregado:

```c
Work_N = Get_Gatilho_Hphold_Btn(num);  if(Work_N && !Sup_Passa(num, 2)) Set_Btn_Fisico(Work_N - 1, 0);
```

O BLOK cai no indice **4** sem define proprio, porque `SHIFT_VE + Gatilho_Idx(4) == 8` ja
e o bit do VE do BLOK — a mesma conta serve as duas familias, e escrever a conta duas vezes
e escrever uma divergencia futura.

**A polaridade e invertida de proposito:** bit **ligado** = excecao (ATIVO), zero = cala. O
`Fin_NN` nasce em zero no boot, logo nenhum MOD gravado muda, e o menu do OLED preserva a
palavra sem precisar de campo novo — o mesmo precedente do VE.

#### O preco, medido no compilador

O Build de 09/12/2026 (Zen Studio v1.0.13, FW 2.4.2) nos quatro scripts, com o `PIOR_CASO`
trazendo tambem as cinco excecoes marcadas em todos os MODs:

| | byte size | delta | variable slots | peak stack |
|---|---:|---:|---:|---:|
| antiga, 0 MOD | 55.568 — 84,81% | **+80** | 523 | 555 |
| antiga, **20 MODs** | 56.784 — 86,67% | **+80** | **523** | **555** |
| RAM, 0 MOD | 59.008 — 90,06% | **+80** | 638 | 670 |
| RAM, **30 MODs** | **60.832 — 92,85%** | **+80** | **638** | **670** |

Zero erros e zero avisos nos quatro. **+80 bytes, o mesmo numero nos quatro**, e slots e
pilha exatamente iguais aos da versao anterior: 523 e 523, 638 e 638, 555 e 555, 670 e 670.
O "0 variavel, 0 slot, 0 pilha" da tabela acima deixou de ser desenho e virou medida.

E uma estimativa minha errou para mais: pela regra dos ~15 bytes compilados por linha, as
16 linhas de fonte dariam ~240 bytes. Deram **80**. A regra vale para funcao nova; guarda
curta dentro de linha que ja existe custa bem menos — ela e teto, nao previsao.

Sobram **4.688 bytes (7,15%)** no pior caso de 30 MODs, e **8.736 (13,33%)** no de 20.

#### O que ficou de fora, e quem o derrubou

A supressao **nao** ganhou condicoes, e nao foi por orcamento. O proprio motor explica, no
comentario v3zk: *"o gatilho precisa ficar suprimido sempre, senao o proprio toque que liga
o MOD vazaria pro jogo"*. Em 24 dos 30 MODs e o gatilho que liga o MOD; supressao
condicional produziria um clique espurio a cada acionamento. A excecao e estatica pelo
mesmo motivo que o PASSIVO e.

#### O que mediu

Doze cenas novas em `mede_supressao.py` (18 a 29), cinco delas controles. A mais forte e
uma identidade e a outra e o avesso dela:

| cena | o que saiu |
|---|---|
| 21 — as tres excecoes ligadas | `0:out2=100 100:out2=0 150:out6=100 250:out6=0 300:out7=100 400:out7=0` |
| 22 — controle: o MOD em **ATIVO** | **byte a byte igual a 21** |
| 23 — controle: as excecoes com o MOD em ATIVO | igual — os bits ficam **inertes** |
| 24 / 25 — com e sem excecao | **o gatilho ainda liga o MOD**: `50:out8=100` nas duas |
| 26 / 27 — ALFA no CROSS, excecao no TOGGLE | o `CROSS` do ALFA segue calado; o `L3` do gatilho passa |
| 28 / 29 — BLOK sem e com excecao | calado; passa |

As 26/27 sao as que fecham a semantica: **o ALFA nao entra nesta conta.** O campo e dos
gatilhos.

#### Os portoes

| sabotagem | o portao | reprova em |
|---|---|---|
| as cinco guardas `&& !Sup_Passa(num, N)` removidas do motor | `testa_sim.py` | `o DOWN com excecao nao passou` |
| `SUP` com os gatilhos em outra ordem que o `VE` | `testa_dom.js` | ordem/indice |
| `supReal` sem o `if(!m.passivo)` | idem | MOD em ATIVO devia zerar |
| a chave do botao trocada | idem | bit de gatilho inexistente |
| `1024<<k` virando `512<<k` | idem | valor do bit |
| a emissao sem o `|supReal(mz)` | idem | palavra do `Zeta_Fin` |
| a normalizacao sem as cinco chaves `at*` | idem | booleano nao reparado |
| a prosa da auditoria removida | idem | frase da auditoria |
| a marca do `resumoLista` removida | idem | linha curta |
| `temVolatil`/`listaVolatil` sem o `supReal` | idem | aviso de RAM |

A verificacao nova do `testa_sim.py` e a **38a**, e tem controle interno: um unico MOD, uma
unica palavra do `Fin_NN`, o `UP` calado e o `DOWN` com excecao passando. **Ela tem molde
proprio**, e nao um MOD a mais no molde grande: nesta linha o teto e 20 e os 20 estao em
uso. Paga uma geracao e uma compilacao a mais, que e o preco de nao mexer em nenhum dos 20;
na linha RAM, onde o teto e 30, a mesma verificacao mora no MOD_20 do molde comum. Um motor que
ignore o bit cala os dois; um que ignore o PASSIVO solta os dois.

**Armadilha paga aqui, e vale para quem medir supressao depois:** a primeira tentativa usou
o **SHARE**, e ele **nao passa limpo nem com o molde vazio** — apertar o SHARE produz TOUCH
na saida, pelo tempo em que ficou apertado mais 190 ms — o `TIME_TOQUE` de 200 menos um
quadro; 10 ms segurado dao 200 ms de toque, 500 dao 690. Nao e defeito: e o
`Util_ShareToque`, que anula o SHARE (ele abre a
tela de captura e tira a pessoa do jogo) e emite um toque curto no touchpad. Medidos os 16
botoes um a um com **zero MOD configurado**, so o SHARE tem esse desvio. A verificacao
passou a usar `UP`/`DOWN`, que no molde sao escritos so pelos MODs 12 e 13, disparados por
um `L2` que o roteiro nunca aperta.

**E uma armadilha de bancada:** as cenas novas mediram **nada** na primeira rodada. O
`medir.py` monta a partir do `../D-Sig.gpc`, o script **publicado**, e o `embutir.py` tinha
rodado antes do motor voltar. Banco de medicao nao le o fonte.

#### A prova de neutralidade

Nao foram as 17 cenas antigas — elas tambem foram medidas contra o motor novo. Foi o
relatorio do proprio `embutir.py`: **hash avulso e hash configurado inalterados desde a
1.0.51**, com as 37 verificacoes antigas passando. O bit em zero nao muda uma unica saida,
e isso esta medido por hash, nao afirmado.

### 1.0.51 — o nome do MOD no OLED (09/12/2026)

Pedido do Daniel: *"no OLED ao invés de ter MOD_01, MOD_02... poderia ter o nome que é
carregado pelo app. Mas se isso não gerar custos"*. E a resposta ao "se" e que **nao gera**.

#### Nao custou um byte, porque a estrada ja estava construida

Os trinta `const string LBL_nn = "MOD_nn"` **ja existiam** e o `Print_Inst_Label` **ja os
imprimia** em 13 lugares. E o app **ja reescreve `const string` do molde** desde a 1.0.11:
o `GAME_NAME_1/2` do titulo e os quatro `MODE_Sn` dos dominios. Os LBL entraram na mesma
lista. O que muda e o TEXTO do `const string`, nao a contagem de codigo — nenhuma funcao
nova, nenhuma variavel nova, nenhum bit do registro de 96 tocado.

O caminho caro era o outro, e foi descartado depois de orcado: guardar o nome no aparelho
exigiria 30 inteiros, um par de arvores de despacho (~3.180 bytes de fonte, calibrado no
`Get_Fin`/`Set_Fin`), 31 `const string` de um caractere e um impressor caractere a
caractere — contra os 2.440 bytes que os LBL e o despacho atual devolveriam. Nao foi
preciso: o nome nao precisa VIVER no aparelho, precisa CHEGAR nele.

#### O teto e 7, e e medido

O rotulo e impresso em quatro `x`, e manda o mais apertado:

| onde | `x` | o limite | cabem |
|---|---:|---:|---:|
| **cabecalho do wizard** | **78** | a borda, 128 | **7** — terminam em 127 |
| cabecalho, duas variantes | 72 - 70 | 128 | 8 |
| lista do ZETA | 30 | 128 | 14 |
| lista de MODs | 5 | o indicador em 100 | 13 |

Os mesmos 7 px por caractere da v7i. O oitavo a `x=78` iria a **134**, e o `MOD_01` de
sempre ja ocupava 6 dos 7 — e por isso o nome nao move nada na tela.

**O portao LE os `x` do script** e exige que o teto do app caiba no mais apertado. E a
unica verificacao do projeto que resolve um `x` que e PARAMETRO: o `LARGURA` da 1.0.1 so
casa `print` com `x` literal, e aqui o `x` vem de quem chama — para a chamada de dentro do
`Print_Inst_Row` ele resolve o `ITEM_X` pelo `define` e usa como limite o indicador
impresso depois, na mesma linha.

#### Nao e a Nota, e por que nao

A lista de MODs do app ja mostrava a `nota` como titulo — mas a nota e livre, longa, e vira
**comentario** no script, que o `limpar.py` apaga. Cortar a nota em 7 quebraria quem a usa
como titulo. Entao o campo e novo (`nome`), com teto proprio, e a lista mostra **o nome
primeiro, a nota depois**. A dica da tela diz, em uma linha, que a Nota so existe no app.

#### Um lugar so, e as DUAS vias

O `rotMod(j,i)` e o unico lugar que decide "nome ou MOD_nn", e passaram a usa-lo os 13
pontos que escreviam `'MOD_'+String(k+1).padStart(2,'0')` a mao: a lista, o titulo, a area
de transferencia, os avisos da auditoria e o `listaAlvos`. Esse ultimo ganhou um parametro
`em`: quem queria `<em>` embrulhava com `.replace(/MOD_\d+/g, ...)` por fora, e com nome no
lugar de `MOD_07` essa regex nao casa mais com nada.

E a emissao e **uma lista so**, o `lbls(j)`, lida pelo `scriptCompleto` (o download) e pelo
`codigo()` (a via de colar). Foi exatamente aqui que o projeto se machucou na 1.0.11, com o
`MODE_S` saindo `D1..D4` numa via e certo na outra. So os MODs COM nome entram: sem nome o
molde ja diz `MOD_nn`, e a via de colar fica curta.

#### O portao e as cinco sabotagens

Quinze afirmacoes novas no `testa_dom.js` e duas no `testa_tabelas.py`. Vistas falhar:

| sabotagem | o que reprovou |
|---|---|
| `limpaMod` sem o `slice(0,MAXMOD)` | o corte, o teto dos LBL e a verificacao do portao de tabelas |
| `MAXMOD = 9` | `MAXMOD (9) cabe no pior x do OLED` |
| mover a coluna de 78 para **90 no script** | `o app deixa 7, e em x=90 so cabem 5` |
| `limpaMod` sem o `asciiOled` | o acento, as aspas e o `/*` — os tres que quebram o `const string` |
| tirar o `lbls()` de **uma** das vias | `a via de colar leva o mesmo` |

A terceira e a que importa mais: ela prova que o numero no app nao e copiado do comentario,
e sim conferido contra o script.

**O script nao mudou**, so a string da versao. Os Builds do Zen Studio da 1.0.49 continuam
valendo.

### 1.0.50 — quem encerra quem, pelo DELTA (09/12/2026)

Pedido do Daniel: *"nos apps os aviso de mods que sao finalizados por outros mods nos
botoes/gatilhos/eixo no DLT"*.

**A relacao que o app nao mostrava em lugar nenhum.** Um gatilho com FISC+DLT em
`MODO:FINALIZA` e acionado pela SAIDA de outro MOD, nao por um dedo — entao um MOD encerra
o outro. E isso **nao e relacao de ZETA**: nao aparece na tela do ZETA porque nao mora la.
Mora **entre o DELTA de um MOD e o GAMA do outro**, duas telas de dois MODs diferentes, e
nenhuma das duas mostra a outra ponta.

**EIXO NAO ENTRA, E ISSO E DO MOTOR, nao recorte meu.** O `Ve_Liga` recusa `b > 13` e o
`Ler_Fonte` do ALFA le so `get_ival`, o fisico. Nenhum MOD alcanca outro por um eixo, nem
pelo ALFA nem pelo GAMA. TOUCH e SHARE tambem ficam fora, porque ninguem escreve neles.
Conferido no fonte antes de escrever uma linha de aviso.

#### Medido antes de o app afirmar

Afirmacao que nada confere e opiniao. Cenas **E1 a E5** novas no `mede_zeta.py`, iguais nas
duas linhas. Emissor: STATIC com ALFA no `LX`, trava o `R1`. Vitima: STATIC no `L1`, ligada
por TOGGLE no `CIRCLE`, com **HOLD APOS de 50 ms lendo o `R1`**. Ninguem toca no `R1`.

| cena | o gatilho da vitima | o que saiu |
|---|---|---|
| **E1** | FINALIZA + FISC+DLT | `R1` sobe aos 250, o `L1` cai aos **310** |
| **E2** | FINALIZA + **FISC** | o `R1` sobe igual e **ninguem cai** |
| **E3** | **ALTERNA** + FISC+DLT | cai aos **310** — indistinguivel do E1 |

O **HOLD APOS** e o gatilho da cena porque dispara com o botao **ainda em pe**, que e o
estado que um STATIC travado produz. O AFTER das cenas C nao serviria: ele conta da
*soltura*, e aqui o que se mede e a *subida*.

#### O E3 mudou o recorte do aviso

Eu ia avisar no FINALIZA por intuicao. O E3 mostrou que na primeira vez o ALTERNA faz
exatamente o mesmo — a vitima estava ligada, e os dois a desligam no mesmo milissegundo.
Entao a distincao teve de ser medida no SEGUNDO acionamento, com o `R1` subindo duas vezes:

| o gatilho da vitima | 1a subida (250) | 2a subida (750) | |
|---|---|---|---|
| **FINALIZA** | cai aos **310** | **nao volta** | E4 |
| **ALTERNA** | cai aos **310** | **volta aos 810** | E5 |

Os 810 sao 750 + 50 ms do HOLD + 10 ms da volta do VE: a mesma conta dos 310. **O FINALIZA
e de mao unica; o ALTERNA se desfaz no acionamento seguinte** — e e o encadeamento que o
FISC+DLT existe para fazer, ensinado pela propria ajuda do app. Avisar nele seria acender em
todo encadeamento, e aviso que acende sempre deixa de ser lido. **So FINALIZA.**

#### Observacao, nao alerta, e pelos DOIS lados

O que falta a quem monta a cadeia nao e um juizo, e a **lista**: qual MOD, por qual gatilho,
em qual botao. Por isso `O.push` e nao `A.push`, e por isso os dois sentidos — *"Encerrado
por outro MOD"* na vitima e *"Este MOD encerra outro"* no emissor. Quem edita um dos dois
nao tem como ler isso na tela do outro.

Uma conta so, o `elo(v, c)`, consultada nos dois sentidos pelo mesmo laco: conta escrita
duas vezes diverge na proxima mudanca.

#### O portao e as quatro sabotagens

Oito casos novos no `testa_dom.js`, com **cinco controles**, e cada caso exige que os DOIS
lados acendam juntos. Vistas falhar, com as funcoes de pe:

| sabotagem | o que reprovou |
|---|---|
| tirar a clausula `FINALIZA` | o controle do ALTERNA e o do BLOK em BLOQUEIO |
| tirar a conferencia de dominio | o controle do emissor noutro dominio |
| tirar a recusa do proprio DELTA | o controle do botao que e destino da vitima |
| **trocar as duas direcoes** | os dois casos positivos, nos dois lados |

A quarta e a que guarda a metade nova: um teste que olhasse so a vitima passaria verde com
os sentidos invertidos.

**O script nao mudou**, so a string da versao. Os Builds do Zen Studio da 1.0.49 continuam
valendo.

### 1.0.49 — o ultimo rotulo divergente (09/12/2026)

O campo `VE` de cada gatilho do GAMA tinha **tres palavras para dois valores**: o app
oferecia `FISICO` e `FISICO + DELTA`, e o OLED, ao lado do mesmo campo, escrevia `FISICO`
e `+DELTA`. Era o que o Daniel resumiu assim: *usada com o controle numa mao e o celular
na outra, isso e defeito.*

**Nao havia escolha a fazer, e foi isso que decidiu a direcao.** O `MANUAL.md` e o
`COMPORTAMENTO.md` sao byte-identicos entre as duas linhas e dizem `FISC` e `FISC+DLT` em
**18 linhas** (11 no MANUAL, 7 no COMPORTAMENTO); a tabela de campos do `README.md` **desta** linha ja dizia
`| **VE** | FISC · FISC+DLT |`, e o texto dela ja mandava "troque o gatilho para `FISC`".
A documentacao estava certa; o app e o OLED e que tinham ficado atras. Alinhar pelo OLED
antigo exigiria desdizer os tres documentos e separar as duas linhas.

| onde | antes | agora |
|---|---|---|
| `GTL_VE_FIS` / `GTL_VE_DLT` no script | `FISICO` / `+DELTA` | `FISC` / `FISC+DLT` |
| `VEOP` no app | `FISICO` / `FISICO + DELTA` | `FISC` / `FISC+DLT` |
| a ajuda do app | `Marcando "FISICO + DELTA"` | `Marcando "FISC+DLT"` |

As mesmas oito letras da linha RAM, que as provou no aparelho: o `print` e a `x=68` nas
duas linhas, e `FISC+DLT` termina em **124** dos 128px.

**E a regra ganhou portao aqui — era o motivo pelo qual ela nao podia ter entrado antes.**
O `ROTULOS` do `testa_tabelas.py` existe na linha RAM desde a 1.0.1 e nunca foi portado
para ca porque **reprovava na hora**, no proprio `VEOP`. Com o rotulo acertado, ele entra:

| campo | lista no app | `const string` no script |
|---|---|---|
| **VE** do GAMA | `VEOP` | `GTL_VE_FIS` · `GTL_VE_DLT` |
| **MODO** do ALFA | `MODOP` | `F1_ATIVO` · `F1_PASSIV` |
| **MODO** do GAMA | `GATMODO` | `GTL_ALT` · `GTL_FIN` |
| **MODO** do BLOK | `BLOKMODO` | `GTL_BLQ` · `GTL_FIN` |

O `MODOP` **nao existia**. As palavras batiam (`ATIVO`/`PASSIVO` nos dois lados), mas eram
literal solta dentro da chamada do `sel()`, e por isso ficavam fora da regra — exatamente
como os dois `MODO` ficaram ate a 1.0.44. Nomear a lista foi o que a trouxe para dentro.

Veio junto o `LARGURA`, que mede se cada string de fonte 1 impressa cabe nos 128px, a 7px
por caractere — a largura que a v7i comprovou no aparelho quando perdeu o **A** do
`FINALIZA` (8 caracteres a `x=75` terminam em 131). Ele e necessario porque o `FISC+DLT`
para a **4px** da mesma borda.

**As tres sabotagens, vistas falhar:**

| sabotagem | o que o portao disse |
|---|---|
| o par inteiro **como era na 1.0.48** | `2 divergencia(s): MODOP existe no app; VEOP x GTL_VE_FIS + GTL_VE_DLT` |
| devolver `+DELTA` **so no script** | `1 divergencia(s): VEOP x GTL_VE_FIS + GTL_VE_DLT` |
| devolver o antigo **so no app** | `1 divergencia(s): VEOP x GTL_VE_FIS + GTL_VE_DLT` |
| `FISC+DLTA` nos **dois** lados (concordam e nao cabem) | `GTL_VE_DLT ("FISC+DLTA", 9 chars) a x=68 termina em 131` |

A ultima e a que justifica o `LARGURA` existir ao lado do `ROTULOS`: com as duas pontas
concordando, o `ROTULOS` passa verde, e a palavra nao cabe na tela. O numero que ela
devolve, **131**, e o mesmo que ja custou um rotulo nesta linha.

**O MOTOR MUDOU NESTA VERSAO.** As duas `const string` sao codigo: o `D-Sig.gpc` tem os
mesmos 200.330 bytes, porque `FISICO`->`FISC` perde duas letras e `+DELTA`->`FISC+DLT`
ganha duas, mas o sha256 passou de `408f5f20` a `ad55292a`. **O Build do Zen Studio da
1.0.48 nao serve para a 1.0.49** — este e o primeiro desta sequencia que pede recompilacao.

### 1.0.48 — a guarda de linha na sincronizacao (09/12/2026)

Item 3 do 8.6 do MANUAL, que esperava o sim do Daniel desde que foi oferecido. As duas
linhas guardam o MOD em **formatos diferentes desde a 1.0.2**, e o gist nao as distinguia:
uma chave gerada no D-Sig RAM era aceita pelo D-Sig e vice-versa.

**A guarda age em DOIS momentos, e nao por simetria:**

| momento | por que ali |
|---|---|
| ao **colar a chave** | e quando o erro acontece, e o unico instante em que ainda nao ha nada a perder |
| ao **ler o gist** | e o anteparo para as chaves ja geradas por versoes sem marcador — e cobre as duas direcoes de uma vez, porque o `syncAgora` le ANTES de puxar e antes de enviar |

A chave passou a levar uma terceira linha (`ram` ou `base`) e o envelope do gist um campo
`linha`. **Nenhum dos dois entra no `D`**: o `D` e comparado contra as tabelas do script
pelo portao, e campo novo ali seria campo novo no portao. O `syncAbrirChave` passou a
devolver `true`, `false` para chave malformada, ou uma **string com o motivo** — o botao
"Usar esta chave" distingue as duas coisas em vez de dizer "nao e valida" para ambas.

**MARCADOR AUSENTE E ACEITAVEL, e isso foi prometido antes de ser construido.** Um gist
escrito pela 1.0.19..1.0.45 nao tem `linha`, e recusa-lo quebraria quem ja sincroniza.
Nesse caso o campo `app` serve de pista — mas **so quando traz versao completa**: o
`versaoDSig()` devolve `D-Sig` pelado quando o template nao casa, e tomar isso por "linha
base" faria a propria RAM recusar o proprio gist. Sem `linha` e sem versao reconhecivel,
aceita.

**O portao: dez afirmacoes novas no `testa_sync.js`, e ele roda nas DUAS linhas sem mudar**
— descobre a sua pelo `syncLinha()` e fabrica a outra. Quatro delas sao **controles** que
provam que a guarda nao recusa o que ja existia: gist sem marcador e sem `app`, gist com
`app` pelado, chave de duas partes, e chave malformada continuando `false` em vez de motivo.

**As duas sabotagens, vistas falhar** — porque verificacao que nao pode falhar nao prova
nada, e aqui havia duas metades independentes:

| sabotagem | resultado |
|---|---|
| tirar a recusa na **leitura do gist**, deixando as funcoes de pe | rc=1, tres afirmacoes reprovando |
| tirar a recusa na **chave** | rc=1, duas afirmacoes reprovando |

O app anterior tambem reprova, mas por excecao (`syncLinha is not a function`), e excecao
nao prova comportamento — por isso as duas sabotagens.

### 1.0.47 — a tela avisa do gatilho inerte (09/12/2026)

Num DELTA DIRECT **sem ALFA** o destino acompanha o botao do gatilho, e os gatilhos que
disparam DEPOIS da soltura nao tem botao nenhum para acompanhar: o MOD liga e o
autoencerramento o desliga na mesma volta. **A auditoria avisava disso desde a 1.0.18**,
mas quem nao abre a auditoria escolhia o gesto inerte sem a tela dizer nada.

A secao GAMA passou a trazer a frase, com as **mesmas duas redacoes** da auditoria: "este
MOD nao produz saida nenhuma" quando todos os gatilhos em ALTERNA sao inertes, com as
saidas (2CLK, TOGGLE, HOLD em APOS, ou mudar o DELTA), e "so os outros deste MOD produzem"
quando parte deles funciona. So aparece havendo gatilho inerte configurado.

**UMA CONTA, DOIS LUGARES.** A conta saiu para a funcao `gamaSoltura(m)`, que a auditoria e
a tela leem. Era a mesma conta escrita duas vezes, e conta repetida e conta que diverge na
proxima mudanca. Os rotulos ficam **sem acento** de proposito: `HOLD em ATE` e o que o campo
e o OLED mostram, e acentuar so na auditoria faria o app discordar do aparelho.

Oito casos no `testa_dom.js`, mais a conferencia que importa: **a tela e a auditoria tem de
concordar nos oito**. Contra o app anterior isso falha nos quatro primeiros E na
conferencia, com quatro linhas `DIVERGEM` impressas.

Tambem foi medido, e corrigiu uma conta errada que este projeto repetia em dois lugares:
sao **tres dos cinco** gestos que entregam num DIRECT sem ALFA (TOGGLE, HOLD APOS, 2CLK),
nao um. Os dois que falham nao entregam **nada**, nunca.

### 1.0.46 — a auditoria avisa quem rearma a rajada (09/12/2026)

O ramo que encerra a rajada esgotada do TURBO (`v3y`) **nao tem trava de `FONTE_NENHUMA`**,
ao contrario do `Disparo_Unico`: ele apaga o `Inst_Ativa` com ALFA ou sem. E a partir dai
vale a regra da 1.0.13, *"quem tem chave manda na chave"* — havendo gatilho de estado, o
`Inst_Ativa` pertence a ele e o ALFA deixa de religar.

Resultado, que o app nao dizia em lugar nenhum: **TURBO com ciclos + ALFA + gatilho de
estado da uma rajada por acionamento do GATILHO, nao da fonte.** Segurar o ALFA nao repete,
soltar e acionar de novo nao repete. Nao e defeito, e surpresa — entao e observacao e nao
alerta. O aviso diz quem rearma e as duas saidas, e a segunda foi medida antes de ser
recomendada: com o gatilho marcado FINALIZA, as duas subidas do `L2` voltam a dar duas
rajadas.

Medido nas cenas `D5`, `D6` e `D6b` do `mede_zeta.py`. A verificacao do `testa_dom.js` tem
**um controle por clausula da condicao** — ciclos em ATIVO, sem ALFA, gatilho em FINALIZA,
sem gatilho nenhum, e DELTA DIRECT — e cada um derruba o aviso. Contra o app anterior,
rc=1.

**Nestas tres versoes o SCRIPT NAO MUDOU, so a string da versao**, e ela tem o mesmo
tamanho: o `.gpc` publicado tem os mesmos bytes de codigo da 1.0.45. O `sw.js` manda
incrementar SEMPRE que o `index.html` mudar, senao quem tem o app instalado continua
gerando `.gpc` do template velho. **Os Builds do Zen Studio da 1.0.45 continuam valendo.**

### 1.0.45 — o app avisa do gesto fantasma (08/12/2026)

Construido em cima do achado medido no commit anterior (MANUAL.md 6.6): **suspender** um
MOD derruba o destino dele e devolve-lo o levanta, e quem le aquele botao com FISC+DLT
recebe o **gesto inteiro** — soltura, e aperto quando a suspensao acaba.

**Duas cenas novas no `mede_zeta.py`**, porque as C1-C3 mediam so metade:

| | o que mostrou |
|---|---|
| **C4** | o **GAMA BLOK** em BLOQUEIO fabrica a mesma borda que o **ZETA BLOQ**, dez milissegundos antes |
| **C5** | a **devolucao** e uma borda de APERTO: um TOGGLE com FISC+DLT ligou aos 110 e desligou aos 460, sem ninguem tocar no botao |

Os dez milissegundos do C4 tem razao: o BLOQ consulta a RESPOSTA de um terceiro, que so
fica pronta no fim da volta; o BLOK le o BOTAO, que ja esta la.

**O aviso, na `alertas()`.** Acende quando o botao de um gatilho em FISC+DLT e escrito, no
MESMO dominio, por um MOD que pode ser SUSPENSO — `bloq.length` ou `gBlok && !finBlok`.

**A linha fina, que e o que a verificacao guarda:** so SUSPENDER produz o par de bordas.
Desligar (EXCL, BLOK em FINALIZA) derruba e nao devolve. Se o aviso acendesse neles
tambem, acenderia em quase todo MOD com FISC+DLT e pararia de ser lido — aviso que acende
sempre e ruido, e ruido numa ferramenta de acessibilidade custa mais caro que silencio.

**A verificacao do `testa_dom.js` fecha os DOIS lados**, e as duas falhas foram vistas:

| sabotagem | resultado |
|---|---|
| o app anterior, sem o aviso | rc=1, tres casos reprovando |
| o aviso alargado para acender tambem no EXCL e no BLOK FINALIZA | rc=1, dois casos reprovando |

Oito casos ao todo: os dois que devem acender, os quatro que nao devem (FINALIZA, EXCL,
outro dominio, outro botao), o controle com o gatilho em FISC, e a vitima sendo um BLOK
com FISC+DLT em vez de um AFTER. Ela chama a propria `alertas()` do app com MODs montados
ali, nao procura a frase no arquivo.

**O SCRIPT NAO MUDOU, so a versao.** O `sw.js` manda, em letras maiusculas, incrementar
SEMPRE que o index.html mudar — senao quem tem o app instalado continua gerando .gpc do
template velho. Entao o numero subiu, o DS_VERSAO subiu com ele, e o unico byte diferente
no .gpc e esse. Os Builds do Zen Studio da versao anterior continuam valendo.

### 1.0.44 — o GAMA BLOK ganhou MODO e VE (08/12/2026)

Pedido do Daniel, 08/12/2026: *"o GAMA BLOK vai passar a ser bloqueio ou finalizador, vai
passar a contar com FISICO ou FISC+DLT"*.

**O desenho couber sem tocar no registro de 96 bits** — "nao ha bit livre" continua
verdade. Os dois campos vao na palavra do FINALIZA/VE (`Fin_nn`), que nunca esteve no
registro: ela e semeada pelo `Zeta_Fin()` a cada boot.

| bit de `Fin_nn` | o que e |
|---|---|
| 0-3 | o MODO dos quatro primeiros gatilhos (ALTERNA/FINALIZA) |
| 4-7 | o VE deles (`SHIFT_VE`) |
| **8** | **o VE do BLOK** |
| **9** | **o MODO do BLOK** (`SHIFT_BLK_FIN`) |
| 10-31 | livres |

**O bit 8 nao foi escolhido.** `Gatilho_Idx(4)` vale 4, logo `SHIFT_VE + Gatilho_Idx(4)`
vale 8: o BLOK e o quinto item da lista de gatilhos e o bit que lhe cabia na sequencia ja
estava vazio. E por isso que o `Ve_Liga`, o `Recalc_Um` e a linha do VE na tela do GAMA
servem o BLOK **sem uma letra de diferenca** — todos tres indexam por `Gatilho_Idx`. Nao
ha `define` para o 8 de proposito: seria um segundo nome de um numero que o codigo ja
calcula, e o portao do `embutir.py` reprova `define` que ninguem le (foi o que aconteceu na
primeira tentativa).

O **MODO**, sim, precisou de bit fora da sequencia. Para os outros quatro gatilhos o campo
3 da tela edita o bit `Gatilho_Idx(t)`, e `Gatilho_Idx(4)` vale 4 — que e **o bit do VE do
2CLK**. Sem o desvio por `Gc_Tipo == 4` no `Mnu_Gama_Cfg`, mexer no modo do BLOK apagaria
uma opcao de outro gatilho, em outra tela, sem nada denunciando. E um "comando alto
invisivel", e a verificacao do `sim/gama.c` olha o bit 4 antes e depois de cada toque no
modo justamente por isso.

**No motor:**

| | |
|---|---|
| `Blok_Ler(num, b)` | le fisico ou combinado **por parametro**, nao pelo global `Ve_On` |
| `BTN_FN_Bloqueia_v3` | devolve 0 quando o bit 9 esta ligado |
| `BTN_FN_Blok_Fin_v3` | o modo FINALIZA, no estagio dos gatilhos, com trava `Blk_Travado` |
| `Recalc_Um` | mais uma linha: `Ve_Marcar(i, 4, Get_Blok(i))` |

O `Blok_Ler` existe porque o `G_Ler` decide fisico-ou-combinado pelo **global** `Ve_On`,
que o estagio dos gatilhos arma e desarma a cada chamada. O BLOK nao roda so ali: o
`BTN_FN_Bloqueia_v3` e chamado no `Inst_Esta_Ativa` (passo 5) e no portao do DELTA (passo
9), onde o `Ve_On` ja foi zerado de proposito. Escrever nele ali seria mentir para quem
viesse depois no mesmo quadro. O preco e repetir duas linhas; o ganho e que a leitura do
BLOK nao depende de **onde** no quadro ela acontece.

A trava e **propria** (`Blk_Travado`) e nao o `Fz_Travado`: um MOD pode ter FINALIZA e
BLOK-finalizador em botoes diferentes ao mesmo tempo, e compartilhar a trava faria o
primeiro a disparar calar o segundo pelo resto do aperto.

**Nao ha ALTERNA no BLOK, e nao vai haver.** Quem quer alternar usa o gatilho que alterna.
A mesma funcao em dois lugares da tela e o que este projeto evita.

**No app:** `finReal` ganhou `|512` e a lista `VE` ganhou um quinto item — e **so isso**,
porque o `veReal` desloca `16 << k` e o k do BLOK e 4, ou seja 256, que e o bit 8. As
chaves `finBlok` e `veBlok` **nao entram no `modVazio()`** e so existem no MOD em que a
opcao foi marcada, pelo mesmo motivo das quatro chaves de VE: chave nova em todo MOD
mudaria o selo de todo jogo.

**No portao**, duas verificacoes novas e uma ampliada:

| | |
|---|---|
| `sim/gama.c` secao 5 | a tela: tres campos, e o modo **nao** mexe no bit 4 |
| `testa_sim.py` item 10c | o comportamento: quatro combinacoes e **dois controles** |

As duas foram provadas contra o script anterior: a da tela da **10 falhas** nele, e a de
comportamento reprova nas duas cenas (la o BLOK ignora os dois bits, entao o finalizador
volta quando se solta o botao, e o DELTA nao chega a ninguem).

**O QUE FALTA NESTA LINHA.** A terceira verificacao da linha RAM nao tem par aqui: o
`testa_tabelas.py` desta linha **nao tem o bloco ROTULOS**, que e o que compara palavra por
palavra os rotulos do app com as `const string` do OLED. As listas do app foram nomeadas
aqui tambem (`GATMODO`, `BLOKMODO`), para o bloco poder ser portado sem mexer no app de
novo — mas o bloco nao foi portado, e por um motivo que precisa ser dito: **portado hoje,
ele reprova de saida.** O `VEOP` desta linha diz `['FISICO', 'FISICO + DELTA']` e o OLED diz
`FISICO` e `+DELTA`. Sao palavras diferentes para o mesmo campo, exatamente o defeito que a
regra existe para pegar, e e anterior a esta versao. Consertar os rotulos e decisao do
Daniel, nao minha: mexer neles muda o que ele le no aparelho.

**O que NAO mudou, e e a metade que importa:** `BLOQUEIO` e `FISC` sao o padrao, os dois
hashes de comportamento do portao ficaram **inalterados**, e um BLOK configurado antes
desta versao se comporta exatamente como antes.

### 1.0.43 — a regra dos dois menus, cumprida (07/12/2026)

A regra e do Daniel, dita em 07/12/2026:

| | |
|---|---|
| menu de STATUS (`OPTIONS`) | congela os MODs, e o controle fica NORMAL |
| menu de CONFIGURACAO (`R1`+`OPTIONS`) | suprime TUDO |

**O primeiro ja era assim, e esta medido** (cena T21 do `mede_tela.py`): com o menu de
status aberto as **24 entradas chegam ao jogo, nenhuma e bloqueada**, e o MOD congela.

**O segundo suprimia 14 das 24.** O `Menu_Din_Bloqueia` zerava os catorze BOTOES de
navegacao, e ficavam de fora, sem nenhuma razao escrita em lugar nenhum:

| | |
|---|---|
| os quatro EIXOS | editar com o polegar encostado mexia a camera do jogo |
| o TOUCHPAD inteiro | as mesmas quatro entradas que o `Util_Touchpad` anula |
| o `TOUCH` e o `SHARE` | o `SHARE` abre a tela de captura e TIRA VOCE DO JOGO |
| o `PS` | nunca era calado, em funcao nenhuma |

**O `SHARE` tinha razao e ela morreu:** era a tela CONFIRMAR que o usava para gravar na
EEPROM, e o `SHARE 1s` saiu na 1.1.0 junto com a EEPROM. O comentario da funcao ainda
dizia "nao inclui o SHARE: quem o bloqueia e a tela CONFIRMAR, que o usa para gravar".

**O `OPTIONS` nao entrou, e nao e esquecimento:** as doze telas o zeram, cada uma na sua
primeira linha. Zera-lo em bloco tambem seria inofensivo; deixa-lo onde esta mantem
visivel que ele e tratado por tela.

**Zerar um eixo e o repouso dele**, nao um valor falso: centro. Nao ha borda inventada nem
para o jogo nem para o `Religa_Fonte` — e os MODs estao congelados de todo modo, porque o
`Rodar_Mods` sai no `MenuDin > 0`.

**E o `SHARE` entra sem quebrar o `SHARE 1s` que GRAVA nesta linha**, e isto merece uma
linha porque parece contradicao: o `Mnu_Confirmar` detecta o gesto por `get_ival` e
`get_ptime`, que leem a ENTRADA; o `set_val` mexe na SAIDA. No runtime e literal —
`get_ival(b)` e `IV[b]`, `get_ptime(b)` e `PT[b]`, `set_val(b,v)` e `OV[b]=v`. O proprio
`Mnu_Confirmar` ja zerava o `SHARE` pela mesma razao; agora valem as doze telas.

**VERIFICACAO NOVA, no `testa_tabelas.py`:** sao onze linhas identicas de `set_val` numa
funcao de vinte e cinco. Apagar uma passa por acidente de edicao, e o efeito e invisivel
em teste de MOD nenhum — **supressao nao produz saida, ela TIRA**. O portao confere as 25
no `Menu_Din_Bloqueia` e confere tambem que o `Menu_Nivel` NAO suprime nada, porque a
regra e dos dois. Reprovou no script da 1.0.42 nomeando exatamente os onze que faltavam.

**ARMADILHA DA VARREDURA, registrada no banco:** o `R1` do COMBO DE ABERTURA chega ao jogo
nos ~20 ms antes de o `OPTIONS` fechar a combinacao — ele e botao normal ate o combo
disparar. A primeira varredura contou isso e relatou "o `R1` passa com o menu aberto", que
e falso: o `R1` esta na lista desde sempre. As cenas T21 e T22 cortam por tempo.

### 1.0.42 — o app repergunta a versao depois da carga (05/12/2026)

O aviso de versao nova existia desde cedo, e funcionava. O defeito estava em QUANDO ele era
procurado: o `reg.update()` rodava uma vez, no `load`. Um app instalado nao e recarregado —
e aberto e deixado aberto, dias num celular e semanas num tablet. Quem nunca fechava o app
nunca via versao nova, e isso vale exatamente para quem mais depende dele.

```js
function reverVersao(){try{reg.update()}catch(e){}}
document.addEventListener('visibilitychange',function(){
  if(!document.hidden)reverVersao()});
setInterval(reverVersao,3600000);
```

`reg.update()` **nao recarrega e nao troca nada**: so pergunta ao servidor se o `sw.js`
mudou. A troca continua sendo decisao de quem usa — o botao do aviso e que manda o service
worker novo assumir, e desde a 1.0.18 ele espera o `controllerchange` em vez de recarregar
no escuro.

**Verificacao no `testa_tabelas.py`**, e ela e **estatica de proposito**: jsdom nao tem
service worker, e medir isso de verdade exigiria um navegador com dois deploys no ar. O que
a conferencia protege e o que produziu o defeito — ela exige que os tres pedacos existam (a
funcao, o `visibilitychange`, o intervalo) mais o `mostrarAviso()`. Nao prova que a
atualizacao funciona; impede que ela volte a existir so na carga, em silencio. Rodada contra
um app com o `setInterval` apagado, reprova com "o app nao repergunta a versao de hora em
hora".

### 1.0.41 — a biblioteca sincroniza entre aparelhos (05/12/2026)

O Daniel pediu "atualizacao automatica das bibliotecas dos apps" e sugeriu Telegram.
**Recusei o Telegram, e a razao e concreta:** um bot do Telegram so fala com a Bot API
usando o token **do bot**. Num app estatico servido pelo GitHub Pages esse token fica no
JavaScript, legivel por qualquer um que abra o fonte — e quem o tiver le e escreve a
biblioteca inteira. Seria desfazer pela porta da frente a protecao que o `.gitignore` e o
`empacotar.py` existem para dar.

**O que foi feito:** um **gist privado** (`public:false`, nao listado) na conta do proprio
dono, com um arquivo `d-sig-biblioteca.json`. O token e **dele**, com escopo `gist` e mais
nada, e vive **so no localStorage do aparelho**. Zero servidor, zero mensalidade, zero
segredo no repositorio.

**O formato no gist:** `{ rev, quando, aparelho, app, lib }`. O `lib` e a biblioteca
inteira — os mesmos bytes do Exportar / importar. O **`rev` e um contador que so sobe**, e
e ele que decide quem e mais novo. **Nao o relogio:** relogio de celular erra e fuso muda,
e um `quando` maior nao prova nada. O `quando` fica so para a frase do conflito.

**A regra de quem ganha** (`syncAgora`), com `SK_REV` = o `rev` que ESTE aparelho viu:

| gist | aqui | o que acontece |
|---|---|---|
| mais novo | nada mudou | puxa |
| igual | algo mudou | empurra |
| mais novo | algo mudou | **PERGUNTA** |
| igual | nada mudou | nada |

**Nao funde**, e isso e deliberado: fundir duas bibliotecas sem saber qual jogo e "o mesmo
jogo" perde edicao em silencio, que e o pior resultado possivel nesta funcao.

**A chave de aparelho.** Configurar o segundo aparelho com duas colagens (token e id do
gist) e convite a erro. Os dois viram um texto so, `btoa(token + "\n" + gist)`. **Nao e
criptografia** — e o mesmo segredo, embrulhado para nao ser lido por cima do ombro.
`syncAbrirChave` zera o `SK_REV`, e esse zero e o detalhe que importa: faz o primeiro
sincronismo **puxar** o que ja esta no gist, em vez de sobrescrever com a biblioteca
vazia do aparelho novo.

**O que NAO entra no `D`:** nem token, nem id do gist, nem `rev`. Tudo em chaves proprias
do localStorage (`CHAVE_sync_*`). Dois motivos: o `D` e o que sai no texto do
Exportar / importar, que se cola em qualquer lugar; e o portao compara o `D` contra as
tabelas do script, entao campo novo ali e campo novo no portao.

**Detalhes que custam silencio se faltarem:**
- gist grande vem **truncado** no corpo da resposta, com `raw_url` para o resto. Sem
  tratar isso, uma biblioteca de 30 MODs por jogo sincroniza pela metade e sem avisar.
- cada codigo do GitHub vira uma frase que diz **o que fazer**: 401 "refaca a chave", 403
  "o token pode nao ter o escopo gist, ou voce passou do limite", 404 "o gist foi apagado".
- `visibilitychange`, e nao so a abertura: o uso real e editar no celular, guardar o
  celular e sentar no PC — e o PC nao e reaberto, so volta a ter foco.
- o envio e **adiado 4 s** (`syncMarcar`): um MOD se edita campo por campo, e um PATCH por
  campo seria absurdo.
- `esc()` — o app nao tinha escapador de HTML. Nome de aparelho e texto de erro sao
  **conteudo**, nao marcacao, e entram escapados.

**Verificacao 35** (`ferramentas/testa_sync.js`): **dois aparelhos de verdade** — duas
janelas jsdom, cada uma com o seu `localStorage` — contra um **gist falso** que implementa
os tres verbos e devolve os mesmos codigos de erro. Um teste que dependesse da rede e do
token do dono nao rodaria no portao. Dezesseis afirmacoes, entre elas as que importam: que
o segundo aparelho **puxa** em vez de sobrescrever, que mudanca nos dois lados
**pergunta**, que o token **nao** entra no `D`, e que um 401 nao apaga nada.

Tres sabotagens foram rodadas contra o proprio app e vistas reprovar antes de a verificacao
valer: (1) a chave nao zerando o `rev` — `B ficou com 0 jogo(s)`; (2) nada sendo empurrado
— quatro afirmacoes caem; (3) o gist nascendo **publico** — o gist falso recusa com 422.

### 1.0.40 — o DIR vale no STATIC com fonte de botao (05/12/2026)

Item 5 do plano de engenharia comportamental, decidido pelo Daniel em 05/12/2026 — e
decidido **ao contrario** do que a proposta escrita dizia. A proposta era fazer o `MULT`
valer com fonte de botao. A decisao foi: *"se a fonte ALFA/GAMA é botão e não é eixo ou
gatilho, multiplicador não faz sentido. Agora, se ALFA/GAMA tem botão e o DELTA STATIC é
eixo, faz sentido BETA ter SINAL."*

Ele esta certo, e o motor concordava com ele na metade do caminho: `Estatc_Val` devolve
100 fixo para fonte de botao, porque um botao nao tem intensidade. O que estava errado
era o **sinal**:

```c
// antes
if(!Estatc_Travado(num)) { Set_Estatc_Neg(num, 0); Set_TrbSt_X(num, 0); }
```

`Executar_Estatc_Fonte` zerava o `Estatc_Neg` na borda do travamento, no ramo
`CAT_BOTAO || CAT_GATILHO`. O comentario que justificava isso dizia que "botao e gatilho
nunca sao negativos, entao aqui o sinal e sempre positivo" — verdade sobre a **fonte**,
e irrelevante sobre o **destino**. O DIR gravado no MOD era descartado em silencio, e
travar um eixo para tras com fonte de botao era impossivel. Agora:

```c
if(Get_Cond_Dir(num) == F1_DIR_NEGATIVO) Set_Estatc_Neg(num, 1);
else                                     Set_Estatc_Neg(num, 0);
```

`F1_DIR_ABSOLUTO` e `F1_DIR_POSITIVO` continuam positivos, e `dir:1` (ABS) e o que esta
gravado em todos os MODs de hoje — **impacto zero** na biblioteca sem configuracao nova.
Custo: **zero variavel**, zero bit. O DIR ja morava nos 6 primeiros bits do
`SHIFT_COND_PACK`, junto com o MULT.

**Na tela — e aqui esta a politica dos avisos, que o Daniel fixou na mesma mensagem:**
*"você terá que esconder o que não é útil e avisar sobre isso."* O `cat==='botao'` deixava
de desenhar a secao BETA inteira; agora desenha uma secao que mostra **so o `SINAL`**, e
so quando `m.tipo===1 && temEixo(m)`, mais uma frase que diz por que o `MULT` e os
limiares nao estao ali. Esconder **e** avisar, nao esconder em silencio.

E a frase de auditoria que dizia *"DELTA STATIC em eixo trava no sentido para onde o ALFA
foi empurrado"* mentia para fonte de botao e de gatilho — nao ha lado nenhum para onde
empurrar. Passou a tres ramos: sem ALFA, ALFA de eixo, ALFA de botao ou gatilho.

**Verificacao 34** (`o DIR vale no STATIC com fonte de botao`): `MOD_20` novo no molde do
portao — ALFA `SHARE` (entrada 15), STATIC, DIR NEG, destino `LX` (out18). Espera-se
`500:-100` e nada mais; rodada contra o script da 1.0.39 ela devolve `500:100`, que e a
regressao exata que ela existe para pegar. O `SHARE` nao e fonte nem gatilho de nenhum
outro MOD do molde, e o unico outro MOD que escreve o `LX` so escreve quando o `LX` fisico
passa de 20 — o roteiro deixa o `LX` em repouso.

**O que fica em aberto e nao foi feito:** o `MULT` com fonte de botao continua escondido e
o `Estatc_Val` continua devolvendo 100 fixo. Isso agora e **decidido**, nao pendente: o
Daniel disse que ali o multiplicador nao faz sentido. O §5.7 item 1 do `MANUAL.md` e o
item 5 do `COMPORTAMENTO.md` passam de "em aberto" para "decidido assim".

### 1.0.39 — a janela do segundo clique, uma e configurável (05/12/2026)

**Item 3 do plano do [`COMPORTAMENTO.md`](COMPORTAMENTO.md), aprovado pelo Daniel.** Fecha
também o item 2 do §1.6 do [`MANUAL.md`](MANUAL.md) — as duas janelas que não batiam.

Eram três números à mão, e o estudo achou os três: `TIME_SHORT_PRESS = 250` nos domínios e
no duplo-toque do touchpad, e um `300` literal dentro do `Gatilho_DUPLO_v3`. Pela **regra 4
da Parte II** do estudo — *tempo que descreve o CORPO é global; tempo que descreve a FUNÇÃO
é por MOD* — isto é um tempo do corpo, e portanto um número só.

```c
int Dc_Idx               = 2;   // 2 = 300 ms, a janela que o 2CLK sempre teve
function Dc_Janela_Ms() { ... sete valores: 200 250 300 400 500 650 800 ... }
function Dc_Abrir()      { return Dc_Janela_Ms() + get_rtime(); }
function Dc_Cfg(v)       { Dc_Idx = v; ...clamp 0..6... }
```

**O índice, e não os milissegundos:** a tabela é lida só quando uma janela **abre** (um
primeiro clique), nunca por quadro, então a chamada não pesa no laço — e assim o recurso
custa **uma variável**, não duas. 225 declarações de topo contra 224.

**O `+ get_rtime()` é o mesmo conserto da 1.0.38**, aplicado aqui: o quadro que *abre* a janela
não pode consumi-la. Medido antes, com a janela de 300: o último intervalo que ainda
disparava era **290**. E nos domínios, com 250 na tela, era **240**. Agora os sete valores
da tabela aceitam exatamente o seu número:

```
idx  tabela   ultimo que vale   primeiro que nao     dominios: ultimo que troca
0    200 ms   200 ms            210 ms               200 ms
1    250 ms   250 ms            260 ms               250 ms
2    300 ms   300 ms            310 ms               300 ms
...  (os sete, nas duas baterias: gama e dominio)
```

As duas medições vêm de baterias diferentes (`gama` e `dominio`) e dão o mesmo número — é
assim que se prova que a janela é **uma**, e não duas que por acaso coincidem.

**ONDE MORA, e por quê.** Em RAM, não em bit do registro: não é por MOD. O app a emite no
`Config_Inicial` com `Dc_Cfg(idx)`, como já faz com o BLOK e o FINALIZA. E a chamada é
emitida **sempre**, mesmo no padrão, porque ela é também a **âncora** do `Dc_Cfg` — sem uma
chamada o Zen Studio remove a função e avisa. No template avulso a mesma chamada substituiu
o `Work_A = Work_A;` que existia só para o corpo não ficar vazio: agora a linha faz trabalho
real e serve de âncora, em vez de ser um enfeite contra um aviso.

**O `TIME_SHORT_PRESS` saiu.** Não sobrou uso.

**MUDANÇA DE COMPORTAMENTO, e é de propósito:** a janela dos domínios e do touchpad passa de
240 ms efetivos para 300. Unificar significa que uma das duas muda, e a escolha foi pelo
número maior — o que ajuda a mão lenta, que é o motivo de o recurso existir. **Quem quiser o
aperto de antes escolhe 250.**

**E uma consequência que precisa ser dita:** a colisão D1/D3 do §1.6 item 1 — o duplo clique
cujo segundo aperto não é solto dispara os dois — fica **mais provável** com a janela maior,
porque há mais tempo para o segundo aperto chegar e ainda ser contado. O item 1 continua
aberto, e este recurso mexe no mesmo nervo. Está anotado lá.

**O portão ganhou a 33ª verificação**, de comportamento. O molde do portão pede **500 ms** — um valor
**não-padrão de propósito**: no padrão a verificação não distinguiria um script que respeita
o campo de um que o ignora. Com 500 pedidos, 500 alterna e 510 não. Rodada contra o script
da 1.0.38, reprova com `500 ms nao alternou: nada`.

**O fuzz NÃO pegou** — os dois hashes ficaram iguais aos da 1.0.38. Os MODs que ele sorteia não
fazem duplos cliques na fronteira da janela. É o segundo caso registrado (o primeiro foi a
1.0.35) em que 60.000 rodadas aleatórias passam por cima de uma mudança real, e é o
argumento inteiro a favor da verificação dirigida.

**O banco ganhou a ordem `J`**, que fixa a janela. Sem ela o banco só mediria o padrão, e a
tabela de sete valores ficaria sem coluna de banco — afirmação que nada confere é opinião.

**Impacto na biblioteca:** nenhum MOD precisa mudar. Os jogos existentes ganham a chave
`dcw` no padrão 2 (300 ms) pela normalização, e **nada muda sem ser pedido** — exceto a
janela dos domínios, dita acima.

### 1.0.38 — o DELAY não conta mais o quadro em que arma (05/12/2026)

**Item 2 do plano do [`COMPORTAMENTO.md`](COMPORTAMENTO.md), aprovado pelo Daniel.**

O `Delay_Passou()` armava o prazo e, **no mesmo quadro**, já descontava um `get_rtime()`
logo abaixo. Sobravam 290 ms para contar onde a tabela dizia 300. Era o único erro de tempo
do projeto: os outros 40 e poucos valores configuráveis medem +0 ms, e a regra 1 da Parte II
do estudo diz exatamente isso.

```c
if(!((Dly_Arm >> (num - 1)) & 1)) {
    Set_Dly(num, Delay_Ms(Get_Delay(num)));
    Dly_Arm = Dly_Arm | (1 << (num - 1));
    return 0;   // 1.0.38: o quadro que ARMA nao conta
}
```

Uma linha. A contagem passa a começar inteira no quadro **seguinte**, e os três valores
batem. Nada mais mudou no `Delay_Passou()` — o rearme ao sair da zona (v7i) e o `OFF` que
responde na hora continuam como estavam.

**Custo: zero variável.** 224 declarações de topo, as mesmas de antes.

**O portão ganhou a 32ª verificação**, e esta é de comportamento, no `testa_sim.py`: o L1 sobe aos 500
num MOD com DELAY de 300, e o `RY` tem de subir aos **800 exatos**. Sem tolerância — é o que
torna o teste capaz de pegar **um quadro**. Rodada contra o script da 1.0.37, reprova com
`790:100 2000:0`.

**O fuzz também pegou**, e vale registrar porque na 1.0.13 ele não pegou: o hash
`configurado` mudou de `15500262943486614634` para `3932711337276343962`, e o `avulso` ficou
igual. É exatamente o escopo certo — o molde avulso não tem DELAY, o configurado tem.

**Impacto na biblioteca:** todo MOD com DELAY configurado responde um quadro mais tarde.
Não é regressão: é o prazo que a tela sempre prometeu.

**A prosa das baterias foi atualizada em três lugares** que explicavam o erro como se ele
fosse permanente (`alfa`, `beta` e `delta`). Afirmação que descreve um defeito consertado é
tão errada quanto afirmação sem medição.

### 1.0.37 — o THR_IN sai de 0 (05/12/2026)

**Item 1 do plano do [`COMPORTAMENTO.md`](COMPORTAMENTO.md), aprovado pelo Daniel.** Regra 7
da lista de promessas: o app não pode prometer o que o aparelho não faz.

O `THR_IN = 0` é a armadilha que o estudo da §3.8 encontrou. Em eixo e em gatilho a zona
fica ativa desde o boot; o `Religa_Fonte` só religa as respostas na **borda** de entrada na
zona; sem borda, elas nunca voltam. Botão escapava porque a zona dele é "apertado".

**Cinco pontos, nenhum deles no caminho do sinal:**

```c
// menu do aparelho: desce até 1, não até 0
else if(Bt_Campo == 1) { Wz_Cond_ThrIn--; if(Wz_Cond_ThrIn < 1) Wz_Cond_ThrIn = 1; }

// e um MOD gravado com 0 se conserta ao entrar no wizard
Wz_Cond_ThrIn  = Get_Cond_ThrIn(num);
if(Wz_Cond_ThrIn < 1) Wz_Cond_ThrIn = 1;
```

No app, o `sel()` ganhou um **4º argumento: o menor índice oferecido**. Ele esconde opções
**sem mexer na indexação** — o valor gravado continua sendo o índice da lista inteira, e as
tabelas do app e do script continuam idênticas para o portão. Era isso ou fatiar o array, o
que deslocaria todos os índices e quebraria o empacotamento base 20 (`tin*20+tout`).

A normalização conserta um JSON antigo (`if(mm.tin<1)mm.tin=1`), que é onde o projeto
conserta tudo o que vem de fora. E saiu do app a frase *"o gatilho analógico conta a
qualquer força (THR_IN em 0)"*: com o `tin` sempre ≥ 1 aquele ramo ficou inalcançável, e ele
descrevia um valor que não existe mais.

**A alternativa descartada**, registrada no plano: fazer o `Religa_Fonte` tratar limiar zero
como "já na zona, religa agora". Resolve, mas mexe no caminho que **todo** MOD com ALFA
atravessa, para salvar um valor que ninguém usa.

**Custo: zero variável, zero bit, zero mudança de formato.**

**O portão ganhou uma verificação, no `testa_tabelas.py`** — o conserto é de tela e de menu,
não do caminho do sinal, então quem tem de medi-lo é o teste que compara app e script, não o
banco. Ela checa seis coisas e **reprova nas seis** contra a versão anterior: os dois
`<select>` do THR_IN, o parâmetro novo do `sel()`, a normalização, o menu, o wizard e a
frase que saiu.

**Impacto na biblioteca: 0 MOD em 140.**

### 1.0.36 — o AUTO-FIM do STATIC renova (05/12/2026)

**Só o script mudou.** O app não mudou uma linha.

Medindo o modelo do DELTA para a seção 5 do [`MANUAL.md`](MANUAL.md). O Daniel fechou o
modelo com uma regra sobre **todos** os auto-finalizadores:

> *"Ao finalizar, fazem que as fontes voltem para o estado de nova chamada e não outro
> encerramento. Se dentro da janela de tempo de encerramento vier outra chamada de ativação,
> o tempo se renova. Somente GAMA com finaliza ou ZETA EXCL que interrompe o processo dentro
> da janela de tempo de encerramento."*

Três afirmações. Medidas: a 1ª e a 3ª conferiam; a 2ª não, e só no STATIC.

```
STATIC AUTO-FIM 500 ms, 2o toque aos 300:  0:100 500:0   <- identico ao controle
TURBO por ciclos, 2o toque aos 120:        reinicia a sequencia   <- ja renovava
```

**A causa.** O relógio do auto-fim mora no `TrbSt_X` e **só acumula** `get_rtime()` por
quadro. Com a trava do STATIC já de pé, não existia evento nenhum que o zerasse — e não
existia porque a trava é posta na *entrada* da fonte, e depois disso o `Estatc_Autofim` só
conta.

**Duas correções, uma para cada fonte.**

*Com ALFA*, quem sabe que a fonte **entrou agora** é o `Religa_Fonte`: ele compara o
`Src_Acima_Fonte` da volta passada. A renovação mora lá, de graça, e **fora** do `if` do
`Resp_Off_Fonte` de propósito — renovar vale com a resposta de pé, que é justamente o caso
em que há janela correndo.

```c
if(Work_E && !((Src_Acima_Fonte >> (num - 1)) & 1)
   && Get_F1_Tipo(num) == DST_TIPO_ESTATC && Get_Estatc_Autofim(num)) Set_TrbSt_X(num, 0);
```

*Sem ALFA*, o segundo acionamento do gatilho **desligava** o MOD. O `Disparo_Unico` já
resolvia isso para o TURBO de ciclos desde a 1.0.21 — "o DELTA se encerra sozinho, logo o
gatilho só ativa" — e o STATIC com AUTO-FIM é a mesma situação. A generalização reaproveita
o predicado que já existia:

```c
function Delta_Se_Encerra(num) {
    if(Disparo_Unico(num)) return 1;
    if(Get_Fonte_Tipo(num) != FONTE_NENHUMA) return 0;
    if(Get_F1_Tipo(num) != DST_TIPO_ESTATC) return 0;
    if(Get_Estatc_Autofim(num) == 0) return 0;
    return Tem_Gatilho_Estado(num);
}
```

O `Disparo_Unico` **não** mudou: ele continua sendo o que o ramo do ZETA ASSOC chama, com a
semântica própria da 1.0.21. O `Toggle_Inst` é que passou a perguntar pelo predicado mais
largo.

**Custo: zero variável.**

**O portão ganhou a 31ª verificação.** Rodada contra o script anterior, reprova com o traço exato:
`500:100 1000:0` — a janela venceu no prazo original, sem renovar.

**Impacto na biblioteca: 0 MOD em 140.** Nenhum usa STATIC com AUTO-FIM. É correção do
modelo, e vale registrar que foi feita sabendo disso.

**O que o BLOK revelou, de graça:** medindo a afirmação 3, o BLOK dentro da janela cai aos
300, volta aos 320, e a janela de 1000 ms vence aos **1020**. Ele **congela o relógio** — o
auto-fim não avança enquanto a resposta está suspensa. Ninguém projetou isso
explicitamente; cai da decisão da `v3zm` de o BLOK suspender em vez de desmontar, e é
coerente com a definição de BLOQ. Está medido e escrito.

**Um defeito no próprio instrumento, encontrado no caminho:** o bloco do DIRECT na bateria
`delta` **não imprimia nada** desde a 1.0.35. Ele usava ALFA + TOGGLE, e com a chave
funcionando o MOD nasce ligado e o primeiro toque o **desliga** — a bateria media um MOD
desligado, nas duas linhas, e a comparação entre elas dizia "idêntico" porque as duas
estavam igualmente vazias. Reescrito. Serve de lembrete: **duas linhas que concordam podem
estar as duas erradas.**

### 1.0.35 — a chave voltou a ser chave (05/12/2026)

**Só o script mudou.** O app não mudou uma linha. Continua sem passar pelo Zen Studio nem
pelo aparelho.

O modelo do Daniel para o GAMA, em nove afirmações, foi medido uma por uma. Oito batiam.
Esta não:

> *"Quando ALFA e GAMA estão no mesmo mod, GAMA vira uma 'chave' de ativação/desativação do
> ALFA no modo alterna, ou só finaliza no modo finalizar."*

Medido antes, `ALFA CIRCLE` + `TOGGLE TRIANGLE`, o `TRIANGLE` tocado com o `CIRCLE` solto:

```
ALTERNA  0:100 150:0 300:100 450:0 600:100 750:0   <- o TRIANGLE nao fez nada
FINALIZA 0:100 150:0 300:100 450:0 600:100 750:0   <- identico
```

**Duas linhas, as duas no caminho do estado.**

A primeira, no `Gatilho_Alterna_G`, dizia que havendo ALFA o gatilho **nunca** alterna:

```c
if((Get_Fin(num) >> g) & 1) return 0;
if(Get_Fonte_Tipo(num) == FONTE_NENHUMA) return 1;   // <- esta
return 0;
```

A segunda, no `Religa_Fonte`, remarcava o `Inst_Ativa` **incondicionalmente** na borda de
entrada do ALFA. Mesmo que a primeira fosse corrigida sozinha, a chave seria desfeita na
entrada seguinte do ALFA e não manteria nada desligado. Por isso as duas vêm em par:

```c
if(!Tem_Gatilho_Estado(num)) Inst_Ativa = Inst_Ativa | (1 << (num - 1));
```

`Tem_Gatilho_Estado` é exatamente *"tem gatilho não marcado FINALIZA"*. Tendo um, o
`Inst_Ativa` pertence a ele. Marcado FINALIZA, a função devolve 0, a linha roda como sempre
e o ALFA segue sendo quem religa — a outra metade do modelo.

O `Resp_Off_Fonte` e o `Excl_Veto` continuam sendo limpos **nos dois casos**: com a chave
desligada o `Inst_Esta_Ativa` já barra a resposta, e não tocar no `Excl_Veto` deixa o
MOD_EXCL exatamente como estava.

**O nascimento não precisou de nada.** A regra `v3zc` do `Inicializar_Estado` já diz "com
fonte nasce LIGADA, sem fonte nasce DESLIGADA", e ela roda a cada troca de domínio. Então
um MOD com ALFA continua nascendo funcional e a chave só serve para desligá-lo — que é o
único arranjo aceitável para quem não quer armar nada antes de jogar.

**Custo: zero variável.**

**O portão ganhou a 30ª verificação**, e o par com a do FINALIZA é o que a torna barata: o
MOD_17 é o MOD_16 com o modo trocado e a mesma entrada, e **um só roteiro** separa os dois.
Rodada contra o script anterior, reprova com o traço exato (`500:100 600:0 1000:100
1100:0` — o ALFA ressuscitou a resposta aos 1000).

**O fuzz não pegou isto**, e vale registrar: o hash configurado não mudou. A combinação
ALFA + gatilho em ALTERNA não aparece no corpus, e é por isso que a verificação dirigida
existe.

**Impacto na biblioteca: 1 MOD em 140** — *GPs e Rally* MOD 06, "Freio de mão Rally", ALFA
no `TOUCH` com 2CLK no `R3` não marcado, onde o duplo-clique efetivamente não fazia nada.

**Em aberto**, para a seção 4 do manual: a tela oferece ALTERNA/FINALIZA e agora a escolha
importa sempre — mas ela não explica que com ALFA o modo decide *quem religa*, e sem ALFA
decide *se liga*.

### 1.0.34 — o FINALIZA com ALFA não finalizava nada (05/12/2026)

**Só o script mudou.** O app não mudou uma linha. Continua sem passar pelo Zen Studio nem
pelo aparelho.

Achado medindo o GAMA para a seção 4 do [`MANUAL.md`](MANUAL.md) na linha RAM, não relatado: a tabela
ALTERNA × FINALIZA saiu com uma coluna inteira em branco.

```
gesto      ALTERNA                FINALIZA
2CLK       cortou em 130 ms       NAO CORTOU
TOGGLE     cortou em 100 ms       NAO CORTOU
HOLD       cortou em 150 ms       NAO CORTOU
AFTER      cortou em 170 ms       NAO CORTOU
```

**A causa.** O `Aplicar_RespOff_Inst` nunca foi um "desliga": ele **sincroniza** a
supressão com o que o `Inst_Esta_Ativa` responde. Os cinco pontos em que um gatilho em
FINALIZA desliga a instância fazem sempre o mesmo par de linhas:

```c
Inst_Ativa = Inst_Ativa & (~(1 << (num - 1)));
Aplicar_RespOff_Inst(num);
```

E aí a `v7b` fechou o círculo sem que se notasse. O `Tem_Gatilho_Estado` passou a
**descontar** os gatilhos marcados FINALIZA — e com razão: um FINALIZA não liga nada, logo
não gata a instância. Só que, **havendo ALFA**, uma instância sem gatilho de estado é
*sempre ativa*. Então o `Inst_Esta_Ativa` respondia `1` no mesmo quadro, o
`Aplicar_RespOff_Inst` tomava o ramo de **limpar** a supressão, e desfazia — uma linha
depois — o desligamento que o gatilho acabara de fazer.

Duas correções certas, cada uma no seu lugar, produzindo um terceiro comportamento que
nenhuma das duas quis.

**A correção.** Não mexe na sincronização, que está certa onde é usada. Parte a função nas
suas duas metades e faz os cinco pontos do FINALIZA chamarem a metade "desligar" **direto**
— que é o que eles sempre quiseram dizer:

```c
function Resp_Off_Desligar(num) { ...o ramo else de sempre... }
function Aplicar_RespOff_Inst(num) {
    if(Inst_Esta_Ativa(num)) { ...limpa... }
    else                     { Resp_Off_Desligar(num); }
}
```

Existe um **sexto** ponto com o mesmo par de linhas: o autoencerramento do gatilho sem
ALFA, no `Run_Instance_v3`. Esse fica como está, de propósito — ali não há ALFA, a
instância não é "sempre ativa", e a sincronização já acerta. Trocar os seis seria mexer em
um que não estava quebrado.

**Custo: zero variável.** É um corte de função, não código novo.

**Consequência a registrar:** com ALFA, ALTERNA e FINALIZA agora fazem a mesma coisa — as
duas só desligam, e quem religa é a borda de entrada do ALFA. Isso não é novidade da
correção: é o que o comentário do `Gatilho_Alterna_G` já prometia (*"com ALFA -> so desliga
(o ALFA religa)"*). A opção da tela só tem efeito **sem** ALFA, onde ALTERNA é o único
caminho que existe para ligar. A tela não diz isso; está anotado em aberto para a seção 4
do manual.

### 1.0.33 — o GAMA analógico obedece ao BETA (05/12/2026)

**O script e o app mudaram.** Continuam sem passar pelo Zen Studio nem pelo aparelho.

Pedido do Daniel: *"ao colocar o R2 ou L2 nos GAMAs o BETA não se ajusta como deveria"*, e
a regra que o justifica: *"ALFA e GAMA são absolutamente a mesma coisa. Só deixam de ser a
mesma coisa quando estão atuando juntas."*

Medido antes de mexer, o mesmo `L2` com o mesmo BETA escrito nos dois campos:

| campo escrito | como ALFA em L2 | como GAMA em L2 |
|---|---|---|
| MULT x0.5, L2 em 20 / 50 / 100 | 10 / 25 / 50 (ganho) | 50 / 50 / 50 (amplitude) |
| THR_IN 50, L2 em 5 | não responde | **liga** (e liga com L2 = 1) |
| janela 20 a 60, L2 em 80 | sai da zona, cai | fica ligado |

A causa: o gatilho não enxerga a força, só o zero/não-zero. E o `THR_IN` estava **gravado**
no registro e nunca consultado.

#### O que mudou no motor

Três pontos de passagem, e só eles: `G_Ler`, `G_Press` e `Gat_Zona_Abrir`.

- `Gat_Zona_Abrir(num)` roda no **alto** do `Run_Instance_v3`, antes de qualquer retorno
  antecipado. No alto de propósito: se a máscara fosse escrita no fim, um retorno pelo
  `Ent_Trava` deixaria a borda velha de pé e o gatilho dispararia na volta seguinte.
- `G_Ler` devolve 0 fora da zona — o gatilho não vê nível nenhum.
- `G_Press` usa a **borda da zona** em vez da borda física. Não dá para usar `event_press`:
  ele dispara em "valor != 0", e o que interessa é "entrou na zona".
- Só vale **sem ALFA**. Havendo ALFA o `Gat_Zona` sai FALSE e nada muda — o que o banco já
  media antes desta versão.

**Custo: nove inteiros, nenhum por MOD.** Duas das nove são máscaras por MOD (bit `num-1`),
e são **duas** porque a borda depende do limiar daquele MOD e porque um MOD pode ter
gatilhos nos dois analógicos — o MOD_07 do GPs e Rally e o MOD_11 do GTA VI fazem isso
hoje. Com a saída de `Pipe_Raw` e `Pipe_Thr`, o saldo é de sete.

#### A regra da zona passou a existir uma vez

`Zona_Thr(v, lo, hi)` — os três ramos (sem teto, janela, janela invertida) saíram de dentro
do `Zona_Ativa_Fonte` para uma função com parâmetros, que a fonte e os gatilhos chamam. Com
dois usos, duas cópias divergiriam; com uma função, não há o que divergir.

#### O que mudou na tela

O app ganhou `catBeta(m)`, que olha **o MOD** e não só a fonte: sem ALFA e com GAMA
analógico, a categoria é `gatilho-sem-alfa` e o painel mostra `MULT`, `SINAL`, `THR_IN` e
`THR_OUT`. O menu do aparelho ganhou a categoria `CAT_GAT_SA` com as mesmas quatro linhas,
e o remapa de campo vive em um lugar só (`Bt_Campo`), porque a ordem da tela (MULT, SINAL,
THR_IN, THR_OUT) não é a ordem dos campos no registro (MULT, THR_IN, THR_OUT, DIR).

#### O que NÃO mudou, e por quê

O `MULT` continua sendo **amplitude** no caso sem ALFA, não ganho. Os 6 MODs da biblioteca
afetados são todos `STATIC` com `MULT x1.0`: transformar o MULT em ganho faria a resposta
seguir a força e um STATIC deixaria de ser estático. É também o que o próprio modelo do
Daniel diz do caso sem fonte — *"a multiplicação e a direção é o próprio DELTA que assume
para si"*.

### 1.0.32 — os eixos do touchpad são eixos (04/12/2026)

**O script e o app mudaram.** Continuam sem passar pelo Zen Studio nem pelo aparelho.

Pedido do Daniel na análise do BETA: *"Quando o ALFA possui Eixos ou FINGERS (eixos dos
touch) as condições do BETA devem ser as mesmas."*

O que havia era uma categoria `CAT_TOUCH` que dava ao `TOUCH_X`/`TOUCH_Y` **só o MULT**. E
ela nunca descreveu o que o motor fazia. Medido antes de mexer, com destino `RY` e as
entradas 30, 80, −80:

| fonte | sem condição | THR_IN 50 | DIR POS | DIR NEG |
|---|---|---|---|---|
| `TOUCH_X` (antes) | 30, 80, −80 | **0**, 80, −80 | 30, 80, **−80** | 30, 80, −80 |
| `LY` (um eixo) | 30, 80, −80 | **0**, 80, −80 | 30, 80, **0** | **0**, **0**, −80 |

A linha do THR_IN é igual: o `Zona_Ativa_Fonte` sempre aplicou os dois thresholds ao touch,
porque ele cai no ramo comum e não no de botão. **A única diferença real era o DIR** — e a
tela, que prometia "SOMENTE_MULT", prometia menos do que o motor já entregava.

A `EIXOS` do app sempre listou `TOUCH_X` e `TOUCH_Y`. Quem os tirava de `'eixo'` era a linha
imediatamente **acima** do `indexOf`, no `catFonte`. O conserto é tirar essa linha, e no
script mandar o `Get_Fonte_Categoria` devolver `CAT_EIXO` para os dois.

Com isso o `CAT_TOUCH` ficou sem uso e **saiu inteiro**: o `define`, o ramo do `Bt_Max`, a
tela própria do OLED e a `const string F1_SOMENTE`, que só aquela tela usava. Uma categoria
a menos para manter em dois lugares.

**Nenhum dos 140 MODs da biblioteca usa `TOUCH` como fonte**, conferido antes da mudança.
Nada configurado muda de comportamento; o que muda é o que o app passa a oferecer.

Medido depois, as quatro linhas de `TOUCH_X` ficaram **idênticas** às de `LY`.

### 1.0.31 — todo tempo em milissegundos, e a tela parou de ter cópia própria (04/12/2026)

**O script mudou.** Continua sem passar pelo Zen Studio nem pelo aparelho.

O pedido do Daniel foi de **notação**: padronizar os nomes dos tempos, tudo em
milissegundos, nas duas linhas. Executando, apareceu que padronizar a notação permitia
padronizar a **fonte**, que vale muito mais.

#### O que havia: duas cópias de cada tempo

Cada tabela de tempo existia **duas vezes** no script:

| o número | o texto |
|---|---|
| `Trb_Tempo_Ms(idx)` | `TRBT_0..7` |
| `Trb_Lat_Ms(idx)` | `LATT_0..15` |
| `Afim_Ms(idx)` | `AFIM_0..11` |
| `After_Ms(idx)` | `AFT_0..7` |

O motor lia a função; a tela lia a string. São 44 `const string` e quatro escadas de
`print` cuja única razão de existir era mostrar na tela o que a função já sabia.

E o comentário que ficava em cima delas registrava o custo: *"os rotulos TEM de bater com
as tabelas (...) foi esquecer isso que fez a tela mentir na v3zc"*. Pior, **o portão não
alcançava isso**: ele compara a tabela do *app* com a função do *script*, e a string do
OLED não entra nessa comparação. Ela podia divergir das duas em silêncio, e já divergiu.

#### O que ficou: uma função

```c
function Print_Num_Ms(x, y, n) {
    if(n <= 0) { print(x, y, 0, 1, BTN_NENHUM[0]); return; }
    Pnm_X = x;
    if(n >= 1000) { Print_Digito(Pnm_X, y, n / 1000);                      Pnm_X = Pnm_X + 6; }
    if(n >= 100)  { Print_Digito(Pnm_X, y, (n / 100) - ((n / 1000) * 10)); Pnm_X = Pnm_X + 6; }
    if(n >= 10)   { Print_Digito(Pnm_X, y, (n / 10) - ((n / 100) * 10));   Pnm_X = Pnm_X + 6; }
    Print_Digito(Pnm_X, y, n - ((n / 10) * 10));
    print(Pnm_X + 6, y, 0, 1, MS_L[0]);
}
```

As sete chamadas passaram a ser `Print_Num_Ms(x, y, Trb_Lat_Ms(idx))` e companhia. **O
número que a tela mostra é o número que o motor usa.** Não há o que divergir.

O `n <= 0` virando `---` cobre o OFF do LAT, do AUTO-FIM e do DELAY. Nas outras tabelas o
menor valor é 30 ms, então o zero nunca aparece por engano — conferido, não suposto.

#### Pnm_X, e por que não Work_N

As `Work_*` são rascunho compartilhado, e este arquivo já perdeu uma linha de tela **duas
vezes** por causa disso: a v3zb apagou a linha seguinte e o B15 da v7j veio do mesmo
lugar. O `Print_Hphold_Tempo` antigo usava `Work_C` e `Work_D`, e havia **quatro
comentários** espalhados pelo arquivo avisando disso e organizando o desenho em volta
dele — campo 1 desenhado por último, tipo e posição passados por parâmetro.

`Print_Num_Ms` é chamada de dentro das mesmas funções de desenho, e agora de mais lugares
que antes. Uma variável própria custa 1 das 1.024 e fecha a porta. Os quatro comentários
foram atualizados: a prática de passar por parâmetro fica — custa nada e não depende de a
próxima função a entrar ali se comportar —, mas a ameaça específica que a justificava não
existe mais, e comentário que descreve um perigo extinto é o começo da próxima confusão.

#### Larguras, conferidas antes e não depois

O maior valor que chega à tela é 4000 (HOLD e AUTO-FIM): 4 dígitos de 6 px mais `ms` de
14 px = **38 px**. Do x mais à direita que existe, 80 (o AUTO-FIM, no sub-cursor 4 do
DELTA), termina em **118** — dentro dos 128. O formato `D.DDs` antigo ocupava 28 px;
cresceu 10 e ainda cabe.

É a conta que a v7i já teve de fazer uma vez, quando o `FINALIZA` em x=75 terminava em 131
e o "A" saía da tela.

#### A verificação de notação

A de valores não serve aqui: `1.0s` e `1000ms` valem o mesmo e passariam iguais. O que
mudou é o que a **pessoa lê** — e agora também o que o aparelho imprime, já que
`Print_Num_Ms` só sabe escrever `Nms` ou `---`.

Toda entrada das seis tabelas tem de casar com `^\d+ms$`, `---` ou `OFF`. A `THOLD` é
gerada por laço, não é literal: em vez de reproduzir a regra aqui — o que seria uma
terceira cópia, de novo —, a verificação **executa o próprio laço do app** com o node.

Quatro sabotagens, todas reprovaram: `1.0s` de volta na TPASSO, `2.0s` na TAFTER, `4.00s`
na TAFIM, e a THOLD voltando a ser gerada em segundos.

#### Custo, que desta vez é negativo

| | 1.0.30 | 1.0.31 |
|---|---:|---:|
| fonte publicada | 198.224 B | **194.770 B** (−3.454) |
| funções | 312 | **308** |
| `const string` | 253 | 208 |
| variáveis | 512 | 513 |

Pela reta, ~53.123 compilados (81,1%); pela razão, ~53.055 (81,0%). As duas estimativas
praticamente se encontram aqui, perto do ponto onde a 1.0.16 foi medida de verdade — é
longe deste tamanho que elas se separam.

### 1.0.30 — o AUTO-FIM ganhou tabela própria (03/12/2026)

**O script mudou.** Continua sem passar pelo Zen Studio nem pelo aparelho.

Mesma mudança da **D-Sig RAM 1.0.8**, feita aqui pela regra de paridade: os tempos do
AUTO-FIM do STATIC passam a ser `50 100 250 500 1000 1500 2000 2500 3000 3500 4000` ms.
Com o `---`, são 12 valores, e os bits do campo comportam 16.

#### O que estava errado era reusar os VALORES, não os bits

Na 1.0.29 o AUTO-FIM nasceu reusando a `Trb_Lat_Ms`. Para os **bits** o argumento vale e
continua valendo: os dois campos moram em SPVAR_C 18-21 e o que os distingue é o tipo do
DELTA, que já era consultado. Mas a Latência mede o intervalo *entre disparos* de um TURBO
— dezenas de milissegundos — e o AUTO-FIM mede *quanto tempo um destino fica travado* —
segundos. Com teto de 750 ms, era um pulso, não um prazo.

Custou `Afim_Ms`, `Print_Afim_Val`, doze `const string` e **nenhum bit**.

#### Por que nesta linha isso também não mexe na EEPROM

Aqui há persistência, então a pergunta é obrigatória: trocar uma tabela reinterpreta todo
índice já gravado, e há índices gravados em aparelho. Duas razões para estar seguro, e as
duas foram conferidas antes de mexer:

- **O selo não muda.** Ele é FNV-1a sobre o *modelo* do app (`JSON.stringify(j.mods)` mais
  o nome), não sobre os bits. Trocar o que um índice **significa** não altera o JSON dos
  MODs, logo nenhum jogo é marcado como alterado e nenhum `Config_Inicial` é forçado.
- **Não existe aparelho com AUTO-FIM gravado.** O recurso entrou na 1.0.29, publicada hoje
  e ainda não compilada. E na biblioteca real os 11 MODs STATIC estão todos em `---`.

#### O cursor e o MOD que troca de tipo

A tela do DELTA tem dois trechos sobre o mesmo `Wz_Turbo_Lat`: o do TURBO, onde ele é
Latência e vai até 15, e o do DIRECT/STATIC (sub-cursor 4, a quinta linha), onde é AUTO-FIM
e agora para em **11**. Só o segundo mudou.

O `Wz_Turbo_Lat` é carregado de `Get_Turbo_Lat(num)` seja qual for o tipo, então um MOD que
era TURBO com Latência 15 e vira STATIC chega com 15, fora da tabela nova. Por isso
`Afim_Ms` e `Print_Afim_Val` são totais: o último ramo é `>= 11`, não `== 11`.

#### O portão não sabia que havia um par novo

A verificação de tabelas compara app e script valor por valor, e existe exatamente para
pegar divergência de tabela. Na linha RAM ela passou **verde** na primeira rodada depois da
mudança, porque a lista de pares é escrita à mão e `TAFIM`/`Afim_Ms` não estava nela —
tabela nova entrando nos dois lados ao mesmo tempo não tem como ser vista por uma lista
estática. O par entrou nas duas linhas, com quatro sabotagens provadas em cada:

| sabotagem | o que reprovou |
|---|---|
| o app muda `2.00s` para `2.50s` | `idx 7: app 2500 ms, script 2000 ms` |
| o script muda `1000` para `1200` | `idx 5: app 1000 ms, script 1200 ms` |
| o app perde o último valor | `app tem 11 valores, script tem 12` |
| o `Estatc_Autofim` volta a `Trb_Lat_Ms` | 6 reprovações no `sim/autofim.c` |

### 1.0.29 — o auto-finalizador do STATIC (03/12/2026)

**O script mudou.** Continua sem passar pelo Zen Studio nem pelo aparelho.

O mesmo recurso que entrou na **D-Sig RAM 1.0.6**, pedido para as duas linhas. O STATIC
travava até que algo o desligasse; agora ele pode ter um prazo próprio. O padrão é
desligado, e a regra dentro da janela é a mesma dos outros tempos do projeto: cada
acionamento renova o prazo em vez de ser ignorado ou de encerrar antes.

#### Não custou um bit nem uma variável, e isso foi conferido antes de escrever

Não havia onde pôr um campo novo. A saída foi reusar o que num STATIC é lixo:

| recurso | dono original | por que sobra no STATIC |
|---|---|---|
| bits 18-21 do SPVAR_C | `LAT` do TURBO | `Get_Turbo_Lat` só é lido em `Executar_Turbo_Fonte` e `Disparo_Unico`, ambos atrás de `DST_TIPO_TURBO` |
| `DS_TrbSt_X_nn` | cronômetro do TURBO | fora do TURBO só é tocado por um `Set_TrbSt_X(num, 0)` no `Aplicar_RespOff_Inst` — que é o zerar certo ao finalizar |

**Nesta linha havia uma pergunta a mais, e ela foi a primeira a ser respondida: a EEPROM.**
Um contador que rodasse a cada volta do `main` e gravasse em memória persistente mataria o
aparelho. Conferido: `DS_TrbSt_X_nn` é `int` comum, e `Set_Spvar_C` só mexe nos espelhos em
RAM — o único `set_pvar` do script está numa função de persistência, chamada
explicitamente. O auto-fim não toca a EEPROM.

Os acessores são casca sobre os mesmos bits, de propósito, para que não exista uma segunda
representação do mesmo campo:

```c
function Get_Estatc_Autofim(num)    { return Get_Turbo_Lat(num); }
function Set_Estatc_Autofim(num, v) { Set_Turbo_Lat(num, v); }
```

#### A armadilha: os 11 STATIC da biblioteca já tinham valor ali

O `modVazio()` do app põe `lat: 4` em **qualquer** MOD, e o `spvars()` gravava esses bits
sem olhar o tipo. Medido na biblioteca real antes de publicar: dos 11 MODs STATIC, **dez
chegavam com 4** (40 ms) e um com 2. Publicar o auto-fim sem guarda teria feito os onze
começarem a se soltar sozinhos.

**E aqui a EEPROM voltou, agora como salvação.** Nesta linha ela guarda o que foi ajustado
no aparelho, e quem a protege é o **selo** — que é um hash FNV-1a de
`JSON.stringify(j.mods) + j.nome`, ou seja, do **modelo** do app, não dos bits. Acrescentar
o campo `autofim` muda o selo de todo jogo, então gravar a 1.0.29 faz o `Config_Inicial`
rodar e reaplicar a configuração do app por cima da EEPROM. É assim que os zeros chegam ao
Cronus em vez de os 4 antigos sobreviverem. Se o selo não cobrisse o modelo, este porte
exigiria uma migração.

Os bits viraram **um campo por tipo** em quatro lugares — `spvars()` e `deSpvars()` no app,
`Commit_Wz_Tipo` no script e o `decodifica.py` da bancada:

```js
C|=((m.tipo===2?m.lat:(m.tipo===1?m.autofim:0))&15)<<18;
```

#### A suposição errada, herdada da linha RAM

O STATIC **sem ALFA** escreve por `Estatc_Escrever_Dst_Val(...)` e dá `return` ainda dentro
do ramo `FONTE_NENHUMA`: nunca chega em `Executar_Estatc_Fonte` e nunca acende
`Estatc_Travado`. Daí os dois modos do `Estatc_Autofim(num, modo)`: o modo 0, com ALFA,
solta a trava e levanta o teto; o modo 1, sem ALFA, tira o bit do `Inst_Ativa` e chama
`Aplicar_RespOff_Inst`. O caminho de saída é diferente porque o caminho de entrada é
diferente. Na linha RAM isso só apareceu quando a conferência reprovou.

#### A tela: cinco itens em quatro linhas

Aqui o DIRECT/STATIC tem **quatro saídas** (na linha RAM são duas), e essa é a única tela
do script que **não desenha o rodapé** — foi assim que as quatro linhas em 14/26/38/50
couberam, com a última indo a ~60. Não há onde pôr uma quinta: os 64px acabam ali.

Então a tela passou a **rolar**, mantendo as quatro visíveis e deslizando uma — o mesmo
que a 1.0.28 fez com a tela do GAMA. O ajustador de janela de quatro linhas que ela criou
era idêntico ao que isto precisava, então ele deixou de ser "do GAMA": virou
`Ajust_Scr_4L`, e as duas telas o usam. Duas funções iguais seriam duas verdades a manter.
O `Print_Dst4_Row` guarda o índice porque a tela agora pede `Wz_ScrTop + 3`, que chega a 4.

#### O portão foi a 28, e a 28ª foi escrita porque as 27 passaram

Com o recurso pronto o portão fechou verde **com os dois hashes de comportamento
inalterados** — nenhuma das 27 tocava no auto-fim. Portão que não pode reprovar não prova
nada, então `sim/autofim.c` entrou: monta dois MODs **na EEPROM simulada** (como o
`beta.c`), com valores gerados pelo `spvars()` do próprio app, e mede subida, prazo,
renovação e o OFF.

Provado contra três sabotagens: tirar a chamada do ramo sem ALFA → 5 reprovações; quebrar
o `---` → 2; e fazer o app voltar a gravar `m.lat` num STATIC → os 11 MODs da biblioteca
reaparecem com prazo, e o ida-e-volta do importador devolve um `autofim` de 40 ms que
ninguém configurou.

**Um defeito achado de passagem:** o `empacotar.py` não listava o `sim/gama.c`, criado na
1.0.28. O pacote sairia sem ele e o portão não rodaria de dentro da cópia — que é a única
coisa que faz aquela ferramenta valer. Corrigido junto, com o `autofim.c`.

### O que continua em aberto, e não impede nada

0. **Deletar um MOD grava dezenas de SPVARs numa única volta do `main`.** Medido no
   simulador com 20 MODs: **57 gravações numa volta** ao deletar o MOD_01, 49 ao deletar
   o MOD_05. O boot foi diferido para uma instância por volta exatamente porque 64
   gravações seguidas no `init` travavam o aparelho. A deleção funciona em hardware
   desde a 1.0.10 (com 17 MODs), então o `main` tolera o que o `init` não tolerava — mas
   ninguém mediu o teto. O caminho, se um dia travar: o `Compact_Pos` só mexer na RAM e a
   gravação sair pelo `Boot_Persistir`. Não foi feito aqui porque muda a persistência e
   só o aparelho valida isso.

1. **Por que a VM rodou a 16,1 ms numa sessão de 27/09.** Não se sabe,
   não é reproduzível, e o script não mede a própria velocidade. O
   sintoma e como conferir estão na seção do relógio.
2. **O teto de 20 MODs.** A EEPROM fecha em 64 de 64 palavras. Os 5 bits
   do selo (encurtar o hash de 29 para 24 bits) são a **única reserva**
   de memória persistente que resta — e ficam reservados de propósito,
   porque foi fechar a EEPROM sem ninguém decidir que fecharia que
   deixou o ZETA sem casa em primeiro lugar.

### Antes de mexer em qualquer coisa

```
python3 ferramentas/embutir.py
```

Ele audita a estrutura **e** roda o portão de comportamento: 28
verificações, cada uma conferida contra uma sabotagem deliberada. Se
fechar, não publicou nada.
