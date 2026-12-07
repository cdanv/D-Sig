# mede_oled.py — O QUE CADA TELA DO OLED MOSTRA, medido.
#
# Era a unica coluna do MANUAL.md sem instrumento. As outras baterias perguntam "a resposta
# saiu?" ou "o sinal chegou ao jogo?"; nenhuma delas ve o visor, e "o que cada tela mostra"
# ficava LIDO no codigo — que e a coluna do meio, nao a terceira.
#
# COMO: o sim/gpcrt.h passou a relatar cada print (ver o comentario la: &NOME[0] recupera o
# ponteiro da string, que e a semantica do print do GPC). O sim/tela.c percorre as telas
# pelo proprio Update_OLED. Nada disso muda a saida dos outros nove instrumentos: sem
# DSIG_OLED no ambiente o comportamento e byte a byte o de antes.
#
# DUAS ARMADILHAS, as duas pagas aqui e registradas no sim/tela.c:
#   1. escolher a tela SALTA a funcao Mnu_* dela, e varias calculam o estado de que o
#      desenho depende;
#   2. as telas do wizard HERDAM estado das anteriores — a BETA desenha conforme o
#      Wz_Fonte_Tipo, carregado na pre-carga da tela 100. Pular para a 101 dava as cinco
#      categorias de fonte IDENTICAS, e parecia dizer que o aparelho ignora a categoria.
#      Ele nao ignora. A cadeia e sempre percorrida inteira.
#
# uso: python3 ferramentas/mede_oled.py            as telas, com um MOD vazio
#      python3 ferramentas/mede_oled.py beta       a tela BETA nas quatro categorias
import os, re, subprocess, sys, tempfile
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import medir as M

SIM = os.path.join(AQUI, 'sim')
tmp = tempfile.mkdtemp(prefix='oled-')
c, exe = os.path.join(tmp, 'script.c'), os.path.join(tmp, 'tela')

def roda(args, **kw):
    r = subprocess.run(args, capture_output=True, text=True, **kw)
    if r.returncode:
        raise SystemExit('%s:\n%s' % (args[0], (r.stderr or r.stdout)[-600:]))
    return r.stdout

roda([sys.executable, os.path.join(SIM, 'gpc2c.py'), M.GPC, c])
roda(['gcc', '-w', '-Werror=implicit-function-declaration', '-O1', '-I' + SIM,
      '-o', exe, os.path.join(SIM, 'tela.c'), c])
AMB = dict(os.environ, DSIG_OLED='1')

def desenha(sp=None, rola=None):
    args = [exe]
    if sp:   args += [str(x) for x in sp]
    if rola: args += [str(rola[0]), str(rola[1])]
    return roda(args, env=AMB)

def mostra(saida, titulo=None, so=None):
    """Imprime o visor de cada secao: a posicao e o texto, na ordem em que foram escritos.

    O CORTE NO PRIMEIRO @CLS NAO E COSMETICO, e errei nas duas pontas antes de acertar.
    O fluxo e este:

        [voltas da tela 1]  @CLS + desenhos
        ===== tela 1 =====
        @CLS + desenhos     <- o visor da tela 1
        [voltas da tela 2]  @CLS + desenhos     <- ainda DENTRO da secao 1
        ===== tela 2 =====

    As voltas rodam antes do cabecalho de proposito, para que a Mnu_* calcule o seu
    estado. Sem corte nenhum, a tela de status saia com as linhas da lista grudadas
    embaixo. Cortando no ULTIMO @CLS, cada secao mostrava a tela SEGUINTE — um relatorio
    inteiro deslocado em um, e deslocamento assim nao da sinal: toda tela tem titulo
    plausivel. E o PRIMEIRO bloco, que e o Update_OLED desta tela.
    """
    for cab, corpo in re.findall(r'=====([^\n]*)=====\n(.*?)(?=\n=====|\Z)', saida, re.S):
        if so and not cab.strip().startswith(so):
            continue
        print('  %s' % ((titulo + ' — ' if titulo else '') + cab.strip()))
        corpo = corpo.split('@CLS')[1] if '@CLS' in corpo else corpo
        for l in corpo.splitlines():
            if l.startswith('@T '):
                x, y, f, txt = l[3:].split(' ', 3)
                print('      y=%-3s x=%-3s f%s  %s' % (y, x, f, txt))
        print()

if len(sys.argv) > 1 and sys.argv[1] == 'beta':
    # A BETA e a tela que mais muda, porque ela ESCONDE o que nao vale para a categoria.
    CASOS = [('sem ALFA',    {'d1': 1}),
             ('ALFA de EIXO (LY)',    {'d1': 1, 'fonte': M.if_('LY')}),
             ('ALFA de GATILHO (L2)', {'d1': 1, 'fonte': M.if_('L2')}),
             ('ALFA de BOTAO (CROSS)',{'d1': 1, 'fonte': M.if_('CROSS')})]
    for n in (0, 2, 3):
        print('=== a tela BETA com %s ===' % ('nenhum DOWN' if not n else '%d DOWNs' % n))
        for rot, mod in CASOS:
            sp = M.trincas({'0': mod})['0']['sp']
            s = desenha(sp, (101, n) if n else None)
            mostra(s, rot, so='101')
else:
    print('=== as telas, com um MOD vazio ===')
    mostra(desenha())
