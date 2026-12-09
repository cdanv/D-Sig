#!/usr/bin/env python3
"""O PORTAO DE COMPORTAMENTO. Roda o script no simulador antes de publicar.

POR QUE ISSO EXISTE: o embutir.py audita ESTRUTURA — bytes identicos, nenhum comentario,
ancoras de pe, init limpo, arte fora das faixas de texto. Nada disso executa o script. O
simulador em ../sim (transpilador GPC->C, runtime, harness, fuzzer) existia desde 23/09 e
PAROU DE COMPILAR no dia em que o const image entrou no script — e ninguem percebeu,
porque nenhuma etapa o chamava. Tres versoes foram publicadas sobre uma rede desligada.

O QUE ELE GARANTE, falhando em vez de deixar publicar:
  1. o .gpc avulso transpila, compila e sobrevive a 60.000 voltas de fuzz;
  2. o script GERADO PELO APP, a partir do template que esta sendo publicado, idem;
  3. o TURBO do MOD_11 do molde sai 150/50/150/50/150/50/250 ms — os mesmos numeros
     que o PLOT do Device Monitor mediu no hardware (149,8/50,1 ms);
  4. o DELETAR? da lista exige 1000 ms de TRIANGLE, nem mais nem menos.

O 3 e o 4 sao os unicos numeros deste projeto que foram medidos em hardware E em
software e deram igual. Sao eles que ancoram o resto.

O HASH DO FUZZ nao e portao, e tripwire: ele muda em qualquer alteracao de comportamento,
intencional ou nao, e cabe a quem publica olhar e reconhecer. Fica registrado em
sim_hash.json por versao.

uso: python3 testa_sim.py <script.gpc> <index.html> [versao]
     e devolve 0 se tudo passou, 1 se algo reprovou.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

def _acha_sim():
    """O simulador fica em ./sim no repositorio e em ../sim na bancada. Procurar nos dois
    e dizer onde achou e mais honesto que fixar um caminho e quebrar no outro."""
    _aqui = os.path.dirname(os.path.abspath(__file__))
    for _c in ('sim', os.path.join('..', 'sim')):
        _p = os.path.abspath(os.path.join(_aqui, _c))
        if os.path.isfile(os.path.join(_p, 'gpc2c.py')):
            return _p
    raise SystemExit('  ERRO: nao achei o simulador (gpc2c.py) em ./sim nem em ../sim')


SIM = _acha_sim()
AQUI = os.path.dirname(os.path.abspath(__file__))
REG = os.path.join(AQUI, 'sim_hash.json')
CFG = os.path.join(AQUI, 'sim_cfg.json')
# OS DOIS MOLDES, e por que sao dois.
#
# O sim_cfg.json e SINTETICO: sai do gera_molde.py, que declara 34 itens de cobertura e
# reprova se perder um. Ele usa ZETA, FIN e BLOK ao mesmo tempo, entao NUNCA produz funcao
# orfa — logo nao consegue reprovar na verificacao de funcao orfa, e molde que nao consegue
# reprovar nao prova nada. Por isso o molde VAZIO existe: ELE e o que reprova ali.
#
# (Era o Mad Max da biblioteca do Daniel. Trocar revelou tres defeitos nos testes; esta
#  no LEIAME, em "O molde do portao virou sintetico".)
CFG_VAZIO = os.path.join(AQUI, 'sim_cfg_vazio.json')
GERA = os.path.join(AQUI, 'sim_gera.js')
DOM = os.path.join(AQUI, 'testa_dom.js')
TAB = os.path.join(AQUI, 'testa_tabelas.py')
A11Y = os.path.join(AQUI, 'testa_a11y.js')
SYNC = os.path.join(AQUI, 'testa_sync.js')
VERIF = os.path.join(AQUI, 'verificar_gpc.py')

# O MOD_11 do molde: 2CLK no CROSS dispara TURBO no CROSS com tmp=[4,4,4,5]
# (150,150,150,250 ms) e lat=5 (50 ms). CROSS e o indice 6 no gpcrt.h.
# O gera_molde.py declara esse MOD como INTOCAVEL: e o unico numero do projeto medido no
# aparelho, e mexer nele cega a ponte entre o simulador e o Cronus.
CROSS = 6
TURBO_ESPERADO = [150, 50, 150, 50, 150, 50, 250]
TRI_ESPERADO = 1000

# O slot que o teste do ZETA deleta. O MOD_05 do molde fica no meio, carrega EXCL e ASSOC
# proprios, e tem MODs com relacao acima e abaixo dele — o gera_molde.py garante isso em
# "ZETA antes do slot 5" e "ZETA depois do slot 5". Deletar um slot sem relacao nenhuma
# nao remaneja nada e aprova vazio.
ZETA_SLOT = 5

# Mover o MOD do slot 3 para o 9 com L2+BAIXO: atravessa a faixa 3..9, onde o molde
# concentra relacoes de proposito ("ZETA na faixa 3..9"), entao mexe em varios slots de
# uma vez em vez de passear por cima de slots vazios.
ZETA_TROCA = (3, 9)

# A CHAVE DO BUG CONHECIDO. Enquanto False, o teste do ZETA DEVE reprovar: ele documenta
# um defeito real e nao pode barrar a publicacao da 1.0f, que ja esta no ar com ele.
# Quando o conserto entrar (1.0g), isto vira True e o teste passa a ser barreira dura.
#
# Se ele passar com a chave em False, alguma coisa consertou o bug sem ninguem pedir, e
# isso tambem e noticia — o portao avisa alto e nao barra.
ZETA_CONSERTADO = True

falhas = []
notas = []


def passo(nome, ok, detalhe=''):
    notas.append((nome, ok, detalhe))
    if not ok:
        falhas.append(nome)
    print(f'  [{"ok " if ok else "FALHOU"}] {nome}' + (f'   {detalhe}' if detalhe else ''))
    return ok


def passo_xfail(nome, ok, detalhe=''):
    """Teste de bug conhecido: hoje DEVE reprovar, e reprovar nao barra."""
    notas.append((nome, True, detalhe))
    if ok:
        print(f'  [!!!!!!] {nome}: PASSOU, e nao deveria.')
        print(f'          O bug conhecido parece consertado. Confirme e vire '
              f'ZETA_CONSERTADO=True.')
    else:
        print(f'  [xfail] {nome}   {detalhe}')
        print(f'          reprovou como esperado — e o bug conhecido do ZETA, '
              f'documentado no LEIAME.')
    return ok


def acha_node(pacote):
    """Procura um node_modules que contenha o pacote. Em vez de depender implicitamente
    de um diretorio alheio — que foi como o simulador ficou orfao — o portao procura,
    declara onde achou, e diz o nome do que falta.

    O jsdom e o playwright podem morar em lugares DIFERENTES: foi o que fez a conferencia
    de acessibilidade ser 'pulada' em silencio na primeira vez. Os dois caminhos entram
    no NODE_PATH."""
    cands = [AQUI, os.path.join(AQUI, '..', 'teste'), os.path.join(AQUI, '..')]
    g = _npm_global()
    if g:
        cands.append(os.path.dirname(g))
    for base in cands:
        nm = os.path.abspath(os.path.join(base, 'node_modules'))
        if os.path.isdir(os.path.join(nm, pacote)):
            return nm
    return None


_NPMG = []


def _npm_global():
    """Onde o npm instala pacotes globais. Perguntado a ele, nao adivinhado por HOME —
    o HOME deste processo pode nao ser o de quem instalou."""
    if _NPMG:
        return _NPMG[0]
    try:
        r = subprocess.run(['npm', 'root', '-g'], capture_output=True, text=True, timeout=30)
        p = r.stdout.strip()
        _NPMG.append(p if r.returncode == 0 and os.path.isdir(p) else None)
    except Exception:
        _NPMG.append(None)
    return _NPMG[0]


JSDOM = acha_node('jsdom')
PLAYW = acha_node('playwright')
NODEP = os.pathsep.join([p for p in (JSDOM, PLAYW) if p])


def roda(cmd, entrada=None, cwd=None, limite=180):
    env = dict(os.environ)
    if NODEP:
        env['NODE_PATH'] = NODEP
    try:
        return subprocess.run(cmd, input=entrada, capture_output=True, text=True,
                              cwd=cwd or SIM, timeout=limite, env=env)
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(cmd, 124, '', f'TIMEOUT apos {limite}s')


def constroi(gpc, nome, tmp):
    """Transpila e compila os tres executaveis. Devolve (ok, detalhe)."""
    c = os.path.join(tmp, nome + '.c')
    r = roda([sys.executable, os.path.join(SIM, 'gpc2c.py'), gpc, c])
    if r.returncode != 0:
        return False, 'transpilar: ' + (r.stderr.strip().split('\n')[-1] if r.stderr else '?')
    exes = {}
    for prog in ('harness', 'fuzz', 'tri', 'zeta', 'mig', 'beta', 'gama', 'autofim', 'tela'):
        fonte = os.path.join(SIM, prog + '.c')
        if not os.path.exists(fonte):
            return False, f'{prog}.c nao existe em ../sim'
        exe = os.path.join(tmp, f'{nome}_{prog}')
        r = roda(['gcc', '-w', '-Werror=implicit-function-declaration',
                  '-O1', f'-I{SIM}', '-o', exe, fonte, c])
        if r.returncode != 0:
            return False, f'gcc {prog}: ' + (r.stderr.strip().split('\n')[0] if r.stderr else '?')
        exes[prog] = exe
    return True, exes


def mede_turbo(exe):
    """Duplo clique no CROSS e le as transicoes da saida. Devolve a lista de duracoes."""
    roteiro = '300 6 100\n350 6 0\n420 6 100\n470 6 0\nEND 3000\n'
    r = roda([exe, str(CROSS)], entrada=roteiro)
    if r.returncode != 0:
        return None, 'harness saiu ' + str(r.returncode)
    tr = []
    for lin in r.stdout.split('\n'):
        m = re.match(r'\s*(\d+)\s+out\d+=(-?\d+)', lin)
        if m:
            tr.append((int(m.group(1)), int(m.group(2))))
    # O TURBO comeca depois do segundo clique (t=420). Pega dali em diante.
    tr = [t for t in tr if t[0] >= 420]
    dur = [tr[i + 1][0] - tr[i][0] for i in range(len(tr) - 1)]
    return dur, ''


# ---------------------------------------------------------------------------
GPC = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(AQUI, 'D-Sig.gpc')
APP = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.join(AQUI, 'index.html')


def _versao_do_gpc(p):
    """A versao sai do PROPRIO script quando o embutir.py nao a passa.

    Era '?' nesse caso, e o '?' ia para o sim_hash.json como se fosse uma versao: ele
    virava o '_ultimo', e a rodada seguinte comparava 'inalterado desde a ?'. Uma rodada
    a mao apagava a linha de base do tripwire — o vigia perdia a memoria por ser
    consultado. O DS_VERSAO esta no arquivo que estamos testando; e so ler.
    """
    try:
        m = re.search(r'DS_VERSAO\s*=\s*"([^"]+)"', open(p, encoding='utf-8').read())
        if m:
            return m.group(1)
    except Exception:
        pass
    return '?'


VERSAO = sys.argv[3] if len(sys.argv) > 3 else _versao_do_gpc(GPC)

print(f'  simulador: {SIM}')

# AS DEPENDENCIAS SE CONFEREM ANTES, E O PORTAO PARA AQUI SE FALTAR UMA.
#
# Antes disto a falta do jsdom era registrada como uma reprovacao e o portao SEGUIA —
# e duas verificacoes depois estourava com `FileNotFoundError: 'node'`, um traceback de
# dez linhas no lugar de "instale o Node". A seguranca funcionava (nada era publicado),
# mas a mensagem nao dizia o que fazer. Apareceu na primeira vez que o portao rodou
# numa maquina que nao a minha, e e o mesmo defeito que eu vinha consertando na
# documentacao: a ferramenta sabia o problema e nao contava.
#
# E CONFERIR A VERSAO, NAO SO A EXISTENCIA. O apt do Ubuntu 24.04 entrega Node 18, e o
# jsdom e o playwright atuais exigem 20+. Instalado nao e o mesmo que utilizavel: a
# primeira versao desta guarda achou os tres e liberou o portao, que entao reprovou com
# "Node.js v18.19.1" numa verificacao de comportamento — como se o SCRIPT tivesse
# defeito, quando o defeito era do ambiente. Guarda que confere presenca e nao
# capacidade empurra o erro para a frente e o disfarca.
NODE_MIN = 20
_falta = []
_node = shutil.which('node')
if not _node:
    _falta.append('node 20+    -> nao instalado (veja a nota abaixo)')
else:
    try:
        _v = subprocess.run([_node, '--version'], capture_output=True, text=True,
                            timeout=20).stdout.strip().lstrip('v')
        _maior = int(_v.split('.')[0])
        if _maior < NODE_MIN:
            _falta.append(f'node 20+    -> voce tem a {_v}; o jsdom e o playwright '
                          f'exigem {NODE_MIN}+')
    except Exception as _e:
        _falta.append(f'node 20+    -> nao consegui ler a versao ({type(_e).__name__})')
if not shutil.which('gcc'):
    _falta.append('gcc         -> sudo apt install build-essential')
if not JSDOM:
    _falta.append('jsdom       -> sudo npm i -g jsdom')
if not PLAYW:
    _falta.append('playwright  -> sudo npm i -g playwright && npx playwright install chromium')
if _falta:
    print('\n  O portao precisa destas ferramentas, e elas nao estao instaladas:\n')
    for _f in _falta:
        print(f'    {_f}')
    print('\n  O Node do apt do Ubuntu 24.04 e a 18, velha demais. O caminho que nao')
    print('  mexe no sistema e o nvm, que instala por usuario e sem sudo:')
    print('    curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.1/install.sh | bash')
    print('    exec $SHELL -l && nvm install 22')
    print('    npm i -g jsdom playwright && npx playwright install chromium')
    print('\n  (o `npx playwright install` vai SEM sudo: ele baixa o Chromium para o seu')
    print('   ~/.cache, que e onde o teste procura. Com sudo iria para a pasta do root.)')
    print('\n  => PORTAO FECHADO: dependencia ausente. Nada foi publicado.')
    sys.exit(1)

print(f'  jsdom    : {JSDOM}')
print(f'  playwright: {PLAYW}')
tmp = tempfile.mkdtemp(prefix='dsig_sim_')
hashes = {}
try:
    # --- 0. o MOLDE e o que o gerador diz que e ------------------------------
    # O sim_cfg.json nao e mais um jogo copiado da biblioteca: ele sai do gera_molde.py,
    # que declara 34 itens de cobertura e reprova se perder um. Essa garantia so vale se
    # o arquivo FOR a saida do gerador — um molde editado a mao mantem a aparencia e
    # perde a cobertura em silencio, que e o defeito do simulador dormindo outra vez.
    # Entao o portao regenera e compara.
    _gm = os.path.join(AQUI, 'gera_molde.py')
    if os.path.exists(_gm):
        _novo = os.path.join(tmp, 'molde.json')
        _rg = roda([sys.executable, _gm, _novo], cwd=AQUI, limite=120)
        if _rg.returncode != 0:
            passo('o molde do portao bate com o gera_molde.py', False,
                  (_rg.stdout or _rg.stderr or '').strip().split('\n')[-1][:120])
        else:
            _a = json.load(open(_novo, encoding='utf-8'))
            _b = json.load(open(CFG, encoding='utf-8'))
            _cob = [l for l in (_rg.stdout or '').split('\n') if 'cobertura' in l]
            passo('o molde do portao bate com o gera_molde.py', _a == _b,
                  (_cob[0].strip() if _a == _b and _cob else
                   'o sim_cfg.json divergiu do gerador: rode '
                   '`python3 gera_molde.py sim_cfg.json`'))

    # --- 1. o avulso ---------------------------------------------------------
    ok, res = constroi(GPC, 'avulso', tmp)
    if passo('avulso transpila e compila', ok, '' if ok else res):
        r = roda([res['fuzz'], '60000', '7'], limite=180)
        m = re.search(r'hash (\d+)', r.stderr or '')
        passo('avulso sobrevive a 60.000 voltas de fuzz',
              r.returncode == 0 and m is not None,
              f'hash {m.group(1)}' if m else (r.stderr or '')[:80])
        if m:
            hashes['avulso'] = m.group(1)
        # O MENU do BETA (1.0.27): navega pelo OLED com o controle simulado. Sobre o
        # avulso, com tres MODs postos na EEPROM; ver o cabecalho do sim/beta.c.
        r = roda([res['beta']])
        _lb = (r.stdout or '').strip().split('\n')
        passo('o menu do OLED abre e grava o BETA sem ALFA', r.returncode == 0,
              ('%d conferencias' % sum(1 for _x in _lb if _x.strip().startswith('ok')))
              if r.returncode == 0 else
              '; '.join(_x.strip()[5:70] for _x in _lb if _x.strip().startswith('NAO'))[:150])
        # A TELA DO GAMA (1.0.28). Mesma ideia, outro caminho: o campo VE existia no app,
        # no script e no motor — a verificacao 23 provava o motor — e nao existia na tela
        # do aparelho. Cinco versoes com o portao verde e a opcao invisivel no Cronus.
        # Este navega ate ela e tambem prova a janela deslizante do HOLD, que passou a
        # ter cinco campos, e os tres campos que o BLOK ganhou na 1.0.44. Ver o
        # cabecalho do sim/gama.c.
        r = roda([res['gama']])
        _lg = (r.stdout or '').strip().split('\n')
        passo('a tela do GAMA tem o VE, a janela desliza, e o BLOK tem 3 campos',
              r.returncode == 0,
              ('%d conferencias' % sum(1 for _x in _lg if _x.strip().startswith('ok')))
              if r.returncode == 0 else
              '; '.join(_x.strip()[5:70] for _x in _lg if _x.strip().startswith('NAO'))[:150])
        # A NAVEGACAO ATE A TELA DO BETA. Medindo o conteudo das telas (MANUAL.md 7.8) a
        # BETA de uma fonte de BOTAO aparecia oferecendo MULT, THR_IN e THR_OUT — que o
        # app esconde desde a 1.0.18 — e com um quarto campo em branco que o cursor
        # alcanca. Parecia defeito, e NAO E: os dois unicos lugares que escrevem
        # MenuDin = 101 no script inteiro — o R1 da ALFA e o L1 da GAMA — desviam quando
        # Beta_Cat e CAT_BOTAO. A tela existe no despacho e nao e alcancavel. O que
        # faltava era isso ser VERIFICADO em vez de lido: a guarda vive em DOIS lugares,
        # e e exatamente o que uma edicao futura quebra num e nao no outro. O instrumento
        # nao escolhe tela nenhuma: poe o aparelho na ALFA, troca a fonte como o usuario
        # troca, aperta o R1, e relata onde caiu.
        r = roda([res['tela'], 'nav'])
        _ln = [x.split() for x in (r.stdout or '').strip().split('\n')[1:]]
        _bot = [x for x in _ln if len(x) == 4 and x[1] == '3']
        _mal = [x[0] for x in _bot if x[2] != '102' or x[3] != '100']
        passo('nenhuma fonte de botao alcanca a tela do BETA',
              r.returncode == 0 and len(_bot) >= 10 and not _mal,
              f'{len(_bot)} fontes de botao, todas desviando (R1->102, L1->100)'
              if not _mal and _bot else
              (f'fontes que caem na 101: {",".join(_mal)}' if _mal else
               f'so {len(_bot)} fontes de botao vistas'))
        # O AUTO-FIM do STATIC (1.0.29). Escrito porque o portao fechou verde COM o
        # recurso dentro e SEM nenhuma verificacao toca-lo: os dois hashes de
        # comportamento ficaram inalterados, o que e a definicao de teste que nao
        # prova nada. Ver o cabecalho do sim/autofim.c.
        r = roda([res['autofim']])
        _la = (r.stdout or '').strip().split('\n')
        passo('o AUTO-FIM solta o STATIC no prazo, renova no reacionamento e respeita o OFF',
              r.returncode == 0,
              ('%d conferencias' % sum(1 for _x in _la if _x.strip().startswith('ok')))
              if r.returncode == 0 else
              '; '.join(_x.strip()[5:70] for _x in _la if _x.strip().startswith('NAO'))[:150])

    # --- 2. o gerado pelo app, com O TEMPLATE QUE VAI SER PUBLICADO ----------
    # O index.html real ainda tem o template antigo neste ponto do embutir.py, entao
    # o teste monta uma copia com o template novo. Assim o que e testado e o que sai.
    app_tmp = os.path.join(tmp, 'index.html')
    fonte_app = open(APP, encoding='utf-8').read()
    mt = re.search(r'(<script type="text/plain" id="tpl">)(.*?)(</script>)', fonte_app, re.S)
    if not mt:
        passo('template localizado no index.html', False, 'ancora <script id="tpl"> ausente')
    else:
        novo = open(GPC, encoding='utf-8').read()
        open(app_tmp, 'w', encoding='utf-8').write(
            fonte_app[:mt.start(2)] + novo + fonte_app[mt.end(2):])
        r = roda(['node', GERA, app_tmp, CFG, os.path.join(tmp, 'cfg.gpc')], cwd=AQUI)
        if passo('o app gera script a partir deste template', r.returncode == 0,
                 (r.stdout or r.stderr or '').strip().split('\n')[-1][:90]):
            # --- a funcao orfa no GERADO, nao so no avulso -------------------
            # O embutir.py audita orfa no D-Sig.gpc. Mas o app substitui a Config_Zeta
            # INTEIRA, entao uma funcao ancorada no template pode ficar orfa no gerado —
            # e foi o que aconteceu: os Builds do Daniel deram 1, 1, 0 e 5 avisos
            # GPC3005 em quatro jogos, e o portao tinha deixado passar.
            _g = open(os.path.join(tmp, 'cfg.gpc'), encoding='utf-8').read()
            _orf = [_f for _f in re.findall(r'^function\s+(\w+)', _g, re.M)
                    if len(re.findall(r'\b' + _f + r'\s*\(', _g)) < 2]
            passo('o script gerado nao tem funcao orfa (GPC3005)',
                  not _orf, ', '.join(_orf) if _orf else 'nenhuma')

            # E o mesmo para um jogo SEM NENHUM MOD, onde o laco do Config_Zeta nao emite
            # nada e tudo o que pende dele fica orfao.
            _ov = os.path.join(tmp, 'vazio.gpc')
            _rv = roda(['node', GERA, app_tmp, CFG_VAZIO, _ov], cwd=AQUI)
            if _rv.returncode != 0:
                passo('o app gera script para jogo sem MOD', False,
                      (_rv.stdout or _rv.stderr or '').strip().split('\n')[-1][:80])
            else:
                _gv = open(_ov, encoding='utf-8').read()
                _ofv = [_f for _f in re.findall(r'^function\s+(\w+)', _gv, re.M)
                        if len(re.findall(r'\b' + _f + r'\s*\(', _gv)) < 2]
                passo('jogo sem MOD tambem nao tem funcao orfa',
                      not _ofv, ', '.join(_ofv) if _ofv else 'nenhuma')

            # --- a ESTRUTURA do avulso, do gerado e do vazio ----------------
            # else orfao, bloco mal aninhado, chamada para funcao que nao existe: o que a
            # contagem de chaves do embutir.py nao pega e so o Zen Studio acusava. O
            # verificar_gpc.py existia desde antes da 1.0.12, mas FORA do portao — e
            # envelheceu calado: nao conhecia line_oled nem image_oled e reprovava todo
            # script, sem ninguem ver. A bateria de 10/11 achou. Dentro do portao, uma
            # nativa nova no script reprova aqui no dia em que entra.
            # O VAZIO entra de proposito: o nome dele, "VAZIO (molde do portao)", e partido
            # pelo app em duas const string com um parentese sozinho em cada. O verificador
            # contava parentese dentro de string e reprovava — a auditoria de 10/11 achou,
            # e o portao nao via porque esta verificacao rodava antes de o vazio existir.
            _vf = [GPC, os.path.join(tmp, 'cfg.gpc')] + ([_ov] if os.path.exists(_ov) else [])
            _rv = roda([sys.executable, VERIF] + _vf, cwd=AQUI)
            _vm = [l.strip() for l in (_rv.stdout or '').split('\n')
                   if l.strip().startswith('linha')]
            passo('a estrutura do avulso, do gerado e do vazio (verificar_gpc.py)', _rv.returncode == 0,
                  'sem else orfao, chaves equilibradas, sem chamada perdida'
                  if _rv.returncode == 0 else '; '.join(_vm)[:150] or (_rv.stderr or '')[:150])


            # --- os nomes de dominio, pelas DUAS vias do app ------------------
            # O codigo(j) e o scriptCompleto(j) sao duas vias para o mesmo dado, e e
            # onde a divergencia mora. Ja discordavam quando o recurso entrou.
            _rd = roda(['node', DOM, app_tmp, CFG], cwd=AQUI)
            passo('os nomes de dominio batem nas duas vias do app',
                  _rd.returncode == 0,
                  (_rd.stdout or _rd.stderr or '').strip().split('\n')[-1][:90])

            # --- COPIAR E COLAR um MOD (1.0.20) ------------------------------
            # A copia tem quatro jeitos de sair errada sem dar erro nenhum: ser o mesmo
            # objeto que o original, levar o ZETA por numero (que muda ao apagar ou
            # reordenar), levar o ZETA para outro jogo, e abrir buraco na lista. O
            # testa_copia.js confere os quatro e o caminho pelos botoes; cada conferencia
            # foi provada contra o app sabotado — duas delas so depois de consertado o
            # proprio teste, que aprovava a sabotagem.
            _rc = roda(['node', os.path.join(AQUI, 'testa_copia.js'), app_tmp, CFG], cwd=AQUI)
            _lc = (_rc.stdout or _rc.stderr or '').strip().split('\n')
            passo('copiar e colar um MOD nao altera o original nem o ZETA',
                  _rc.returncode == 0,
                  ('%d conferencias' % sum(1 for _x in _lc if _x.strip().startswith('ok'))
                   if _rc.returncode == 0 else
                   '; '.join(_x.strip()[5:70] for _x in _lc if _x.strip().startswith('NAO'))[:150]
                   or _lc[-1][:120]))

            # --- as TABELAS, valor por valor ---------------------------------
            # O app grava um INDICE e o script traduz em milissegundos. Se as tabelas
            # discordarem, o app mostra "150ms", o Cronus aplica outra coisa, e NENHUM
            # teste de comportamento pega: o script faz o que a tabela DELE manda.
            _rt = roda([sys.executable, TAB, GPC, app_tmp], cwd=AQUI, limite=240)
            passo('as tabelas batem entre o app e o script',
                  _rt.returncode == 0,
                  (_rt.stdout or '').strip().split('\n')[-1].strip()[:100])

            # --- nome acessivel e alvo de toque, no navegador -----------------
            # O app e usado no celular com o controle na outra mao. Nome acessivel se
            # calcula na arvore, nao no fonte, entao isto roda no Chromium.
            _ch = None
            for _c in ('/opt/pw-browsers/chromium-1194/chrome-linux/chrome',
                       '/opt/pw-browsers/chromium/chrome-linux/chrome'):
                if os.path.exists(_c):
                    _ch = _c
                    break
            if _ch:
                os.environ['CHROMIUM'] = _ch
            _cfgv = CFG if os.path.exists(CFG) else CFG_VAZIO
            _ra = roda(['node', A11Y, app_tmp, _cfgv], cwd=AQUI, limite=240)
            _falta = (_ra.returncode != 0 and
                      ('playwright' in (_ra.stderr or '').lower() or not PLAYW))
            if _falta and os.environ.get('DSIG_SEM_A11Y') == '1':
                print('  [--  ] acessibilidade: pulada por DSIG_SEM_A11Y=1')
            elif _falta:
                passo('nome acessivel e alvo de toque no app', False,
                      'playwright ausente — instale com: npm i -g playwright, ou declare '
                      'DSIG_SEM_A11Y=1 para publicar sem esta conferencia')
            else:
                _linhas = [l for l in (_ra.stdout or '').split('\n') if 'FALHOU' in l]
                passo('nome acessivel e alvo de toque no app',
                      _ra.returncode == 0,
                      '; '.join(l.strip()[:60] for l in _linhas[:2]) if _linhas
                      else '8 conferencias em 4 telas')

            # --- A SINCRONIZACAO DA BIBLIOTECA (1.0.41) --------------------------
            # Dois aparelhos de verdade (duas janelas jsdom, cada uma com o seu
            # localStorage) contra um gist FALSO que implementa os tres verbos que o app
            # usa e devolve os mesmos codigos de erro. Prova o que nenhuma outra
            # verificacao alcanca: que o segundo aparelho PUXA em vez de sobrescrever,
            # que mudanca nos dois lados PERGUNTA, e que o token nao entra no D — se
            # entrasse, sairia no texto do Exportar / importar.
            _rs = roda(['node', SYNC, app_tmp], cwd=AQUI, limite=240)
            _ls = [l for l in (_rs.stdout or '').split('\n') if 'FALHAS' in l or l.startswith('  ')]
            passo('a biblioteca sincroniza entre dois aparelhos',
                  _rs.returncode == 0,
                  '; '.join(l.strip()[:70] for l in _ls[:3]) if _rs.returncode != 0
                  else (_rs.stdout or '').strip().replace('ok — ', ''))

            ok, res = constroi(os.path.join(tmp, 'cfg.gpc'), 'cfg', tmp)
            if passo('o gerado transpila e compila', ok, '' if ok else res):
                r = roda([res['fuzz'], '60000', '7'], limite=180)
                m = re.search(r'hash (\d+)', r.stderr or '')
                passo('o gerado sobrevive a 60.000 voltas de fuzz',
                      r.returncode == 0 and m is not None,
                      f'hash {m.group(1)}' if m else (r.stderr or '')[:80])
                if m:
                    hashes['configurado'] = m.group(1)

                # --- 3. o relogio, contra a medicao de hardware --------------
                dur, err = mede_turbo(res['harness'])
                if dur is None:
                    passo('TURBO do MOD_11 = 150/50/150/50/150/50/250 ms', False, err)
                else:
                    got = dur[:len(TURBO_ESPERADO)]
                    passo('TURBO do MOD_11 = 150/50/150/50/150/50/250 ms',
                          got == TURBO_ESPERADO, '/'.join(map(str, got)) + ' ms')

                # --- 4. o tempo de TRIANGLE para o DELETAR? ------------------
                r = roda([res['tri']])
                m = re.search(r'com (\d+) ms de TRIANGLE', r.stdout or '')
                passo(f'DELETAR? exige {TRI_ESPERADO} ms de TRIANGLE',
                      r.returncode == 0 and m is not None and int(m.group(1)) == TRI_ESPERADO,
                      (m.group(1) + ' ms') if m else (r.stdout or r.stderr or '').strip()[:80])

                # --- 5. o ZETA sobrevive ao desligamento? --------------------
                # Dois processos: a EEPROM (PVAR) atravessa num arquivo, as globais do
                # script morrem. E um ciclo de energia de verdade — chamar gpc_init()
                # duas vezes no mesmo processo nao simularia nada.
                eep = os.path.join(tmp, 'eeprom.bin')
                ra = roda([res['zeta'], 'A', str(ZETA_SLOT), eep])
                rb = roda([res['zeta'], 'B', eep]) if ra.returncode == 0 else None
                if ra.returncode != 0 or rb is None or rb.returncode != 0:
                    det = (ra.stderr or (rb.stderr if rb else '') or '').strip()[:90]
                    passo(f'o teste do ZETA roda (deleta o slot {ZETA_SLOT} e religa)',
                          False, det)
                else:
                    def mascaras(txt, rot):
                        d = {}
                        for lin in txt.split('\n'):
                            mm = re.match(rf'{rot} slot=(\d+) excl=(\d+) assoc=(\d+) bloq=(\d+)'
                                          rf' fin=(\d+) blok=(\d+)', lin)
                            if mm:
                                d[int(mm.group(1))] = tuple(int(mm.group(i))
                                                            for i in (2, 3, 4, 5, 6))
                        return d
                    # 1.0.18: a tupla tem CINCO campos. O FINALIZA e o BLOK vivem por slot
                    # em RAM como as tres mascaras, e o Swap_Pos e o Compact_Pos nao os
                    # moviam: ao vivo, cada MOD ficava com os do vizinho ate religar. O
                    # teste so fotografava as mascaras e aprovava. Provado contra o script
                    # da 1.0.17: 7 slots divergem no delete, 2 na troca.
                    Z0 = (0, 0, 0, 0, 0)

                    def com_ram(d):
                        """slots que carregam FINALIZA ou BLOK — a guarda contra aprovar
                        num molde que nao tem nenhum dos dois."""
                        return [k for k, v in d.items() if v[3] or v[4]]
                    dep = mascaras(ra.stdout, 'depois')
                    reb = mascaras(rb.stdout, 'reboot')
                    slots = sorted(set(dep) | set(reb))
                    ruins = [s for s in slots
                             if dep.get(s, Z0) != reb.get(s, Z0)]
                    nome = f'o ZETA sobrevive a deletar o slot {ZETA_SLOT} e religar'
                    # GUARDA CONTRA APROVACAO VAZIA. "nenhum slot divergiu" e verdade
                    # tambem quando nenhum slot tem relacao: um molde sem ZETA passaria
                    # aqui sem exercitar uma linha da permutacao. O teste de reordenar ja
                    # tinha essa guarda (len(mexeu)>=2); este nao, e a diferenca so ficou
                    # visivel ao trocar de molde. Dez e o piso: o molde sintetico entrega
                    # 13 e o anterior entregava 12.
                    bastante = len(slots) >= 10 and len(com_ram(reb)) >= 3
                    det = ('igual nos %d slots' % len(slots) if not ruins
                           else '%d de %d slots divergem: %s' % (len(ruins), len(slots),
                                                                 ','.join(map(str, ruins))))
                    if not bastante:
                        det += (' — SO %d slots com relacao e %d com FINALIZA/BLOK: o molde '
                                'nao exercita a permutacao o bastante para este teste valer'
                                % (len(slots), len(com_ram(reb))))
                    if ZETA_CONSERTADO:
                        passo(nome, (not ruins) and bastante, det)
                    else:
                        passo_xfail(nome, not ruins, det)

                # --- 6. e a REORDENACAO, que e o outro caminho que mexe em slot ---
                # Deletar e reordenar quebram o ZETA pelo mesmo motivo, mas por caminhos
                # diferentes no codigo (Compactar_Lista x Swap_Pos). Testar so um deixaria
                # metade do conserto sem prova.
                rc = roda([res['zeta'], 'C', str(ZETA_TROCA[0]), str(ZETA_TROCA[1]), eep])
                rd = roda([res['zeta'], 'B', eep]) if rc.returncode == 0 else None
                nome2 = 'o ZETA sobrevive a reordenar %d->%d e religar' % ZETA_TROCA
                if rc.returncode != 0 or rd is None or rd.returncode != 0:
                    passo(nome2, False,
                          (rc.stderr or (rd.stderr if rd else '') or '').strip()[:90])
                else:
                    an = mascaras(rc.stdout, 'antes')
                    dp = mascaras(rc.stdout, 'depois')
                    rb2 = mascaras(rd.stdout, 'reboot')
                    mexeu = [x for x in sorted(set(an) | set(dp))
                             if an.get(x, Z0) != dp.get(x, Z0)]
                    sl2 = sorted(set(dp) | set(rb2))
                    ru2 = [x for x in sl2
                           if dp.get(x, Z0) != rb2.get(x, Z0)]
                    # um teste que nao mexe em nada passaria sem provar nada
                    ok2 = (not ru2) and len(mexeu) >= 2
                    passo(nome2, ok2,
                          'a troca mexeu em %d slots; %s apos religar'
                          % (len(mexeu), 'nenhum diverge' if not ru2
                             else '%d divergem: %s' % (len(ru2), ru2)))

                # --- 7. a migracao a partir de uma EEPROM da 1.0f ------------
                # As SPVARs 61-63 guardavam o MOD 21 ate a 1.0f. Um Cronus que vem de la
                # chega com elas zeradas (MOD 21 nunca configurado — o caso do Daniel),
                # com configuracao de MOD, ou com lixo. O guarda tem de recusar nos tres.
                _migs = [('zeradas', ('0', '0', '0')),
                         ('com config de MOD', ('24803', '301', '1234567')),
                         ('com lixo', ('-1499591369', '-1499591369', '-1499591369'))]
                _mok, _mdet = True, []
                for _rot, _ws in _migs:
                    _rm = roda([res['mig'], eep] + list(_ws))
                    if _rm.returncode != 0:
                        _mok = False
                        _mdet.append(f'{_rot}: {(_rm.stdout or _rm.stderr or "").strip()[:40]}')
                passo('a EEPROM da 1.0f migra para a identidade nos 3 estados',
                      _mok, '; '.join(_mdet) if _mdet else 'zeradas, com config e com lixo')

                # --- 8. o DIRECT sem ALFA espelha o gatilho que o LIGOU ------
                # Tres defeitos da 1.0.17, os tres no mesmo ramo do Run_Instance_v3 e os
                # tres invisiveis ao molde, que nao tem MOD nenhum com estas combinacoes:
                #   a) 2CLK e TOGGLE em botoes diferentes: o TOGGLE nunca produzia saida,
                #      porque o Gatilho_Btn_Val lia o botao do PRIMEIRO gatilho configurado;
                #   b) orfao adotado por um STATIC travado: saia 13 no lugar de 100 — o
                #      numero do TIPO da fonte do alvo, vazado pela Work_D;
                #   c) orfao com gatilho em FINALIZA e alvo sem ALFA: morria na volta em
                #      que era adotado.
                # Molde proprio, minimo, montado aqui a partir do vazio. Provado contra o
                # script da 1.0.17, que reprova nos tres.
                _dj = json.load(open(CFG_VAZIO, encoding='utf-8'))
                _dm = _dj['jogos'][0]['mods']
                _dj['jogos'][0]['nome'] = 'DIRECT'
                # 1.0.39: a janela do segundo clique, num valor NAO-PADRAO de proposito.
                # Com 500 ms (indice 4) a verificacao 16 prova o caminho inteiro — o campo
                # do app, o Dc_Cfg que o configGpc emite, o Dc_Abrir que o script le e o
                # comportamento medido. No padrao (300) ela nao distinguiria um script que
                # ignora o campo de um que o respeita.
                _dj['jogos'][0]['dcw'] = 4

                def _dmod(i, **k):
                    _dm[i].update(d1=1, **k)
                _dmod(0, g2clk=7, gTog=9, dst=[10, 0, 0, 0])            # a) 2CLK CROSS, TOGGLE SQUARE -> TRIANGLE
                _dmod(1, fonte=14, tipo=1, gTog=11, dst=[1, 0, 0, 0])   # b) alvo: CIRCLE trava o L1; UP desliga
                _dmod(2, assoc=[1], dst=[5, 0, 0, 0])                   #    orfao DIRECT -> R2
                _dmod(3, tipo=1, gTog=12, dst=[3, 0, 0, 0])             # c) alvo sem ALFA: DOWN trava o L3
                _dmod(4, assoc=[3], gTog=13, finTog=1, dst=[6, 0, 0, 0])  # orfao -> R3, LEFT finaliza
                # item 9 (disparo unico), no mesmo script:
                _dmod(5, fonte=3, tin=4, dst=[11, 0, 0, 0])                # alvo: LX >= 20 -> LX
                _dmod(6, gTog=9, tipo=2, ciclos=1, lat=0, tmp=[5, 3, 3, 3],  # SQUARE: CIRCLE 250 ms
                      dst=[8, 0, 0, 0], assoc=[5])
                _dmod(7, gTog=14, tipo=2, ciclos=1, lat=0, tmp=[5, 3, 3, 3],  # RIGHT: L1 250 ms
                      dst=[1, 0, 0, 0])
                # item 10 (gatilho que enxerga o DELTA), no mesmo script. E o caso do Tomb
                # Raiden: uma "mira" STATIC que um AFTER no R2 deve derrubar, e um "tiro"
                # que escreve o R2 sem ninguem apertar o R2.
                _dmod(8, tipo=1, gTog=15, gAfter=5, gAfterT=0, finAfter=1,   # TOUCH liga; AFTER R2 FIN
                      veAfter=1, dst=[2, 0, 0, 0])                            # ... ENXERGANDO o DELTA -> L2
                _dmod(9, gTog=6, tipo=2, ciclos=1, lat=0, tmp=[4, 3, 3, 3],  # R3: R2 por 150 ms
                      dst=[5, 0, 0, 0])
                _dmod(10, tipo=1, gTog=15, gAfter=5, gAfterT=0, finAfter=1,  # o CONTROLE: igual ao 09,
                      dst=[3, 0, 0, 0])                                       # sem a opcao -> L3
                _dmod(11, tipo=1, gHold=15, gHoldT=0, gTog=4, finTog=1,      # o proprio destino (R1) no
                      veTog=1, dst=[4, 0, 0, 0])                              # TOGGLE FIN: nao pode se ver
                # item 11 (BETA sem ALFA), os tres tipos de DELTA ligados pelo mesmo L2:
                _dmod(12, tipo=1, gTog=2, mult=4, dir=0, dst=[12, 15, 0, 0])   # STATIC x0.5 NEG -> LY, UP
                _dmod(13, tipo=0, gTog=2, mult=4, dir=0, dst=[13, 16, 0, 0])   # DIRECT x0.5 NEG -> RX, DOWN
                _dmod(14, tipo=2, gTog=2, mult=2, ciclos=1, lat=0,             # TURBO x0.3, 1 ciclo -> LEFT
                      tmp=[4, 3, 3, 3], dst=[17, 0, 0, 0])
                # item 12 (o FINALIZA com ALFA), MOD proprio para nao perturbar os outros:
                # ele LE o L3 e o TRIANGLE fisicos e ESCREVE o CROSS (out6), que nenhuma
                # outra verificacao olha.
                _dmod(15, fonte=9, tipo=0, gTog=10, finTog=1, dst=[7, 0, 0, 0])
                # item 13 (a chave): o PAR do 15. Mesmo ALFA (L3) e mesmo gatilho
                # (TRIANGLE), so que em ALTERNA, escrevendo o SQUARE (out8). O MESMO
                # roteiro prova as duas metades do modelo de uma vez.
                _dmod(16, fonte=9, tipo=0, gTog=10, finTog=0, dst=[9, 0, 0, 0])
                # item 14 (a renovacao): STATIC com AUTO-FIM de 500 ms e ALFA no R3,
                # escrevendo o RIGHT (out13). Le o R3 fisico, que nenhuma outra
                # verificacao aperta, e escreve um destino que nenhuma outra olha.
                _dmod(17, fonte=12, tipo=1, autofim=4, dst=[18, 0, 0, 0])
                # item 15 (o DELAY): ALFA no L1, DIRECT -> RY (out21), DELAY de 300 ms.
                # O L1 nao e gatilho de nenhum MOD deste molde e o RY nao e destino de
                # nenhum outro, entao o roteiro nao cruza com verificacao alguma.
                _dmod(18, fonte=7, tipo=0, delay=1, dst=[14, 0, 0, 0])
                # item 5 (o SINAL com fonte de BOTAO): ALFA no SHARE, STATIC, DIR NEG,
                # destino LX (out18). O SHARE nao e fonte nem gatilho de nenhum outro MOD
                # deste molde, e o unico outro MOD que escreve o LX e o 06, que so escreve
                # quando o LX fisico passa de 20 — e este roteiro deixa o LX em repouso.
                _dmod(19, fonte=22, tipo=1, dir=0, dst=[11, 0, 0, 0])
                _dc = os.path.join(tmp, 'direct.json')
                json.dump(_dj, open(_dc, 'w', encoding='utf-8'))
                _dg = os.path.join(tmp, 'direct.gpc')
                _nomed = 'o DIRECT sem ALFA espelha o gatilho que o ligou'
                _rd = roda(['node', GERA, app_tmp, _dc, _dg], cwd=AQUI)
                _okd, _resd = (False, (_rd.stderr or '').strip()[-90:]) if _rd.returncode != 0 \
                    else constroi(_dg, 'direct', tmp)
                if not _okd:
                    passo(_nomed, False, str(_resd))
                else:
                    # SQUARE 500-900 | CIRCLE 500-700, UP 1500-1600 | DOWN 500-600, LEFT 1200-1300
                    _rot = ('500 8 100\n500 7 100\n500 11 100\n600 11 0\n700 7 0\n900 8 0\n'
                            '1200 12 100\n1300 12 0\n1500 10 100\n1600 10 0\nEND 2000\n')
                    _rh = roda([_resd['harness'], '9', '4', '5'], entrada=_rot)
                    _tr = {'9': [], '4': [], '5': []}
                    for _l in (_rh.stdout or '').split('\n'):
                        _mm = re.match(r'\s*(\d+)\s+out(\d+)=(-?\d+)', _l)
                        if _mm:
                            _tr[_mm.group(2)].append((int(_mm.group(1)), int(_mm.group(3))))
                    _esp = {'9': [(0, 0), (500, 100), (900, 0)],        # a) TRIANGLE segue o SQUARE
                            '4': [(0, 0), (500, 100), (1510, 0)],       # b) R2 em 100 ate o alvo cair
                            '5': [(0, 0), (510, 100), (1200, 0)]}       # c) R3 sobe e o LEFT derruba
                    _dif = ['%s: %s' % (_n, ' '.join('%d:%d' % x for x in _tr[_k]) or 'nada')
                            for _k, _n in (('9', 'TRIANGLE'), ('4', 'R2'), ('5', 'R3'))
                            if _tr[_k] != _esp[_k]]
                    passo(_nomed, not _dif,
                          '; '.join(_dif) if _dif else 'dois gatilhos, orfao de STATIC travado e '
                          'orfao com FINALIZA')

                    # --- 9. o DISPARO UNICO: nao arma, nao retoma, reinicia ---
                    # TURBO de ciclos contados sem ALFA (Passe, Pulo, Nitro). Tres regras
                    # da 1.0.21, no mesmo molde do item 8 (MODs 06 a 08), cada uma provada
                    # contra o script da 1.0.20, que reprova nas tres:
                    #   a) tocado com o alvo do ASSOC parado, o toque e DESCARTADO — antes
                    #      ficava armado e a sequencia saia quando o alvo subisse;
                    #   b) interrompido no meio pelo ASSOC, NAO RETOMA depois;
                    #   c) um segundo toque durante a sequencia a REINICIA — antes cancelava.
                    # No harness: SQUARE=8 dispara o MOD_07 (CIRCLE=7 por 250 ms, com ASSOC
                    # no MOD_06, que e o LX=18); RIGHT=13 dispara o MOD_08 (L1=0 por 250 ms,
                    # sem ASSOC).
                    def _du(rot, saidas):
                        _r = roda([_resd['harness']] + [str(x) for x in saidas], entrada=rot)
                        _t = {str(x): [] for x in saidas}
                        for _l in (_r.stdout or '').split('\n'):
                            _mm = re.match(r'\s*(\d+)\s+out(\d+)=(-?\d+)', _l)
                            if _mm:
                                _t[_mm.group(2)].append((int(_mm.group(1)), int(_mm.group(3))))
                        return _t
                    _difu = []
                    # a) toque aos 500 com o LX parado; LX sobe aos 1500: nada pode sair
                    _ta = _du('500 8 100\n580 8 0\n1500 18 80\n3000 18 0\nEND 3500\n', [7])['7']
                    if _ta != [(0, 0)]:
                        _difu.append('armado: ' + ' '.join('%d:%d' % x for x in _ta))
                    # b) LX=80, toque aos 1000, LX cai aos 1100 e volta aos 1500: 100 ms e fim
                    _tb = _du('500 18 80\n1000 8 100\n1050 8 0\n1100 18 0\n1500 18 80\n'
                              '3000 18 0\nEND 3500\n', [7])['7']
                    if _tb != [(0, 0), (1000, 100), (1100, 0)]:
                        _difu.append('retomou: ' + ' '.join('%d:%d' % x for x in _tb))
                    # c) dois toques no RIGHT a 100 ms: 100 + 250 ms continuos
                    _tc = _du('500 13 100\n540 13 0\n600 13 100\n640 13 0\nEND 2000\n', [0])['0']
                    if _tc != [(0, 0), (500, 100), (850, 0)]:
                        _difu.append('2o toque: ' + ' '.join('%d:%d' % x for x in _tc))
                    passo('o disparo unico nao arma, nao retoma e reinicia no 2o toque',
                          not _difu, '; '.join(_difu) if _difu else
                          'toque vetado descartado, interrompido nao volta, 2o toque reinicia')

                    # --- 10. o gatilho que ENXERGA O DELTA (1.0.23) -----------
                    # TOUCH=14 aos 500 liga as tres "miras" (L2=1, L3=2, R1=3). R3=5 aos
                    # 1000 dispara o "tiro": R2=4 por 150 ms, sem R2 fisico. Entao:
                    #   a) a mira COM a opcao cai 50 ms depois de o R2 do tiro acabar, mais a
                    #      volta de atraso com que o gatilho ve o DELTA;
                    #   b) a mira SEM a opcao continua de pe — e o comportamento de sempre;
                    #   c) a que tem o TOGGLE em FINALIZA no PROPRIO destino nao se derruba.
                    # Provado contra o script da 1.0.22, que ignora a opcao e reprova em (a).
                    _tv = _du('500 14 100\n600 14 0\n1000 5 100\n1050 5 0\nEND 2500\n', [1, 2, 3, 4])
                    _espv = {'4': [(0, 0), (1000, 100), (1150, 0)],
                             '1': [(0, 0), (500, 100), (1210, 0)],
                             '2': [(0, 0), (500, 100)],
                             '3': [(0, 0), (550, 100)]}
                    _difv = ['%s: %s' % (_n, ' '.join('%d:%d' % x for x in _tv[_k]))
                             for _k, _n in (('4', 'R2 do tiro'), ('1', 'mira que enxerga'),
                                            ('2', 'mira de controle'), ('3', 'proprio destino'))
                             if _tv[_k] != _espv[_k]]
                    passo('o gatilho marcado enxerga o DELTA de outro MOD, e so ele',
                          not _difv, '; '.join(_difv) if _difv else
                          'AFTER ve o R2 escrito; o de controle nao; o proprio DELTA nao conta')

                    # --- 1.0.52: o MODO POR ENTRADA, em molde PROPRIO -----------
                    # UM MOD em PASSIVO com TOGGLE no UP e HOLD no DOWN, e a excecao
                    # marcada SO no HOLD. Toca o UP aos 500 e o DOWN aos 1500, observando
                    # os dois sinais CRUS: o UP nao pode aparecer, o DOWN tem de aparecer.
                    # O CONTROLE E INTERNO — mesmo MOD, mesma palavra do Fin_NN, um quadro
                    # de distancia — e e isso que torna a verificacao dificil de satisfazer
                    # por acidente: um motor que ignore o bit cala os dois (e o que a
                    # 1.0.51 publicada faz, onde esta verificacao reprova na segunda
                    # metade), e um que ignore o PASSIVO solta os dois.
                    #
                    # POR QUE UM MOLDE PROPRIO, e nao um MOD a mais no molde acima: nesta
                    # linha o teto e 20 e os 20 estao em uso. Na linha RAM o teto e 30 e a
                    # verificacao mora no MOD_20 do mesmo molde; aqui ela paga uma geracao
                    # e uma compilacao a mais, que e o preco de nao mexer em nenhum dos 20.
                    #
                    # POR QUE UP E DOWN: sao os dois botoes que este molde de um MOD so nao
                    # toca por nenhum outro caminho. E NAO SERVE O SHARE, que foi a primeira
                    # tentativa: ele nao passa limpo nem com o molde vazio — produz TOUCH na
                    # saida pelo tempo em que ficou apertado mais 190 ms (o TIME_TOQUE de
                    # 200 menos um quadro), pelo Util_ShareToque, que anula o SHARE porque ele
                    # abre a tela de captura e tira a pessoa do jogo. Medidos os 16 botoes um
                    # a um com zero MOD configurado, so o SHARE tem esse desvio.
                    _j52 = json.load(open(CFG_VAZIO, encoding='utf-8'))
                    _j52['jogos'][0]['nome'] = 'CRU'
                    _j52['jogos'][0]['mods'][0].update(
                        d1=1, passivo=1, gTog=11, gHold=12, gHoldT=0, gHoldM=0,
                        atHold=1, dst=[0, 0, 0, 0])
                    _c52 = os.path.join(tmp, 'cru.json')
                    json.dump(_j52, open(_c52, 'w', encoding='utf-8'))
                    _g52 = os.path.join(tmp, 'cru.gpc')
                    _nome52 = 'o MODO por entrada solta so a entrada marcada'
                    _r52 = roda(['node', GERA, app_tmp, _c52, _g52], cwd=AQUI)
                    _ok52, _res52 = (False, (_r52.stderr or '').strip()[-90:]) \
                        if _r52.returncode != 0 else constroi(_g52, 'cru', tmp)
                    if not _ok52:
                        passo(_nome52, False, str(_res52))
                    else:
                        _rc = roda([_res52['harness'], '10', '11'],
                                   entrada='500 10 100\n700 10 0\n'
                                           '1500 11 100\n1700 11 0\nEND 2200\n')
                        _tc52 = {'10': [], '11': []}
                        for _l in (_rc.stdout or '').split('\n'):
                            _mm = re.match(r'\s*(\d+)\s+out(\d+)=(-?\d+)', _l)
                            if _mm:
                                _tc52[_mm.group(2)].append((int(_mm.group(1)),
                                                            int(_mm.group(3))))
                        _dif52 = []
                        if _tc52['10'] != [(0, 0)]:
                            _dif52.append('o UP calado vazou: ' +
                                          ' '.join('%d:%d' % x for x in _tc52['10']))
                        if _tc52['11'] != [(0, 0), (1500, 100), (1700, 0)]:
                            _dif52.append('o DOWN com excecao nao passou: ' +
                                          ' '.join('%d:%d' % x for x in _tc52['11']))
                        passo(_nome52, not _dif52, '; '.join(_dif52) if _dif52 else
                              'no mesmo MOD: UP calado, DOWN com excecao passando')

                    # --- 10b. o AFTER SO FINALIZA O QUE ESTAVA ATIVO (1.0.28) --
                    # O achado do Daniel no MOD_07 do GTA VI. O AFTER armava, contava e
                    # desligava sem perguntar se havia alvo: apertar o botao com o MOD
                    # DESLIGADO abria uma janela vazia, e o MOD que subisse dentro dela
                    # morria no fim da contagem. Aqui o MOD_11 (out2=L3) e o caso puro:
                    # sem ALFA, TOGGLE no TOUCH para ligar, AFTER no R2 em FINALIZA, 50 ms.
                    #   a) R2 com o MOD desligado, TOUCH dentro da janela -> o L3 FICA DE PE
                    #   b) R2 com o MOD ligado -> o L3 cai, que e a funcao do AFTER
                    #   c) ativo no aperto, cai e torna a subir dentro da janela -> fica
                    # Na 1.0.27 (a) reprova: o L3 sobe aos 580 e cai por volta dos 620.
                    _difa = []
                    # a) R2 500-560 (MOD desligado); TOUCH liga aos 580
                    _ta2 = _du('500 4 100\n560 4 0\n580 14 100\n640 14 0\nEND 1200\n', [2])['2']
                    if _ta2 != [(0, 0), (580, 100)]:
                        _difa.append('janela sem alvo matou o L3: ' +
                                     ' '.join('%d:%d' % x for x in _ta2))
                    # b) TOUCH liga aos 300; R2 500-560 finaliza ~50 ms depois da soltura
                    _tb2 = _du('300 14 100\n360 14 0\n500 4 100\n560 4 0\nEND 1200\n', [2])['2']
                    if not (len(_tb2) == 3 and _tb2[0] == (0, 0) and _tb2[1] == (300, 100)
                            and 600 <= _tb2[2][0] <= 650 and _tb2[2][1] == 0):
                        _difa.append('o AFTER nao finalizou o que estava ativo: ' +
                                     ' '.join('%d:%d' % x for x in _tb2))
                    # c) ligado aos 300, R2 500-560, o TOUCH desliga aos 570 e religa aos 590:
                    #    a janela perdeu o alvo e nao pode derrubar a subida nova
                    _tc2 = _du('300 14 100\n360 14 0\n500 4 100\n560 4 0\n570 14 100\n'
                               '580 14 0\n590 14 100\n600 14 0\nEND 1200\n', [2])['2']
                    # o traco certo tem QUATRO transicoes e termina DE PE: sobe aos 300,
                    # o TOUCH desliga aos 570, religa aos 590 — e fica. Na 1.0.27 vem uma
                    # quinta, o 610:0, que e a janela orfa derrubando a subida nova.
                    if not (len(_tc2) == 4 and _tc2[-1] == (590, 100)):
                        _difa.append('a janela derrubou a subida nova: ' +
                                     ' '.join('%d:%d' % x for x in _tc2))
                    passo('o AFTER so finaliza o MOD que estava ativo', not _difa,
                          '; '.join(_difa) if _difa else
                          'janela sem alvo nao abre; com alvo finaliza; alvo que cai cancela')

                    # --- 10c. O BLOK BIMODAL (1.0.44) --------------------------
                    # Pedido do Daniel: "o GAMA BLOK vai passar a ser bloqueio ou
                    # finalizador, vai passar a contar com FISICO ou FISC+DLT". Sao duas
                    # opcoes novas e portanto QUATRO combinacoes, e esta verificacao mede
                    # as quatro com os dois controles do lado — porque o que precisa ser
                    # provado nao e que a nova funciona, e que a VELHA nao mudou.
                    # Molde proprio, de seis MODs: o molde do item 9 nao tem slot livre,
                    # e os vinte dele ja estao medidos por outras verificacoes.
                    #   MOD_01  FINALIZA, FISICO     o SQUARE desliga, e soltar NAO volta
                    #   MOD_02  BLOQUEIO, FISICO     o controle: suspende e DEVOLVE
                    #   MOD_03  o "tiro": STATIC que escreve o SQUARE sem ninguem aperta-lo
                    #   MOD_04  FINALIZA, FISC+DLT   o DELTA do 03 desliga
                    #   MOD_05  FINALIZA, FISICO     o controle do VE: o DELTA NAO o alcanca
                    #   MOD_06  BLOQUEIO, FISC+DLT   o DELTA do 03 suspende, e devolve
                    # Contra o script da 1.0.22 as duas cenas reprovam: lá o BLOK ignora os
                    # dois bits, entao o 01 volta aos 900 como o 02, e no 04 e no 06 nao
                    # acontece nada — o 03 escreve o SQUARE e ninguem ve.
                    _bj = json.load(open(CFG_VAZIO, encoding='utf-8'))
                    _bm = _bj['jogos'][0]['mods']
                    _bj['jogos'][0]['nome'] = 'BLOK'

                    def _bmod(i, **k):
                        _bm[i].update(d1=1, **k)
                    _bmod(0, tipo=1, gTog=7,  dst=[1, 0, 0, 0], gBlok=9, finBlok=1)
                    _bmod(1, tipo=1, gTog=8,  dst=[2, 0, 0, 0], gBlok=9)
                    _bmod(2, tipo=1, gTog=10, dst=[9, 0, 0, 0])
                    _bmod(3, tipo=1, gTog=11, dst=[3, 0, 0, 0], gBlok=9,
                          finBlok=1, veBlok=1)
                    _bmod(4, tipo=1, gTog=12, dst=[4, 0, 0, 0], gBlok=9, finBlok=1)
                    _bmod(5, tipo=1, gTog=13, dst=[5, 0, 0, 0], gBlok=9, veBlok=1)
                    _bc = os.path.join(tmp, 'blok.json')
                    json.dump(_bj, open(_bc, 'w', encoding='utf-8'))
                    _bg = os.path.join(tmp, 'blok.gpc')
                    _nomeb = 'o BLOK bloqueia ou finaliza, no fisico ou no DELTA'
                    _rb = roda(['node', GERA, app_tmp, _bc, _bg], cwd=AQUI)
                    _okb, _resb = (False, (_rb.stderr or '').strip()[-90:]) \
                        if _rb.returncode != 0 else constroi(_bg, 'blok', tmp)
                    if not _okb:
                        passo(_nomeb, False, str(_resb))
                    else:
                        def _bt(rot, saidas):
                            _r = roda([_resb['harness']] + [str(x) for x in saidas],
                                      entrada=rot)
                            _t = {str(x): [] for x in saidas}
                            for _l in (_r.stdout or '').split('\n'):
                                _mm = re.match(r'\s*(\d+)\s+out(\d+)=(-?\d+)', _l)
                                if _mm:
                                    _t[_mm.group(2)].append((int(_mm.group(1)),
                                                             int(_mm.group(3))))
                            return _t
                        # cena 1, o BLOK FISICO: CROSS liga o 01 e CIRCLE liga o 02; o
                        # SQUARE fica segurado de 600 a 900. O 01 cai e FICA; o 02 volta.
                        _c1 = _bt('300 6 100\n310 7 100\n350 6 0\n360 7 0\n'
                                  '600 8 100\n900 8 0\nEND 1400\n', [0, 1])
                        # cena 2, o BLOK vendo o DELTA: UP, DOWN e LEFT ligam o 04, o 05 e
                        # o 06; o TRIANGLE aos 600 liga o 03, que trava o SQUARE, e aos
                        # 1000 o desliga. Ninguem aperta o SQUARE em nenhum instante.
                        # O atraso de uma volta (610, e nao 600) e o mesmo do item 10: o
                        # gatilho le o que o DELTA escreveu no quadro ANTERIOR.
                        _c2 = _bt('300 10 100\n310 11 100\n320 12 100\n350 10 0\n'
                                  '360 11 0\n370 12 0\n600 9 100\n640 9 0\n'
                                  '1000 9 100\n1040 9 0\nEND 1500\n', [2, 3, 4, 8])
                        _espk = [
                            (_c1, '0', 'FINALIZA fisico (L1)',
                             [(0, 0), (300, 100), (600, 0)]),
                            (_c1, '1', 'BLOQUEIO fisico (L2)',
                             [(0, 0), (310, 100), (600, 0), (900, 100)]),
                            (_c2, '8', 'o tiro que escreve o SQUARE',
                             [(0, 0), (600, 100), (1000, 0)]),
                            (_c2, '2', 'FINALIZA FISC+DLT (L3)',
                             [(0, 0), (300, 100), (610, 0)]),
                            (_c2, '3', 'FINALIZA so fisico (R1)',
                             [(0, 0), (310, 100)]),
                            (_c2, '4', 'BLOQUEIO FISC+DLT (R2)',
                             [(0, 0), (320, 100), (610, 0), (1010, 100)]),
                        ]
                        _difk = ['%s: %s' % (_n, ' '.join('%d:%d' % x for x in _t[_k])
                                             or 'nada')
                                 for _t, _k, _n, _e in _espk if _t[_k] != _e]
                        passo(_nomeb, not _difk, '; '.join(_difk) if _difk else
                              'FINALIZA desliga e nao volta; BLOQUEIO devolve; '
                              'o VE vale nos dois modos e so para quem o marcou')

                    # --- 11. o BETA SEM ALFA (1.0.27) --------------------------
                    # Tres MODs sem ALFA ligados pelo TOGGLE no L2 (indice 1), apertado a
                    # 80% duas vezes. O MULT e a intensidade e o DIR NEG e o sinal:
                    #   a) STATIC x0.5 NEG trava LY em -50 e UP em 50 (era LY +100, UP 100);
                    #   b) DIRECT x0.5 NEG acompanha o L2: RX -40 e DOWN 40, e se encerra ao
                    #      soltar — o autoencerramento olha o valor CRU, nao o escalado;
                    #   c) TURBO x0.3 pulsa LEFT a 30 por 150 ms (era 100).
                    # O 2o aperto desliga o STATIC e religa os outros dois. Provado contra o
                    # script da 1.0.26, que ignora o BETA sem ALFA e reprova nos tres.
                    _tb = _du('500 1 80\n800 1 0\n1200 1 80\n1300 1 0\nEND 2000\n',
                              [19, 10, 20, 11, 12])
                    _espb = {'19': [(0, 0), (500, -50), (1200, 0)],
                             '10': [(0, 0), (500, 50), (1200, 0)],
                             '20': [(0, 0), (500, -40), (800, 0), (1200, -40), (1300, 0)],
                             '11': [(0, 0), (500, 40), (800, 0), (1200, 40), (1300, 0)],
                             '12': [(0, 0), (500, 30), (650, 0), (1200, 30), (1350, 0)]}
                    _difb = ['%s: %s' % (_n, ' '.join('%d:%d' % x for x in _tb[_k]))
                             for _k, _n in (('19', 'LY do STATIC'), ('10', 'UP do STATIC'),
                                            ('20', 'RX do DIRECT'), ('11', 'DOWN do DIRECT'),
                                            ('12', 'LEFT do TURBO'))
                             if _tb[_k] != _espb[_k]]
                    passo('o BETA sem ALFA da a intensidade e o sinal da resposta',
                          not _difb, '; '.join(_difb) if _difb else
                          'STATIC LY -50, DIRECT RX -40 ate soltar, TURBO a 30')

                    # --- 12. o FINALIZA COM ALFA FINALIZA (1.0.12/1.0.34) -----
                    # O Aplicar_RespOff_Inst nunca foi um "desliga": ele SINCRONIZA a
                    # supressao com a resposta do Inst_Esta_Ativa. Nos cinco pontos em que
                    # um gatilho em FINALIZA desliga a instancia, isso se fechava num
                    # circulo: o Tem_Gatilho_Estado DESCONTA os marcados FINALIZA (v7b, e
                    # com razao — um FINALIZA nao liga nada), e havendo ALFA uma instancia
                    # sem gatilho de estado e SEMPRE ATIVA; entao o Inst_Esta_Ativa dizia
                    # "ativa" no mesmo quadro e a limpeza desfazia o desligamento uma linha
                    # depois. Com ALFA, marcar FINALIZA deixava os quatro gatilhos inertes.
                    # O MOD_16: ALFA no L3 (DIRECT -> CROSS), TOGGLE no TRIANGLE em
                    # FINALIZA. L3 500-900, TRIANGLE 600-620, L3 de novo em 1000.
                    #   certo        : sobe 500, CAI ~600-620, e o ALFA religa em 1000
                    #   1.0.11 e antes: sobe 500 e SO cai aos 900, quando o L3 sai
                    _rtf = _du('500 2 100\n600 9 100\n620 9 0\n900 2 0\n'
                               '1000 2 100\n1100 2 0\nEND 1500\n', [6, 8])
                    _tf = _rtf['6']
                    _tf = [x for x in _tf if not (x[0] == 0 and x[1] == 0)]
                    _okf = (len(_tf) == 4 and _tf[0] == (500, 100)
                            and 600 <= _tf[1][0] <= 630 and _tf[1][1] == 0
                            and _tf[2] == (1000, 100) and _tf[3] == (1100, 0))
                    passo('um GAMA marcado FINALIZA finaliza, mesmo havendo ALFA',
                          _okf, ' '.join('%d:%d' % x for x in _tf) if not _okf else
                          'TOGGLE FIN corta aos %d ms; o ALFA religa aos 1000' % _tf[1][0])

                    # --- 13. O GAMA EM ALTERNA E CHAVE (1.0.35) --------
                    # A outra metade do modelo do Daniel: "quando ALFA e GAMA estao no
                    # mesmo MOD, GAMA vira uma CHAVE de ativacao/desativacao do ALFA no
                    # modo alterna, ou so finaliza no modo finalizar". O MOD_17 e o MOD_16
                    # com a MESMA entrada e o modo trocado, e o mesmo roteiro separa os
                    # dois: desligada a chave, a reentrada do L3 aos 1000 NAO pode
                    # ressuscitar a resposta.
                    #   certo        : sobe 500, cai ~600, e FICA CAIDA (so duas transicoes)
                    #   1.0.34 e antes: igual ao FINALIZA — o ALFA religava aos 1000, porque
                    #                   o Gatilho_Alterna_G devolvia "so desliga" havendo
                    #                   ALFA e o Religa_Fonte remarcava o Inst_Ativa
                    _tk = [x for x in _rtf['8'] if not (x[0] == 0 and x[1] == 0)]
                    _okk = (len(_tk) == 2 and _tk[0] == (500, 100)
                            and 600 <= _tk[1][0] <= 630 and _tk[1][1] == 0)
                    passo('um GAMA em ALTERNA e chave: desligado, o ALFA nao religa',
                          _okk, ' '.join('%d:%d' % x for x in _tk) if not _okk else
                          'a chave caiu aos %d ms e o L3 nao a levantou' % _tk[1][0])

                    # --- 14. O AUTO-FIM DO STATIC RENOVA (1.0.36) ------
                    # Modelo do Daniel sobre os auto-finalizadores dos DELTAs: "se dentro
                    # da janela de tempo de encerramento vier outra chamada de ativacao, o
                    # tempo se renova". O relogio mora no TrbSt_X e so acumulava: com a
                    # trava do STATIC ja de pe, nada o zerava.
                    # R3 aos 500 abre a janela de 500 ms (venceria aos 1000). O R3 volta
                    # aos 800, dentro dela: renovando, vence aos 1300.
                    #   certo        : sobe 500, cai 1300
                    #   1.0.35 e antes: sobe 500, cai 1000 (a 2a chamada nao renovou nada)
                    _tn = [x for x in _du('500 5 100\n520 5 0\n800 5 100\n820 5 0\n'
                                          'END 1800\n', [13])['13']
                           if not (x[0] == 0 and x[1] == 0)]
                    _okn = (len(_tn) == 2 and _tn[0] == (500, 100)
                            and 1290 <= _tn[1][0] <= 1310 and _tn[1][1] == 0)
                    passo('uma chamada nova renova a janela do AUTO-FIM do STATIC',
                          _okn, ' '.join('%d:%d' % x for x in _tn) if not _okn else
                          'a janela de 500 ms, renovada aos 800, venceu aos %d' % _tn[1][0])

                    # --- 15. O DELAY VENCE NA HORA (1.0.38) ----------------
                    # O unico erro de tempo que o estudo do COMPORTAMENTO.md achou: o
                    # Delay_Passou() armava o prazo e, no MESMO quadro, ja descontava um
                    # get_rtime(). Sobravam 290 ms para contar onde a tabela dizia 300.
                    # Aqui o L1 sobe aos 500 com DELAY de 300: o RY tem de subir aos 800
                    # EXATOS — sem tolerancia, que e o que torna o teste capaz de pegar
                    # um quadro. Em 1.0.37 e antes ele sobe aos 790.
                    _td = [x for x in _du('500 0 100\n2000 0 0\nEND 2400\n', [21])['21']
                           if not (x[0] == 0 and x[1] == 0)]
                    _okd = _td == [(800, 100), (2000, 0)]
                    passo('o DELAY de 300 ms vence aos 300, nao aos 290', _okd,
                          ' '.join('%d:%d' % x for x in _td) if not _okd else
                          'subiu aos 800 (500 + 300) e caiu com a fonte')

                    # --- 16. A JANELA DO SEGUNDO CLIQUE, UMA E CONFIGURAVEL (1.0.39) --
                    # Eram tres numeros a mao: 250 nos dominios, 250 no touchpad e 300 no
                    # 2CLK. Agora e um, vem do app no Config_Inicial (Dc_Cfg) e o molde
                    # deste portao pede 500 ms. O MOD_01 tem 2CLK no CROSS (indice 6) e
                    # escreve o TRIANGLE (out9).
                    #   a) dois cliques com 500 ms do 1o aperto ao 2o: ALTERNA
                    #   b) com 510 ms: nao alterna
                    # Em 1.0.38 e antes a janela era 300 a mao e (a) reprova: nada sai.
                    # O "+ get_rtime()" e o que faz 500 valer 500 e nao 490 — sem ele (b)
                    # passa mas (a) reprova por um quadro.
                    _difw = []
                    _tw1 = [x for x in _du('100 6 100\n120 6 0\n600 6 100\n620 6 0\n'
                                           'END 1200\n', [9])['9']
                            if not (x[0] == 0 and x[1] == 0)]
                    # o MOD_01 e DIRECT SEM ALFA: o destino espelha o botao do gatilho em
                    # tempo real (a "predisposicao" da v3t), entao sobe no 2o clique aos 600
                    # e cai na SOLTURA dele aos 620. O traco inteiro, sem tolerancia.
                    if _tw1 != [(600, 100), (620, 0)]:
                        _difw.append('500 ms nao alternou: ' +
                                     (' '.join('%d:%d' % x for x in _tw1) or 'nada'))
                    _tw2 = [x for x in _du('100 6 100\n120 6 0\n610 6 100\n630 6 0\n'
                                           'END 1200\n', [9])['9']
                            if not (x[0] == 0 and x[1] == 0)]
                    if _tw2:
                        _difw.append('510 ms alternou: ' + ' '.join('%d:%d' % x for x in _tw2))
                    passo('a janela do 2o clique vem do app e vale o que a tabela diz',
                          not _difw, '; '.join(_difw) if _difw else
                          'com 500 ms pedidos: 500 alterna, 510 nao')

                    # --- 17. O SINAL VALE COM FONTE DE BOTAO (1.0.40) -----------------
                    # Decisao do Daniel: com fonte de botao o MULT nao faz sentido, mas o
                    # SINAL faz. Ate a 1.0.39 o Executar_Estatc_Fonte zerava o Estatc_Neg
                    # na borda do travamento, e um botao SO conseguia travar um eixo para
                    # frente — qualquer DIR gravado era ignorado em silencio.
                    # O MOD_20 e ALFA SHARE (entrada 15) + STATIC + DIR NEG -> LX (out18).
                    #   espera-se -100, travado, e que fique travado depois de soltar.
                    # Em 1.0.39 e antes isto devolve +100: e o que torna o teste capaz de
                    # pegar a regressao.
                    _tn = [x for x in _du('500 15 100\n600 15 0\nEND 1200\n', [18])['18']
                           if not (x[0] == 0 and x[1] == 0)]
                    _difn = []
                    if _tn != [(500, -100)]:
                        _difn.append('esperado 500:-100 e nada mais, veio: ' +
                                     (' '.join('%d:%d' % x for x in _tn) or 'nada'))
                    passo('o DIR vale no STATIC com fonte de botao', not _difn,
                          '; '.join(_difn) if _difn else
                          'SHARE trava o LX em -100 e fica travado depois de soltar')
finally:
    shutil.rmtree(tmp, ignore_errors=True)

# --- o IMPORTADOR de backup do Cronus (.znbk -> SPVARs -> MODs) --------------
# Tres leituras do mesmo mapa de bits: spvars() codifica, deSpvars() decodifica no app,
# decodifica.py decodifica na bancada. Um erro em qualquer uma nao da erro de compilacao,
# da configuracao trocada em silencio. Aqui as tres tem de concordar, e o caminho inteiro
# e o de verdade: o app gera, o Python embrulha num .znbk (zip com deflate, como o Zen
# Studio), o app abre o arquivo e importa. 80 MODs cobrindo a faixa de todo campo, mais
# um slot zerado e um de outro script, que tem de ser PULADOS e nao importados.
def _importador():
    import zipfile
    sys.path.insert(0, AQUI)
    import decodifica
    js = os.path.join(AQUI, 'testa_importa.js')
    d = tempfile.mkdtemp(prefix='dsig_znbk_')
    try:
        r = roda(['node', js, 'gera', APP, '20261110'], cwd=AQUI)
        if r.returncode != 0:
            return False, (r.stderr or r.stdout).strip().split('\n')[-1][:120]
        g = json.loads(r.stdout)
        zp = os.path.join(d, 'teste.znbk')
        # Mais dois slots de ARQUIVO ruim, que a bateria de 10/11 pegou: um spvars.json
        # corrompido abortava a importacao inteira, e um slot listado sem spvars.json
        # sumia calado. Os dois tem de virar PULADO, com os outros importados normalmente.
        n = len(g['slots'])
        with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as z:
            z.writestr('manifest.json', json.dumps({'format_version': 3, 'slots': [
                {'index': i, 'content_name': s['nome']} for i, s in enumerate(g['slots'])]
                + [{'index': n, 'content_name': 'Corrompido.gpc'},
                   {'index': n + 1, 'content_name': 'Sem_arquivo.gpc'}]}))
            for i, s in enumerate(g['slots']):
                z.writestr(f'slot-{i}/spvars.json', json.dumps(
                    [{'index': k, 'value': v} for k, v in enumerate(s['sv'])]))
            z.writestr(f'slot-{n}/spvars.json', '[{"index":0,')
            z.writestr('signature', b'\0' * 32)
        r = roda(['node', js, 'le', APP, zp], cwd=AQUI)
        if r.returncode != 0:
            return False, 'o app nao leu o .znbk: ' + (r.stderr or '').strip().split('\n')[-1][:100]
        imp = json.loads(r.stdout)
        if len(imp['jogos']) != 4 or len(imp['pulos']) != 4:
            return False, f'{len(imp["jogos"])} jogos e {len(imp["pulos"])} pulos; esperava 4 e 4'
        if not any('ilegíveis' in p for p in imp['pulos']) or \
           not any('não tem' in p for p in imp['pulos']):
            return False, 'slot corrompido ou sem arquivo nao foi listado como pulado: ' + \
                '; '.join(imp['pulos'])[:100]
        campos = [k for k in g['mods'][0][0] if k not in ('nota', 'excl', 'assoc', 'bloq')]
        n = 0
        for k, jogo in enumerate(imp['jogos']):
            py, err = decodifica.mods(g['slots'][k]['sv'])
            if err:
                return False, f'decodifica.py recusou o slot {k + 1}: {err}'
            for i, orig in enumerate(g['mods'][k]):
                app_m = jogo['mods'][i]
                for c in campos:
                    if app_m[c] != orig[c]:
                        return False, f'app: slot {k + 1} MOD {i + 1} {c} = {app_m[c]}, era {orig[c]}'
                    if c in py.get(i + 1, {}) and py[i + 1][c] != orig[c]:
                        return False, f'decodifica.py: slot {k + 1} MOD {i + 1} {c} = {py[i + 1][c]}, era {orig[c]}'
                if len(py) and (i + 1) not in py:
                    return False, f'decodifica.py perdeu o MOD {i + 1} do slot {k + 1}'
                n += 1
        return True, f'{n} MODs: app e decodifica.py devolvem o que o app gravou; 4 slots ruins pulados'
    finally:
        shutil.rmtree(d, ignore_errors=True)


try:
    passo('o importador .znbk desfaz o spvars() campo a campo', *_importador())
except Exception as _e:
    passo('o importador .znbk desfaz o spvars() campo a campo', False, f'{type(_e).__name__}: {_e}')

# --- a DOCUMENTACAO contra o codigo -----------------------------------------
# Escrevendo o README para o publico eu afirmei "firmware 2.3.2 ou mais novo". Nao existe
# essa medida em lugar nenhum do projeto — eu inventei um numero porque a frase pedia um,
# e nada teria pego, porque documentacao nao compila. Aqui ela passa a compilar: toda
# afirmacao verificavel do README e procurada no codigo.
#
# Roda POR ULTIMO de proposito: uma das afirmacoes e quantas verificacoes o portao tem, e
# o portao so sabe isso quando acaba. len(notas)+1 conta esta mesma.
try:
    import testa_doc
    # A RAIZ e onde o README e os arquivos servidos moram: a pasta de cima quando a
    # bancada esta em ferramentas/, a propria quando o layout e plano. Mesmo teste que o
    # embutir.py usa. Procurar o README ao lado da bancada era o mesmo defeito de
    # caminho, e apareceu na primeira prova do pacote: "README.md nao existe".
    _acima = os.path.dirname(AQUI)
    _RAIZ = _acima if os.path.isfile(os.path.join(_acima, 'index.html')) else AQUI
    _rm = os.path.join(_RAIZ, 'README.md')
    if os.path.exists(_rm):
        # A CONTAGEM DE VERIFICACOES SO VALE NUMA RODADA COMPLETA. Numa rodada que
        # abortou antes, len(notas) e o que chegou a rodar, nao o que o portao tem —
        # e comparar com o README produzia "o README diz 17, o codigo diz 5", um alarme
        # falso que competia com a falha de verdade pela atencao de quem le. Teste que
        # grita quando outro teste quebrou atrapalha o diagnostico em vez de ajudar.
        _nv = (len(notas) + 1) if not falhas else None
        _dok, _dmal, _dbem = testa_doc.confere(_rm, GPC, APP, _nv, _RAIZ)
        passo('o README nao contradiz o codigo', _dok,
              f'{len(_dbem)} afirmacoes conferidas' if _dok else '; '.join(_dmal)[:160])
    else:
        passo('o README nao contradiz o codigo', False, 'README.md nao existe')
except Exception as _e:
    passo('o README nao contradiz o codigo', False, f'{type(_e).__name__}: {_e}')

# --- o tripwire -------------------------------------------------------------
if hashes and not falhas:
    reg = {}
    if os.path.exists(REG):
        try:
            reg = json.load(open(REG))
        except Exception:
            reg = {}
    ant = reg.get('_ultimo')
    antes = reg.get(ant, {}) if ant else {}
    for k, v in hashes.items():
        if antes.get(k) and antes[k] != v:
            print(f'  AVISO: o hash de comportamento ({k}) mudou de {antes[k]} para {v}')
            print(f'         vindo da {ant}. Se a mudanca era intencional, siga; se nao,')
            print(f'         alguma coisa alterou o comportamento sem voce pedir.')
        elif antes.get(k) == v:
            print(f'  hash {k}: inalterado desde a {ant}')
    reg[VERSAO] = hashes
    reg['_ultimo'] = VERSAO
    json.dump(reg, open(REG, 'w'), indent=2)

if falhas:
    print('  (hash nao registrado: so rodada aprovada vira linha de base)')
    print(f'  => PORTAO FECHADO: {len(falhas)} de {len(notas)} reprovaram -> ' + '; '.join(falhas))
    sys.exit(1)
print(f'  => portao aberto: {len(notas)} verificacoes de comportamento passaram')
