#!/usr/bin/env python3
"""medir.py — o BANCO DE MEDICAO de resposta. Diz QUANTOS MILISSEGUNDOS.

POR QUE ISTO EXISTE, e por que nao e teste. O testa_sim.py e um portao: ele responde SIM
ou NAO — o destino subiu, o prazo venceu, a mascara nao truncou — e reprova a publicacao
quando a resposta muda. Nenhuma das suas verificacoes diz quanto tempo as coisas levam. E
"quanto tempo" e a pergunta de quem joga com o corpo limitado: entre encostar no botao e o
jogo receber o sinal, quantos milissegundos passam, e esse numero e sempre o mesmo?

Este arquivo nao reprova nada. Ele mede, e o numero sai na tela para uma pessoa olhar.

O QUE ELE MEDE e o par APP + SCRIPT, nao o script sozinho: cada configuracao e montada
chamando o spvars() do index.html que esta ao lado (via casos.js), e nao escrevendo bits a
mao. Foi divergencia entre app e script que produziu os bugs mais caros deste projeto.

O RELOGIO e o quadro do Cronus, get_rtime() = 10 ms, e e tambem a resolucao: nenhuma
medida daqui distingue menos de 10 ms. Uma resposta de "0 ms" significa NO MESMO QUADRO do
gesto, nao instantanea. O que ancora isso no hardware e o TURBO de 150/50 ms, o unico
numero deste projeto medido nos dois lugares: 150/50 aqui, 149,8/50,1 ms no PLOT do Device
Monitor do aparelho do Daniel.

uso:  python3 medir.py              todas as baterias
      python3 medir.py gama delta   so estas
baterias: dominio gama delta beta zeta menu carga tremor ancora
"""
import json
import os
import re
import subprocess
import sys
import tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))
APP  = os.path.join(AQUI, '..', 'index.html')
GPC  = os.path.join(AQUI, '..', 'D-Sig.gpc')
SIM  = os.path.join(AQUI, 'sim')

# Os indices do gpcrt.h (o simulador), que NAO sao os indices das listas do app.
BOT = {'L1':0,'L2':1,'L3':2,'R1':3,'R2':4,'R3':5,'CROSS':6,'CIRCLE':7,'SQUARE':8,
       'TRIANGLE':9,'UP':10,'DOWN':11,'LEFT':12,'RIGHT':13,'TOUCH':14,'SHARE':15,
       'OPTIONS':16,'PS':17,'LX':18,'LY':19,'RX':20,'RY':21,
       # os indices do touchpad, do gpcrt.h. Nao sao botoes nem destinos: entram aqui
       # porque TOUCH_X e TOUCH_Y SAO fontes, e sem eles o banco nao sabe alimenta-las.
       'FINGER1':22,'FINGER2':23,'FINGER1X':24,'FINGER1Y':25,'FINGER2X':26,'FINGER2Y':27}
# As tres listas do app, que sao tres listas diferentes de propósito: TOUCH e SHARE podem
# ser GATILHO mas nao DESTINO, e os eixos podem ser DESTINO mas nao GATILHO.
BOTOES   = ['---','L1','L2','L3','R1','R2','R3','CROSS','CIRCLE','SQUARE','TRIANGLE',
            'UP','DOWN','LEFT','RIGHT','TOUCH','SHARE']
DESTINOS = ['---','L1','L2','L3','R1','R2','R3','CROSS','CIRCLE','SQUARE','TRIANGLE',
            'LX','LY','RX','RY','UP','DOWN','LEFT','RIGHT']
FONTES   = ['---','TOUCH_X','TOUCH_Y','LX','LY','RX','RY','L1','L2','L3','R1','R2','R3',
            'CROSS','CIRCLE','SQUARE','TRIANGLE','UP','DOWN','LEFT','RIGHT','TOUCH','SHARE']
def g(n):   return BOT[n]
def ib(n):  return BOTOES.index(n)
def id_(n): return DESTINOS.index(n)
def if_(n): return FONTES.index(n)

# As tabelas de tempo, lidas do index.html ao lado — nao copiadas para ca. Copiar seria
# criar a terceira copia de cada tabela, que e exatamente o que a 1.0.9 acabou de desfazer.
def tabelas():
    s = open(APP, encoding='utf-8').read()
    def num(nome):
        m = re.search(r'var %s=\[(.*?)\];' % nome, s, re.S)
        return [int(x) for x in re.findall(r"'(\d+)ms'", m.group(1))] if m else []
    def comoff(nome):
        m = re.search(r'var %s=\[(.*?)\];' % nome, s, re.S)
        return [0 if x in ('OFF','---') else int(x[:-2])
                for x in re.findall(r"'([^']+)'", m.group(1))]
    t = {'TPASSO': num('TPASSO'), 'TAFTER': num('TAFTER'),
         'TDELAY': comoff('TDELAY'), 'TLAT': comoff('TLAT'), 'TAFIM': comoff('TAFIM'),
         # a janela do segundo clique: do JOGO, lida do app como as outras tabelas
         'TDCW_MS': num('TDCW')}
    # A THOLD e gerada por laco no app. Em vez de reproduzir a regra aqui, roda o laco.
    m = re.search(r'var THOLD=(\(function\(\)\{.*?\}\)\(\));', s, re.S)
    t['THOLD'] = [int(x[:-2]) for x in json.loads(subprocess.run(
        ['node', '-e', 'console.log(JSON.stringify(%s))' % m.group(1)],
        capture_output=True, text=True, check=True).stdout)]
    return t

# ---------------------------------------------------------------- o executavel
def constroi():
    """Transpila o .gpc publicado e compila o banco. O OBJETO DO SCRIPT leva
    -finstrument-functions e o do banco NAO: assim o contador conta as chamadas do script
    e nada do instrumento."""
    tmp = tempfile.mkdtemp(prefix='medir-')
    c = os.path.join(tmp, 'script.c')
    r = subprocess.run([sys.executable, os.path.join(SIM, 'gpc2c.py'), GPC, c],
                       capture_output=True, text=True)
    if r.returncode: raise SystemExit('transpilar: ' + r.stderr[-500:])
    for fonte, saida, extra in ((c, 'script.o', ['-finstrument-functions']),
                                (os.path.join(SIM, 'banco.c'), 'banco.o', [])):
        r = subprocess.run(['gcc', '-w', '-Werror=implicit-function-declaration', '-O1',
                            '-I' + SIM, '-c', '-o', os.path.join(tmp, saida), fonte] + extra,
                           capture_output=True, text=True)
        if r.returncode: raise SystemExit('gcc %s: %s' % (saida, r.stderr[-500:]))
    exe = os.path.join(tmp, 'banco')
    r = subprocess.run(['gcc', '-o', exe, os.path.join(tmp, 'banco.o'),
                        os.path.join(tmp, 'script.o')], capture_output=True, text=True)
    if r.returncode: raise SystemExit('gcc banco: ' + r.stderr[-500:])
    return exe

# QUAL LINHA. A linha antiga carrega a configuracao da EEPROM no init e passa por cima do
# que estiver nas SPVARs — semear por SP ali deixa o MOD mudo. Em vez de perguntar o nome
# do diretorio, pergunta ao script: quem le get_pvar e a linha com EEPROM.
EEPROM = 'get_pvar' in open(GPC, encoding='utf-8').read()
EXE = None

def trincas(spec):
    """Cada configuracao vira tres inteiros pelo spvars() DO APP (via casos.js)."""
    r = subprocess.run(['node', os.path.join(AQUI, 'casos.js'), APP],
                       input=json.dumps(spec), capture_output=True, text=True)
    if r.returncode: raise SystemExit('casos.js: ' + r.stderr[-500:])
    return json.loads(r.stdout)

def roda(roteiro):
    r = subprocess.run([EXE], input=roteiro, capture_output=True, text=True, timeout=180)
    if r.returncode: raise SystemExit('banco saiu %d: %s' % (r.returncode, r.stderr[-300:]))
    ev, marcas, cham = [], [], None
    estado = []
    for l in r.stdout.split('\n'):
        p = l.split()
        if not p: continue
        if   p[0] == '@': marcas.append(int(p[1]))
        elif p[0] == '#': cham = (int(p[2]), int(p[4]))
        elif p[0] == '$': estado.append(dict([('t', int(p[1]))] +
                          [(x.split('=')[0], int(x.split('=')[1])) for x in p[2:]]))
        else: ev.append((int(p[0]), int(p[1]), int(p[2])))
    roda.estado = estado
    return ev, marcas, cham

def cena(sp, ordens, watch=(), zeta=(), slot=1, boot='BOOT', fin=(), blok=(), janela=None):
    """Roteiro completo: observa, semeia, da boot, religa o ZETA e executa as ordens.
    zeta = lista de (mod, excl, assoc, bloq), cada mascara um bitmap (bit 0 = MOD_01).
    fin/blok = listas de (mod, valor). Como o ZETA, eles NAO moram nas tres SPVARs: o
    gerador os emite em Zeta_Fin()/Zeta_Blk(), e o Config_Zeta() do init os zera. Quem
    chama trincas() pega os valores prontos em ['fin'] e ['blok'] — ver cena_de()."""
    l = ['W ' + ' '.join(str(x) for x in watch)]
    tri = sp if isinstance(sp[0], (list, tuple)) else [sp]
    for k, t in enumerate(tri):
        n = slot + k
        if EEPROM:
            for q in range(3): l.append('E %d %d' % (3 * (n - 1) + q + 1, t[q]))
        else:
            l.append('SP %d %d %d %d' % (n, t[0], t[1], t[2]))
    if EEPROM: l.append('E 64 1')          # a marca de "migrado" do init da linha antiga
    l.append(boot)
    for n, e, a, b in zeta: l.append('Z %d %d %d %d' % (n, e, a, b))
    for n, v in fin:  l.append('F %d %d' % (n, v))
    for n, v in blok: l.append('L %d %d' % (n, v))
    # janela = o indice da janela do segundo clique (Dc_Cfg). E do JOGO: nao viaja nos
    # SPVARs, entao e ordem propria, depois do boot, como o ZETA.
    if janela is not None: l.append('J %d' % janela)
    if zeta or fin or blok: l += ['SUJO', 'T0']   # semear gasta quadros; o relogio volta a 0
    return '\n'.join(l + list(ordens) + ['Q']) + '\n'

def cena_de(casos, ordens, watch=(), zeta=(), slot=1, boot='BOOT', janela=None):
    """Como cena(), mas a partir da saida de trincas(): leva o fin/blok de cada MOD sem
    que quem mede tenha de lembrar deles. casos = lista de dicts {'sp','fin','blok'}."""
    cs = [casos] if isinstance(casos, dict) else list(casos)
    return cena([c['sp'] for c in cs], ordens, watch=watch, zeta=zeta, slot=slot, boot=boot,
                janela=janela,
                fin =[(slot + k, c['fin'])  for k, c in enumerate(cs) if c.get('fin')],
                blok=[(slot + k, c['blok']) for k, c in enumerate(cs) if c.get('blok')])

def toque(btn, dur_ms, folga_ms=0):
    o = ['I %d 100' % btn, 'S %d' % dur_ms, 'I %d 0' % btn]
    return o + (['S %d' % folga_ms] if folga_ms else [])

def subiu(ev, b):
    for t, bb, v in ev:
        if bb == b and v != 0: return t
    return None

def caiu(ev, b):
    """O instante em que b volta a zero DEPOIS de ter subido. A primeira linha do banco e
    a LINHA DE BASE e sai com t=0, igual a uma subida imediata — por isso nao se filtra por
    tempo: a base e zero, e esta funcao so olha depois de ver uma subida."""
    vis = False
    for t, bb, v in ev:
        if bb != b: continue
        if v != 0: vis = True
        elif vis: return t
    return None

CI, CR, SQ, L1, TR, R1, LY, RY = (g('CIRCLE'), g('CROSS'), g('SQUARE'), g('L1'),
                                  g('TRIANGLE'), g('R1'), g('LY'), g('RY'))
STATIC = {'d1': 1, 'tipo': 1, 'dst': [id_('SQUARE'), 0, 0, 0]}
TOG    = {'gTog': ib('CIRCLE')}
def sp1(**kw):
    e = dict(STATIC); e.update(kw); return trincas({'x': e})['x']['sp']
def cs1(**kw):
    """Como sp1, mas devolve o CASO inteiro — com o fin/blok que o Zeta_Fin/Zeta_Blk
    semeiam fora das tres SPVARs. Quem mede FINALIZA, VE ou BLOK precisa deste, nao do
    sp1: com o fin em zero o banco mede ALTERNA onde a tela diz FINALIZA."""
    e = dict(STATIC); e.update(kw); return trincas({'x': e})['x']

# ---------------------------------------------------------------- as baterias
def b_dominio(T):
    """O DOMINIO (PL_HAB). Quatro controles diferentes, mais o nativo.

    O modelo, nas palavras do Daniel: cada dominio e um controle diferente -- quatro jogos,
    ou quatro situacoes do mesmo jogo (em GTA, a pe / no veiculo / pescando / de bicicleta).
    Por isso NUNCA ha entrelacamento de condicao, funcao ou resposta entre dominios. Chamar
    um dominio o ativa; chamar outro derruba o ativo e assume; chamar o ativo desliga, e o
    controle fica como controle sem script. Quatro controles configurados e um nativo.

    Esta bateria mede cada frase desse paragrafo."""
    L1g, L3g, OP, F1, SH = g('L1'), g('L3'), g('OPTIONS'), 22, g('SHARE')
    sp = sp1(**TOG)

    print('1. O APARELHO LIGA SEM DOMINIO (CurrentMode nasce 0), e nesse estado o controle')
    print('   e NATIVO: o destino do MOD nao e escrito e os botoes fisicos passam inteiros.')
    ev, _, _ = roda(cena(sp, ['V'] + toque(CI, 20, 300) + ['V'], watch=[SQ], boot='BOOT0'))
    e = roda.estado
    print('     ao ligar: dominio=%d, MODs no script=%d, MODs ativos=%d' %
          (e[0]['dom'], e[0]['total'], e[0]['ativos']))
    print('     apertando o gatilho: %s' % ('a saida subiu' if any(v for t, b, v in ev)
                                            else 'NADA — nenhum MOD responde'))
    for rot, boot in (('sem dominio', 'BOOT0'), ('com dominio', 'BOOT')):
        ev, _, _ = roda(cena(sp, ['I %d 100' % CI, 'I %d 100' % F1, 'I %d 100' % SH, 'S 100'],
                             watch=[SQ, F1, SH, CI], boot=boot))
        d = {}
        for t, b, v in ev: d[b] = v
        print('     %-12s destino=%-4d  CIRCLE fisico=%-4d  dedo no touchpad=%-4d  SHARE=%d' %
              (rot, d.get(SQ, 0), d.get(CI, 0), d.get(F1, 0), d.get(SH, 0)))
    print('     O dominio liga mais do que os MODs: com ele, o SHARE deixa de chegar ao')
    print('     jogo (vira um toque no touchpad). A anulacao do dedo apoiado nasce')
    print('     DESLIGADA, e por isso o dedo passa nos dois casos.')

    print('\n2. O PL_HAB decide em qual dos quatro o MOD existe. Nao ha "todos" implicito:')
    print('   %-12s %-6s %s' % ('MOD nos', 'bits', 'responde em D1 / D2 / D3 / D4'))
    for rot, kw in (('nenhum', {}), ('D1', {'d1': 1}), ('D4', {'d4': 1}),
                    ('D1 e D4', {'d1': 1, 'd4': 1}),
                    ('os quatro', {'d1': 1, 'd2': 1, 'd3': 1, 'd4': 1})):
        e = dict(STATIC, **TOG); e['d1'] = 0; e.update(kw)
        s_ = trincas({'x': e})['x']['sp']
        col = []
        for d in (1, 2, 3, 4):
            ev, _, _ = roda(cena(s_, ['D %d' % d, 'S 50'] + toque(CI, 20, 300), watch=[SQ]))
            t_ = subiu(ev, SQ); col.append('%d ms' % t_ if t_ is not None else '---')
        print('   %-12s %-6d %s' % (rot, (s_[0] >> 1) & 15, '  '.join('%-8s' % c for c in col)))
    print('   MOD sem dominio nenhum nunca roda. No dominio errado ele fica CALADO.')

    print('\n3. OS QUATRO GESTOS (Ler_Dominios): L1+L3 duplo = D1, R1+R3 duplo = D2,')
    print('   segurar L1+L3 = D3, segurar R1+R3 = D4. Segurar sao 500 ms (TIME_HOLD).')
    print('   A janela do duplo e a MESMA do 2CLK desde a 1.0.39 — padrao 300 ms, sete valores')
    print('   na tabela, e o app a emite no Config_Inicial. Era 250 a mao (TIME_SHORT_PRESS,')
    print('   que saiu), efetivos 240 pelo quadro de abertura.')
    def gesto(rot, ordens):
        ev, _, _ = roda(cena(sp, ordens + ['V'], watch=[SQ], boot='BOOT0'))
        print('     %-42s -> dominio %d' % (rot, roda.estado[-1]['dom']))
    gesto('um clique so no L3', ['I %d 100' % L1g, 'S 30', 'I %d 100' % L3g, 'S 30',
                                 'I %d 0' % L3g, 'S 300', 'I %d 0' % L1g, 'S 50'])
    gesto('duplo clique rapido (50 ms de pausa)',
          ['I %d 100' % L1g, 'S 30', 'I %d 100' % L3g, 'S 30', 'I %d 0' % L3g, 'S 50',
           'I %d 100' % L3g, 'S 30', 'I %d 0' % L3g, 'S 50', 'I %d 0' % L1g, 'S 50'])
    gesto('duplo clique com 400 ms entre os apertos',
          ['I %d 100' % L1g, 'S 30', 'I %d 100' % L3g, 'S 30', 'I %d 0' % L3g, 'S 370',
           'I %d 100' % L3g, 'S 30', 'I %d 0' % L3g, 'S 50', 'I %d 0' % L1g, 'S 50'])
    print('     E A FRONTEIRA, que prova que a janela e a MESMA do 2CLK: o maior intervalo')
    print('     ENTRE OS DOIS APERTOS que ainda troca de dominio, por valor da tabela.')
    print('     (o relogio corre do PRIMEIRO APERTO, nao da soltura)')
    print('     %-5s %-9s %s' % ('idx', 'tabela', 'ultimo intervalo que troca'))
    for idx, ms in enumerate(T['TDCW_MS']):
        _ok = None
        for iv in range(ms - 30, ms + 31, 10):
            o = ['I %d 100' % L1g, 'S 30', 'I %d 100' % L3g, 'S 30', 'I %d 0' % L3g,
                 'S %d' % (iv - 30), 'I %d 100' % L3g, 'S 30', 'I %d 0' % L3g,
                 'I %d 0' % L1g, 'S 50', 'V']
            roda(cena(sp, o, watch=[SQ], boot='BOOT0', janela=idx))
            if roda.estado[-1]['dom'] == 1: _ok = iv
        print('     %-5d %-9s %s' % (idx, '%d ms' % ms, '%d ms' % _ok if _ok else '-'))
    print('     Os sete batem com a tabela do app: a janela dos dominios e a do 2CLK sao')
    print('     o mesmo numero, e o numero e o que a tela diz.')
    gesto('L3 segurado 600 ms, sem duplo',
          ['I %d 100' % L1g, 'S 30', 'I %d 100' % L3g, 'S 600', 'I %d 0' % L3g,
           'I %d 0' % L1g, 'S 50'])
    print('     A COLISAO: o duplo clique cujo SEGUNDO aperto nao e solto cai nos dois.')
    ev, _, _ = roda(cena(sp, ['I %d 100' % L1g, 'S 30', 'I %d 100' % L3g, 'S 30',
                              'I %d 0' % L3g, 'S 50', 'I %d 100' % L3g, 'S 50', 'V', 'S 550',
                              'V', 'I %d 0' % L3g, 'I %d 0' % L1g, 'S 50', 'V'],
                        watch=[SQ], boot='BOOT0'))
    print('     %s' % '  ->  '.join('t=%d dominio %d' % (x['t'], x['dom']) for x in roda.estado))
    print('     quem nao solta em 500 ms troca de dominio DUAS vezes e para no D3.')
    ev, _, _ = roda(cena(sp, ['I %d 100' % L1g, 'S 30', 'I %d 100' % L3g, 'S 30',
                              'I %d 0' % L3g, 'S 50', 'I %d 100' % L3g, 'S 30',
                              'I %d 0' % L3g, 'S 50'], watch=[L1g, L3g], boot='BOOT0'))
    print('     e o gesto NAO e consumido: o jogo recebe o L1 e os dois cliques do L3 ->')
    print('     %s' % ' '.join('%d:%s=%d' % (t, 'L1' if b == L1g else 'L3', v) for t, b, v in ev))

    print('\n4. A TROCA E UM RESET, nao um filtro. O Reset_Perfil zera o estado de execucao,')
    print('   trava toda instancia ate ela passar por REPOUSO, perde as janelas de HOLD e')
    print('   para as saidas com duracao (toque, vibracao, pisca).')
    s2 = trincas({'x': dict(STATIC, **TOG, d1=1, d2=1)})['x']['sp']
    ev, _, _ = roda(cena(s2, ['D 1'] + toque(CI, 20) + ['S 200', 'V', 'D 2', 'S 50', 'V',
                              'S 200', 'D 1', 'S 50', 'V', 'S 200'], watch=[SQ]))
    print('     um MOD que existe no D1 E no D2, ligado no D1, indo ao D2 e voltando:')
    print('     saida %s | %s' % (' '.join('%d:%s' % (t, 'sobe' if v else 'cai')
          for t, b, v in ev if not (t == 0 and v == 0)),
          ' '.join('dom%d:ativos=%d' % (x['dom'], x['ativos']) for x in roda.estado)))
    print('     o estado NAO atravessa a troca, nem no MOD que existe nos dois lados.')
    ev, _, _ = roda(cena(s2, ['D 1', 'I %d 100' % CI, 'S 100', 'D 2', 'S 300', 'V'], watch=[SQ]))
    print('     gatilho JA segurado na hora da troca -> MODs ativos = %d (precisa soltar'
          % roda.estado[-1]['ativos'])
    print('     e apertar de novo; e isto que impede o proprio L1 da troca de disparar um MOD)')

    print('\n5. SEM DOMINIO o menu de status nao abre (Menu_Disponivel), entao o caminho de')
    print('   volta a configuracao passa por ligar um dominio primeiro.')
    ev, _, _ = roda(cena(sp, ['I %d 100' % OP, 'S 40', 'I %d 0' % OP, 'S 60', 'V'],
                         watch=[SQ], boot='BOOT0'))
    print('     OPTIONS sozinho com dominio 0 -> menu = %d' % roda.estado[-1]['menu'])
    ev, _, _ = roda(cena(sp, toque(CI, 20) + ['S 200', 'X 1', 'S 200'], watch=[SQ]))
    print('     e desligar o dominio com um destino travado solta em %s ms' % caiu(ev, SQ))

def b_gama(T):
    print('OS CINCO GESTOS. Cada um e um gatilho; o DELTA aqui e STATIC para a subida ser')
    print('inequivoca. "0 ms" = no mesmo quadro do gesto.')
    sp = sp1(**TOG)
    print('\n   TOGGLE — na BORDA DO APERTO')
    for dur in (10, 20, 40, 1000):
        ev, _, _ = roda(cena(sp, toque(CI, dur, 400), watch=[SQ]))
        print('     aperto de %5d ms -> sobe em %s ms, e %s' % (dur, subiu(ev, SQ),
              'cai em %d ms' % caiu(ev, SQ) if caiu(ev, SQ) else 'fica de pe'))
    print('     um quadro de aperto (10 ms) basta. Segurar nao muda nada.')
    print('\n   HOLD "APOS" — N ms DEPOIS DO APERTO, e nao dispara se soltar antes')
    print('     %-8s %-10s %-10s %s' % ('idx', 'pedido', 'medido', 'erro'))
    for idx in (0, 5, 25, 39, 55, 62):
        sp = sp1(gHold=ib('CIRCLE'), gHoldT=idx, gHoldM=0)
        ev, _, _ = roda(cena(sp, ['I %d 100' % CI, 'S %d' % (T['THOLD'][idx] + 400),
                                  'I %d 0' % CI, 'S 200'], watch=[SQ]))
        s = subiu(ev, SQ)
        print('     %-8d %-10s %-10s %s' % (idx, '%d ms' % T['THOLD'][idx],
              '%s ms' % s, '%+d ms' % (s - T['THOLD'][idx]) if s is not None else '-'))
    sp = sp1(gHold=ib('CIRCLE'), gHoldT=26, gHoldM=0)
    ev, _, _ = roda(cena(sp, toque(CI, 300, 800), watch=[SQ]))
    print('     soltar em 300 ms um pedido de 350: %s' %
          ('sobe em %d' % subiu(ev, SQ) if subiu(ev, SQ) is not None else 'nao dispara'))
    print('\n   HOLD "ATE" — NA SOLTURA, se ela vier dentro do prazo (pedido: 350 ms)')
    sp = sp1(gHold=ib('CIRCLE'), gHoldT=26, gHoldM=1)
    for dur in (50, 200, 340, 350, 360, 600):
        ev, _, _ = roda(cena(sp, toque(CI, dur, 600), watch=[SQ]))
        s = subiu(ev, SQ)
        print('     soltou em %4d ms -> %s' % (dur,
              'sobe em %d ms' % s if s is not None else 'nao dispara'))
    print('\n   2CLK — na BORDA DO SEGUNDO APERTO, se ele vier dentro da janela')
    sp = sp1(g2clk=ib('CIRCLE'))
    lim = None
    for tot in range(100, 400, 10):
        ev, _, _ = roda(cena(sp, toque(CI, 10) + ['S %d' % (tot - 10)] + toque(CI, 10, 500),
                             watch=[SQ]))
        if subiu(ev, SQ) is None: lim = tot; break
    print('     do primeiro aperto ao segundo, o primeiro total que FALHA: %s ms' % lim)
    print('\n     A JANELA E CONFIGURAVEL desde a 1.0.39, e e UMA SO para os dominios, para o')
    print('     duplo-toque do touchpad e para o 2CLK de todo MOD — a mao e a mesma nos')
    print('     tres. Era 250 nos dois primeiros e 300 no terceiro, todos a mao. A tabela')
    print('     inteira, medida: o ultimo intervalo que ainda dispara e o primeiro que nao.')
    print('     %-5s %-9s %-14s %s' % ('idx', 'tabela', 'ultimo que vale', 'primeiro que nao'))
    for idx, ms in enumerate(T['TDCW_MS']):
        _ok = None; _nao = None
        for iv in range(ms - 30, ms + 31, 10):
            c = cs1(g2clk=ib('CROSS'))
            ev, _, _ = roda(cena_de(c, toque(CR, 20, iv - 20) + toque(CR, 20, 300),
                                    watch=[SQ], janela=idx))
            if [x for x in ev if x[1] == SQ and x[2] != 0]: _ok = iv
            elif _nao is None: _nao = iv
        print('     %-5d %-9s %-14s %s' % (idx, '%d ms' % ms,
              '%d ms' % _ok if _ok else '-', '%d ms' % _nao if _nao else '-'))
    print('     Erro zero nos sete: uma janela de N aceita o segundo clique em N e recusa')
    print('     em N+10. Ate a 1.0.38 uma janela de 300 aceitava so ate 290 — o quadro que')
    print('     ABRE a janela a consumia, o mesmo defeito do DELAY.')
    print('\n   AFTER — N ms DEPOIS DA SOLTURA (invariante a duracao do aperto)')
    print('     %-8s %-10s %-10s %s' % ('idx', 'pedido', 'da soltura', 'erro'))
    for idx in range(len(T['TAFTER'])):
        sp = sp1(gAfter=ib('CIRCLE'), gAfterT=idx)
        ev, _, _ = roda(cena(sp, toque(CI, 20, T['TAFTER'][idx] + 600), watch=[SQ]))
        s = subiu(ev, SQ)
        print('     %-8d %-10s %-10s %s' % (idx, '%d ms' % T['TAFTER'][idx],
              '%d ms' % (s - 20), '%+d ms' % (s - 20 - T['TAFTER'][idx])))
    # ------------------------------------------------------------------ 1.0.11+
    # O que vem daqui para baixo e para a secao 4 do MANUAL. Os cinco gestos acima
    # medem QUANDO cada gatilho dispara; estes medem O QUE ele faz com o MOD.
    def traco(ev, b, nome):
        for t, bb, v in ev:
            if bb != b: continue
            if t == 0 and v == 0: continue
            print('       %5d ms  %s = %d' % (t, nome, v))

    print('\n   ALTERNA x FINALIZA — a chave e o finalizador')
    print('     O modelo do Daniel: "quando ALFA e GAMA estao no mesmo MOD, GAMA vira uma')
    print('     CHAVE de ativacao/desativacao do ALFA no modo alterna, ou so finaliza no')
    print('     modo finalizar". As duas metades, medidas.')
    ALFA_D = {'tipo': 0, 'fonte': if_('CIRCLE')}
    print('\n     (a) ALFA no CIRCLE (DIRECT -> SQUARE), gatilho no TRIANGLE, e o TRIANGLE')
    print('         tocado com o CIRCLE SOLTO — so a chave pode mudar algo aqui:')
    print('         CIRCLE 0-150 | TRIANGLE 200 | CIRCLE 300-450 | TRIANGLE 500 | CIRCLE 600-750')
    _rot = ['I %d 100' % CI, 'S 150', 'I %d 0' % CI, 'S 50',
            'I %d 100' % TR, 'S 20', 'I %d 0' % TR, 'S 80',
            'I %d 100' % CI, 'S 150', 'I %d 0' % CI, 'S 50',
            'I %d 100' % TR, 'S 20', 'I %d 0' % TR, 'S 80',
            'I %d 100' % CI, 'S 150', 'I %d 0' % CI, 'S 50']
    for rot, fin in (('ALTERNA ', 0), ('FINALIZA', 1)):
        c = cs1(**ALFA_D, gTog=ib('TRIANGLE'), finTog=fin)
        ev, _, _ = roda(cena_de(c, _rot, watch=[SQ]))
        print('         %s %s' % (rot, ' '.join('%d:%d' % (t, v) for t, b, v in ev if b == SQ
                                                and not (t == 0 and v == 0))))
    print('         ALTERNA  desliga a chave aos 200: o 2o CIRCLE nao responde, e o')
    print('         TRIANGLE dos 500 a liga de volta. FINALIZA nao desliga chave nenhuma —')
    print('         ele so derruba resposta de pe, e aos 200 e aos 500 nao havia nenhuma.')
    print('\n     (b) o mesmo gatilho com o ALFA SEGURADO, que e onde o FINALIZA age:')
    for rot, fin in (('ALTERNA ', 0), ('FINALIZA', 1)):
        c = cs1(**ALFA_D, gTog=ib('TRIANGLE'), finTog=fin)
        ev, _, _ = roda(cena_de(c, ['I %d 100' % CI, 'S 100', 'I %d 100' % TR, 'S 20',
                                    'I %d 0' % TR, 'S 100', 'I %d 0' % CI, 'S 50',
                                    'I %d 100' % CI, 'S 150', 'I %d 0' % CI, 'S 50'], watch=[SQ]))
        print('         %s %s' % (rot, ' '.join('%d:%d' % (t, v) for t, b, v in ev if b == SQ
                                                and not (t == 0 and v == 0))))
    print('         Os dois cortam aos 100. A diferenca esta na volta: o FINALIZA deixa o')
    print('         ALFA religar aos 270, o ALTERNA nao — a chave esta desligada, e so o')
    print('         proprio gatilho a levanta.')
    print('\n     (c) e os quatro gestos cortam, nos dois modos (a 1.0.11 nao cortava')
    print('         NENHUM dos quatro em FINALIZA, e a 1.0.12 nao mantinha NENHUM')
    print('         desligado em ALTERNA):')
    GES = [('2CLK',   'g2clk',  'fin2clk',  {},
            ['I %d 100' % TR, 'S 10', 'I %d 0' % TR, 'S 20',
             'I %d 100' % TR, 'S 10', 'I %d 0' % TR, 'S 200']),
           ('TOGGLE', 'gTog',   'finTog',   {},
            ['I %d 100' % TR, 'S 20', 'I %d 0' % TR, 'S 200']),
           ('HOLD',   'gHold',  'finHold',  {'gHoldT': 0, 'gHoldM': 0},
            ['I %d 100' % TR, 'S 120', 'I %d 0' % TR, 'S 200']),
           ('AFTER',  'gAfter', 'finAfter', {'gAfterT': 0},
            ['I %d 100' % TR, 'S 20', 'I %d 0' % TR, 'S 400'])]
    print('         %-10s %-24s %s' % ('gesto', 'ALTERNA: corta e mantem', 'FINALIZA: corta e o ALFA volta'))
    for nome, kg, kf, kx, gesto in GES:
        lin = []
        for fin in (0, 1):
            kw = dict(ALFA_D); kw.update(kx); kw[kg] = ib('TRIANGLE'); kw[kf] = fin
            c = cs1(**kw)
            ev, _, _ = roda(cena_de(c, ['I %d 100' % CI, 'S 100'] + gesto +
                                       ['I %d 0' % CI, 'S 50', 'I %d 100' % CI, 'S 150',
                                        'I %d 0' % CI, 'S 50'], watch=[SQ]))
            q = caiu(ev, SQ)
            volta = None
            if q is not None:
                for t, bb, val in ev:
                    if bb == SQ and t > q and val != 0: volta = t; break
            lin.append('NAO CORTA' if q is None else
                       'corta %d, volta %d' % (q, volta) if volta else 'corta %d, mantem' % q)
        print('         %-10s %-24s %s' % (nome, lin[0], lin[1]))
    print('\n     SEM ALFA a escolha tambem vale, e e aqui que ela sempre valeu (STATIC,')
    print('     gatilho no CIRCLE, dois apertos no mesmo botao):')
    for rot, fin in (('ALTERNA ', 0), ('FINALIZA', 1)):
        c = cs1(gTog=ib('CIRCLE'), finTog=fin)
        ev, _, _ = roda(cena_de(c, toque(CI, 20, 200) + toque(CI, 20, 200), watch=[SQ]))
        s, q = subiu(ev, SQ), caiu(ev, SQ)
        print('     %s 1o aperto %s, 2o aperto %s' % (rot,
              'ligou em %d ms' % s if s is not None else 'NAO LIGOU',
              'desligou em %d ms' % q if q is not None else 'nao desligou'))
    print('     O FINALIZA sem ALFA nao liga nunca, e sem ALFA nada religa: o MOD nasce e')
    print('     morre inerte. Era o MOD_03 do futebol, e e por isso que o')
    print('     Tem_Gatilho_Estado desconta os FINALIZA — descontado, o MOD volta a ser')
    print('     adotavel pelo ZETA ASSOC, que e o unico caminho que lhe resta.')

    print('\n   BLOK — continuo e reversivel: suspende, nao finaliza')
    c = cs1(**ALFA_D, gBlok=ib('TRIANGLE'))
    ev, _, _ = roda(cena_de(c, ['I %d 100' % CI, 'S 100', 'I %d 100' % TR, 'S 100',
                                'I %d 0' % TR, 'S 100', 'I %d 0' % CI, 'S 100'], watch=[SQ]))
    traco(ev, SQ, 'SQUARE')
    print('     Enquanto o TRIANGLE esta apertado o SQUARE cai; soltando, VOLTA sem')
    print('     precisar de novo acionamento do ALFA. E o unico gatilho que nao mexe no')
    print('     estado do MOD: ele para na porta da resposta (BTN_FN_Bloqueia_v3).')

    print('\n   VE — o gatilho que enxerga o DELTA de OUTRO MOD')
    print('     MOD 1: ALFA no CIRCLE, DIRECT -> SQUARE.')
    print('     MOD 2: sem ALFA, TOGGLE no SQUARE, STATIC -> TRIANGLE.')
    for rotulo, ve in (('sem VE (so o fisico)', 0), ('com VE marcado', 1)):
        c1 = cs1(**ALFA_D)
        m2 = {'d1': 1, 'tipo': 1, 'dst': [id_('TRIANGLE'), 0, 0, 0], 'gTog': ib('SQUARE')}
        if ve: m2['veTog'] = 1
        c2 = trincas({'x': m2})['x']
        ev, _, _ = roda(cena_de([c1, c2], toque(CI, 100, 300), watch=[SQ, TR]))
        s = subiu(ev, TR)
        print('     %-22s TRIANGLE %s' % (rotulo,
              'sobe em %d ms' % s if s is not None else 'nao sobe'))
    print('     O MOD 2 nunca viu um dedo: ele foi acionado pelo DELTA do MOD 1. E o que')
    print('     permite encadear MODs. Ve_Liga recusa o botao que e destino do PROPRIO MOD,')
    print('     entao nao ha como um MOD se acionar a si mesmo.')

    print('\n   OS QUATRO GATILHOS DE ESTADO SAO QUATRO MAOS NA MESMA CHAVE')
    print('     Um MOD so, sem ALFA, STATIC -> SQUARE. TOGGLE no CIRCLE, HOLD "APOS 50 ms"')
    print('     no TRIANGLE. Os dois em ALTERNA, os dois escrevendo o mesmo Inst_Ativa:')
    c = cs1(gTog=ib('CIRCLE'), gHold=ib('TRIANGLE'), gHoldT=0, gHoldM=0)
    ev, _, _ = roda(cena_de(c, toque(CI, 20, 200) + toque(TR, 150, 200) +
                               toque(CI, 20, 200), watch=[SQ]))
    traco(ev, SQ, 'SQUARE')
    print('     O TOGGLE ligou, o HOLD desligou, o TOGGLE ligou de novo. Nao sao dois')
    print('     estados: e um, e cada gatilho configurado e mais uma forma de virar.')
    print('\n     E daqui sai a regra do Daniel: so GAMA, UM gatilho liga e os OUTROS')
    print('     finalizam, varios no mesmo MOD. TOGGLE no CIRCLE em ALTERNA, HOLD no')
    print('     TRIANGLE em FINALIZA, 2CLK no L1 em FINALIZA:')
    c = cs1(gTog=ib('CIRCLE'), finTog=0,
            gHold=ib('TRIANGLE'), gHoldT=0, gHoldM=0, finHold=1,
            g2clk=ib('L1'), fin2clk=1)
    ev, _, _ = roda(cena_de(c, toque(CI, 20, 200)
                               + ['I %d 100' % TR, 'S 120', 'I %d 0' % TR, 'S 200']
                               + toque(CI, 20, 200)
                               + ['I %d 100' % L1, 'S 10', 'I %d 0' % L1, 'S 30',
                                  'I %d 100' % L1, 'S 10', 'I %d 0' % L1, 'S 200'],
                            watch=[SQ]))
    _qu = [(t, v) for t, b, v in ev if b == SQ and not (t == 0 and v == 0)]
    _rot = ['liga (TOGGLE)', 'finaliza (HOLD)', 'liga (TOGGLE)', 'finaliza (2CLK)']
    for _k, (_t, _v) in enumerate(_qu):
        print('       %5d ms  SQUARE = %-3d  %s' % (_t, _v, _rot[_k] if _k < len(_rot) else ''))
    print('     Dois finalizadores DIFERENTES derrubando o mesmo MOD, cada um com o seu')
    print('     gesto, e o mesmo gatilho religando entre eles.')

    print('\n   ALFA E GAMA, O QUE E COMUM E O QUE NAO E')
    print('     A regra do Daniel: "ALFA e GAMA sao absolutamente a mesma coisa; so deixam')
    print('     de ser a mesma coisa quando estao atuando juntas". Os tres casos:')
    c = cs1(**ALFA_D)
    ev, _, _ = roda(cena_de(c, toque(CI, 150, 200), watch=[SQ]))
    print('     1. SO ALFA (CIRCLE, DIRECT):           %s' %
          ' '.join('%d:%d' % (t, v) for t, b, v in ev if b == SQ and not (t == 0 and v == 0)))
    c = cs1(gTog=ib('CIRCLE'))
    ev, _, _ = roda(cena_de(c, toque(CI, 20, 300), watch=[SQ]))
    print('     2. SO GAMA (TOGGLE no CIRCLE, STATIC): %s' %
          ' '.join('%d:%d' % (t, v) for t, b, v in ev if b == SQ and not (t == 0 and v == 0)))
    print('        Sozinha, cada uma E o acionamento, e MODO, DELAY e BETA sao dela. O que')
    print('        difere e COMO cada uma da o sinal: o ALFA na ENTRADA (nivel: responde')
    print('        enquanto esta na zona), o GAMA na BORDA (o gesto) — menos HOLD APOS e')
    print('        BLOK, que tambem sao de entrada.')
    print('        Medido: so GAMA, o DELAY vale e o PASSIVO vale.')
    for d in (0, 1, 2):
        c = cs1(gTog=ib('CIRCLE'), delay=d)
        ev, _, _ = roda(cena_de(c, toque(CI, 20, 900), watch=[SQ]))
        _s = subiu(ev, SQ)
        print('          DELAY idx %d (%s) -> sobe em %s' % (d,
              '%d ms' % T['TDELAY'][d] if T['TDELAY'][d] else 'OFF',
              '%d ms' % _s if _s is not None else 'nao sobe'))
    for p in (0, 1):
        c = cs1(gTog=ib('CIRCLE'), passivo=p)
        ev, _, _ = roda(cena_de(c, toque(CI, 100, 200), watch=[SQ, CI]))
        _j = [(t, v) for t, b, v in ev if b == CI and not (t == 0 and v == 0)]
        print('          PASSIVO=%d -> o CIRCLE chega ao jogo? %s' % (p, 'sim: ' +
              ' '.join('%d:%d' % x for x in _j) if _j else 'NAO (suprimido)'))
    print('     3. AS DUAS: ai param de ser a mesma coisa. O GAMA deixa de ser fonte e')
    print('        vira CHAVE do ALFA (ou finalizador), e MODO, DELAY e BETA passam a ser')
    print('        so do ALFA. Medido com o gatilho em FINALIZA, que so corta e por isso nao')
    print('        confunde a leitura: ALFA no CIRCLE SEGURADO + TOGGLE no L2, THR_IN 50.')
    c = cs1(**ALFA_D, gTog=ib('L2'), finTog=1, tin=10)
    ev, _, _ = roda(cena_de(c, ['I %d 100' % CI, 'S 100', 'I %d 20' % g('L2'), 'S 50',
                                'I %d 0' % g('L2'), 'S 100', 'I %d 0' % CI, 'S 50'], watch=[SQ]))
    print('        um L2 em 20, FORA da zona, com a resposta de pe:  %s' %
          ' '.join('%d:%d' % (t, v) for t, b, v in ev if b == SQ and not (t == 0 and v == 0)))
    print('        cortou aos 100 — o gatilho VIU um L2 que o BETA teria barrado. Ali o')
    print('        BETA e do ALFA, nao dele.')
    c = cs1(gTog=ib('L2'), tin=10)
    ev, _, _ = roda(cena_de(c, ['I %d 20' % g('L2'), 'S 100', 'I %d 0' % g('L2'), 'S 100',
                                'I %d 80' % g('L2'), 'S 100', 'I %d 0' % g('L2'), 'S 100'], watch=[SQ]))
    print('        o MESMO MOD SEM ALFA, L2 em 20 e depois em 80:    %s' %
          ' '.join('%d:%d' % (t, v) for t, b, v in ev if b == SQ and not (t == 0 and v == 0)))
    print('        o 20 nao fez nada e o 80 ligou: sem ALFA o BETA e do GAMA, e fora da')
    print('        zona ele nao ve nem nivel nem borda (1.0.11).')
    print('     E a ordem que sustenta tudo isso esta no Run_Instance_v3: os quatro')
    print('     gatilhos correm ANTES do Inst_Esta_Ativa (por isso mandam no estado), e o')
    print('     Religa_Fonte corre entre os dois (por isso o ALFA religa o FINALIZA, e so')
    print('     ele — desde a 1.0.13 a linha do Inst_Ativa pertence a quem tem chave).')

def b_delta(T):
    """AS TRES SAIDAS. O modelo do Daniel: o DELTA e "o produto final que entregamos para o
    jogo, a parte que impacta diretamente no gameplay"."""
    print('AS TRES SAIDAS.')
    def tr(ev, b):
        return ' '.join('%d:%d' % (t, v) for t, bb, v in ev if bb == b
                        and not (t == 0 and v == 0)) or '(nada)'

    # ---------------------------------------------------------------- DIRECT
    print('\n   DIRECT — a resposta direta do sinal. Sobe na ENTRADA da fonte, desce quando')
    print('   ela sai da zona. Sem GAMA nenhum, e um remapeamento puro:')
    c = cs1(tipo=0, fonte=if_('CROSS'))
    ev, _, _ = roda(cena_de(c, toque(CR, 200, 200), watch=[SQ, CR]))
    print('     ALFA no CROSS -> SQUARE:  %s' % tr(ev, SQ))
    print('     o CROSS no jogo:          %s' % tr(ev, CR))
    print('     "com ou sem a propria fonte, dependendo do modo que se escolhe" — o MODO:')
    for p in (0, 1):
        c = cs1(tipo=0, fonte=if_('CROSS'), passivo=p)
        ev, _, _ = roda(cena_de(c, toque(CR, 200, 200), watch=[SQ, CR]))
        print('       %-8s SQUARE %-16s CROSS no jogo %s' % ('PASSIVO' if p else 'ATIVO',
              tr(ev, SQ), tr(ev, CR)))
    print('\n     E com GAMA como FONTE (sem ALFA) o DIRECT quase nao tem acesso: dos cinco,')
    print('     so o HOLD APOS entrega um comando util, porque e o unico que da sinal com o')
    print('     botao AINDA APERTADO. O resto dispara quando o botao ja esta solto, e o')
    print('     DIRECT espelha zero.')
    for nome, kw in (('TOGGLE',    dict(gTog=ib('CROSS'))),
                     ('2CLK',      dict(g2clk=ib('CROSS'))),
                     ('HOLD APOS', dict(gHold=ib('CROSS'), gHoldT=0, gHoldM=0)),
                     ('HOLD ATE',  dict(gHold=ib('CROSS'), gHoldT=26, gHoldM=1)),
                     ('AFTER',     dict(gAfter=ib('CROSS'), gAfterT=0))):
        c = cs1(tipo=0, **kw)
        ev, _, _ = roda(cena_de(c, toque(CR, 200, 400), watch=[SQ]))
        print('       %-10s %s' % (nome, tr(ev, SQ)))
    print('     O TOGGLE e a excecao parcial: ele arma a instancia e o destino espelha o')
    print('     botao do gatilho em tempo real (a "predisposicao" da v3t). Funciona, mas e')
    print('     um remapeamento que se inverte a cada aperto — e nao o que se quer de um')
    print('     gatilho. A funcao maior do GAMA aqui e ser CHAVE do ALFA (ver a bateria gama).')
    print('\n     O DELAY vale para o DIRECT com ALFA — "aceitavel ao DELAY". ALFA no CROSS')
    print('     segurado 1500 ms, DIRECT no SQUARE:')
    for d, rot in ((0, 'sem DELAY'), (1, '300 ms'), (2, '700 ms'), (3, '1200 ms')):
        c = cs1(tipo=0, fonte=if_('CROSS'), delay=d)
        ev, _, _ = roda(cena_de(c, toque(CR, 1500, 300), watch=[SQ]))
        print('       %-10s %s' % (rot, tr(ev, SQ)))
    print('     Sobe depois do DELAY e desce com a fonte — o DELAY atrasa a subida, nao')
    print('     estende a descida. A janela util encurta pelo tempo do DELAY. Os tres')
    print('     valores batem com a tabela: o quadro de ARMAR deixou de contar na 1.0.38.')
    print('\n     E o AUTO-FIM nao tem efeito nenhum no DIRECT — "nem precisa dizer que nao')
    print('     precisa de autofinalizador". AUTO-FIM 100 ms com a fonte segurada 600 ms:')
    for af, rot in ((0, 'AUTO-FIM OFF'), (2, 'AUTO-FIM 100 ms')):
        c = cs1(tipo=0, fonte=if_('CROSS'), autofim=af)
        ev, _, _ = roda(cena_de(c, toque(CR, 600, 300), watch=[SQ]))
        print('       %-16s %s' % (rot, tr(ev, SQ)))
    print('     E nao e que o motor ignore: o campo NUNCA CHEGA AO MOTOR. O spvars() do app')
    print('     empacota lat no TURBO, autofim no STATIC e ZERO no DIRECT (index.html, o')
    print('     campo compartilhado dos bits 18-21). A tela tambem nao o oferece. Os tres')
    print('     concordam — o DIRECT nao tem auto-finalizador porque nao ha onde guarda-lo.')

    # ---------------------------------------------------------------- STATIC
    print('\n   STATIC — o travamento. O MULT e O VALOR EM QUE TRAVA, nao um ganho — mas')
    print('   QUEM DECIDE SE O MULT VALE E A CATEGORIA DA FONTE, nao o destino. Tres')
    print('   caminhos diferentes no codigo, medidos nos dois tipos de destino:')
    L2 = g('L2')
    def trava(src, mult, dsti):
        kw = dict(tipo=1, mult=mult, dst=[dsti, 0, 0, 0])
        if src == 'nenhuma': kw['gTog'] = ib('CROSS'); o = toque(CR, 20, 300)
        elif src == 'botao':  kw['fonte'] = if_('CROSS'); o = ['I %d 100' % CR, 'S 300']
        elif src == 'gatilho': kw['fonte'] = if_('L2');  o = ['I %d 60' % L2, 'S 300']
        else:                  kw['fonte'] = if_('LY');  o = ['I %d 100' % LY, 'S 300']
        w = [dsti == id_('RY') and RY or SQ]
        ev, _, _ = roda(cena_de(cs1(**kw), o, watch=w))
        v = [vv for t, b, vv in ev if b == w[0] and vv != 0]
        return v[-1] if v else 0
    print('     %-22s %s' % ('FONTE', '  '.join('%-7s' % r for r in
          ('x0.1', 'x0.5', 'x1.0', 'x1.5', 'x1.9'))))
    for src, rot in (('nenhuma', 'nenhuma (GAMA e fonte)'), ('botao', 'botao (CROSS)'),
                     ('gatilho', 'gatilho (L2 a 60)'), ('eixo', 'eixo (LY a 100)')):
        for dsti, dr in ((id_('SQUARE'), 'dst BOTAO'), (id_('RY'), 'dst EIXO')):
            print('     %-22s %s   <- %s' % (rot if dr == 'dst BOTAO' else '',
                  '  '.join('%-7s' % trava(src, m, dsti) for m in (0, 4, 9, 14, 18)), dr))
    print('     O MULT e o valor em que trava — EXCETO com fonte de BOTAO, onde o')
    print('     Estatc_Val devolve 100 fixo. E a tela CONCORDA: com fonte de botao a secao')
    print('     BETA inteira nao e exibida, entao o campo nem existe para ser configurado.')
    print('     Codigo e tela coerentes entre si; a divergencia e com o modelo. Em todos os')
    print('     caminhos ACIMA DE x1.0 SATURA EM 100, inclusive no eixo: x1.1 a x1.9 nao')
    print('     se distinguem de x1.0 em lugar nenhum. E a saturacao de 3.5/3.8 outra vez.')
    print('\n     E o SINAL, que e o que de fato serve ao destino de EIXO. Travar um eixo')
    print('     PARA TRAS (-100) com destino RY, por caminho:')
    for src, rot, kw, o in (
            ('nenhuma', 'nenhuma + DIR NEG', dict(gTog=ib('CROSS'), dir=0), toque(CR, 20, 300)),
            ('botao',   'botao  + DIR NEG', dict(fonte=if_('CROSS'), dir=0), ['I %d 100' % CR, 'S 300']),
            ('eixo',    'eixo LY empurrado p/ -100', dict(fonte=if_('LY'), dir=1),
             ['I %d -100' % LY, 'S 300'])):
        ev, _, _ = roda(cena_de(cs1(tipo=1, dst=[id_('RY'), 0, 0, 0], **kw), o, watch=[RY]))
        v = [vv for t, b, vv in ev if b == RY and vv != 0]
        print('       %-26s %s' % (rot, v[-1] if v else 'fica em 0'))
    print('     Com fonte de BOTAO o STATIC so trava PARA UM LADO: o Estatc_Neg e zerado na')
    print('     borda do travamento, e o DIR nem e oferecido na tela (so aparece com fonte')
    print('     de EIXO, e como SINAL sem fonte). Para travar um eixo para tras a fonte tem')
    print('     de ser um eixo (que segue o lado atual, e com DIR ABS um MOD cobre os dois)')
    print('     ou nenhuma, com o SINAL NEGATIVO.')
    print('\n     O AUTO-FIM solta a trava. A tabela inteira:')
    print('     %-6s %-10s %-10s %s' % ('idx', 'tabela', 'duracao', 'erro'))
    for idx in range(len(T['TAFIM'])):
        c = cs1(tipo=1, gTog=ib('CROSS'), autofim=idx)
        ev, _, _ = roda(cena_de(c, toque(CR, 20) + ['S %d' % (T['TAFIM'][idx] + 900)], watch=[SQ]))
        s, q = subiu(ev, SQ), caiu(ev, SQ)
        print('     %-6d %-10s %-10s %s' % (idx, '%d ms' % T['TAFIM'][idx] if idx else 'OFF',
              '%d ms' % (q - s) if q is not None else 'nao cai',
              '%+d ms' % (q - s - T['TAFIM'][idx]) if q is not None else '(OFF e OFF)'))

    # ---------------------------------------------------------------- TURBO
    print('\n   O TURBO e o BETA (T3). O MULT ja esta medido acima como a altura do pulso.')
    print('   O THR_IN e o THR_OUT, com ALFA de EIXO no LY, passo 100, LAT 50, THR 20 a 60:')
    for v, rot in ((10, 'LY a 10  (abaixo)'), (40, 'LY a 40  (na janela)'),
                   (80, 'LY a 80  (acima do teto)')):
        c = cs1(tipo=2, fonte=if_('LY'), tin=4, tout=12, lat=5, tmp=[3] * 4, ciclos=0)
        ev, _, _ = roda(cena_de(c, ['I %d %d' % (LY, v), 'S 400'], watch=[SQ]))
        print('     %-22s %s' % (rot, tr(ev, SQ)))
    print('     A janela do BETA manda no TURBO como manda no DIRECT: fora dela a sequencia')
    print('     nao roda. Entao do BETA valem o MULT, o THR_IN e o THR_OUT; o que NAO vale e')
    print('     o DIR — o sinal dos eixos vem do MODO do TURBO (ABS/POS/NEG/ABSF), decisao')
    print('     escrita no Trb_Valor_Eixo e avisada na tela.')
    print('\n   T2 — "interage com ALFA e GAMA, com o GAMA de forma COMPLETA". Onde o DIRECT')
    print('   so aproveita o HOLD APOS (uma das cinco), o TURBO com cada um dos cinco como')
    print('   FONTE, sem ALFA: quatro passos de 100 ms no SQUARE, LAT 50, sem limite de')
    print('   ciclos. Cada gesto na cena que ele exige — o 2CLK leva dois toques:')
    for nome, kw, o in (
            ('TOGGLE',    dict(gTog=ib('CROSS')),                        toque(CR, 20, 700)),
            ('2CLK',      dict(g2clk=ib('CROSS')),                       toque(CR, 20, 80) + toque(CR, 20, 700)),
            ('HOLD APOS', dict(gHold=ib('CROSS'), gHoldT=0, gHoldM=0),   toque(CR, 700, 200)),
            ('HOLD ATE',  dict(gHold=ib('CROSS'), gHoldT=26, gHoldM=1),  toque(CR, 100, 700)),
            ('AFTER',     dict(gAfter=ib('CROSS'), gAfterT=0),           toque(CR, 20, 700))):
        c = cs1(tipo=2, lat=5, tmp=[3] * 4, ciclos=0, dst=[id_('SQUARE')] * 4, **kw)
        ev, _, _ = roda(cena_de(c, o, watch=[SQ]))
        print('     %-10s %s' % (nome, tr(ev, SQ)))
    print('     Os CINCO ligam o TURBO e ele pulsa sem parar — contra UMA das cinco no')
    print('     DIRECT. E a diferenca estrutural entre as saidas: o DIRECT precisa da fonte')
    print('     PRESENTE para espelhar, e so o HOLD APOS ainda esta com o botao apertado; o')
    print('     TURBO e o STATIC precisam so do INSTANTE que os liga, e qualquer gesto')
    print('     serve. Por isso "de forma completa".')
    print('\n   TURBO — o PASSO e a largura do pulso; a LAT e o silencio entre pulsos')
    print('     %-8s %-26s %s' % ('passo', 'pulsos medidos (LAT 50)', 'silencios'))
    for idx in range(len(T['TPASSO'])):
        c = cs1(tipo=2, gTog=ib('CROSS'), lat=5, tmp=[idx] * 4)
        ev, _, _ = roda(cena_de(c, toque(CR, 20) + ['S %d' % (T['TPASSO'][idx] * 5 + 600)], watch=[SQ]))
        t2 = [(t, v) for t, b, v in ev][1:]
        su = [t for t, v in t2 if v]; ca = [t for t, v in t2 if not v]
        dur = [ca[i] - su[i] for i in range(min(len(su), len(ca)))][:4]
        gap = [su[i+1] - ca[i] for i in range(min(len(su) - 1, len(ca)))][:3]
        print('     %-8s %-26s %s' % ('%d ms' % T['TPASSO'][idx], dur, gap))
    print('     %-8s %-26s %s' % ('LAT', 'pulsos (passo 100)', 'silencios'))
    for idx in (1, 5, 8, 10, 15):
        c = cs1(tipo=2, gTog=ib('CROSS'), lat=idx, tmp=[3] * 4)
        ev, _, _ = roda(cena_de(c, toque(CR, 20) + ['S 1200'], watch=[SQ]))
        t2 = [(t, v) for t, b, v in ev][1:]
        su = [t for t, v in t2 if v]; ca = [t for t, v in t2 if not v]
        dur = [ca[i] - su[i] for i in range(min(len(su), len(ca)))][:3]
        gap = [su[i+1] - ca[i] for i in range(min(len(su) - 1, len(ca)))][:3]
        print('     %-8s %-26s %s' % ('%d ms' % T['TLAT'][idx], dur, gap))
    print('\n   TURBO de quatro passos, cada um com seu tempo e seu destino:')
    c = cs1(tipo=2, gTog=ib('CROSS'), lat=5, tmp=[0, 3, 5, 7],
            dst=[id_('SQUARE'), id_('L1'), id_('CIRCLE'), id_('TRIANGLE')])
    ev, _, _ = roda(cena_de(c, toque(CR, 20) + ['S 1700'], watch=[SQ, L1, CI, TR]))
    nm = {SQ: 'SQUARE', L1: 'L1', CI: 'CIRCLE', TR: 'TRIANGLE'}
    for t, b, v in ev:
        if t == 0 and v == 0: continue
        print('     %5d ms  %-9s %s' % (t, nm[b], 'sobe' if v else 'cai'))
    print('\n   O PASSO VAZIO e silencio programavel — "soma de tempos de passos vazios')
    print('   para ampliar a dinamica de tempo". Quatro passos de 100 ms, LAT 0:')
    for rot, ds in (('SQUARE nos quatro      ', [id_('SQUARE')] * 4),
                    ('SQUARE, ---, ---, SQUARE', [id_('SQUARE'), 0, 0, id_('SQUARE')]),
                    ('SQUARE, ---, ---, ---  ', [id_('SQUARE'), 0, 0, 0])):
        c = cs1(tipo=2, gTog=ib('CROSS'), ciclos=1, lat=0, tmp=[3, 3, 3, 3], dst=ds)
        ev, _, _ = roda(cena_de(c, toque(CR, 20, 900), watch=[SQ]))
        print('     %s  %s' % (rot, tr(ev, SQ)))
    print('     Passos contiguos no mesmo destino se FUNDEM num pulso so (0-400); um passo')
    print('     vazio no meio vira silencio de 100 ms sem gastar destino.')
    print('\n   E o MULT e a ALTURA do pulso:')
    for mult, rot in ((0, 'x0.1'), (4, 'x0.5'), (9, 'x1.0')):
        c = cs1(tipo=2, gTog=ib('CROSS'), mult=mult, ciclos=1, lat=5, tmp=[3] * 4,
                dst=[id_('SQUARE'), 0, 0, 0])
        ev, _, _ = roda(cena_de(c, toque(CR, 20, 900), watch=[SQ]))
        vs = sorted(set(v for t, b, v in ev if b == SQ and v != 0))
        print('     MULT %-6s alturas: %s' % (rot, vs or 'nao sobe'))

    # ------------------------------------------------- os auto-finalizadores
    print('\n   OS AUTO-FINALIZADORES — os dois pontos em comum, no modelo do Daniel:')
    print('   "ao finalizar, fazem que as fontes voltem para o estado de NOVA CHAMADA"; e')
    print('   "se dentro da janela de encerramento vier outra chamada de ativacao, O TEMPO')
    print('   SE RENOVA". Medidos nos dois auto-finalizadores que existem.')
    print('\n     (a) STATIC com AUTO-FIM 500 ms, ALFA no CROSS:')
    for rot, ordens in (('um toque so      ', toque(CR, 20, 900)),
                        ('2o toque aos 300 ', toque(CR, 20, 280) + toque(CR, 20, 900)),
                        ('2o e 3o, 300 e 600', toque(CR, 20, 280) + toque(CR, 20, 280)
                                               + toque(CR, 20, 900))):
        c = cs1(tipo=1, autofim=4, fonte=if_('CROSS'))
        ev, _, _ = roda(cena_de(c, ordens, watch=[SQ]))
        print('       %s %s' % (rot, tr(ev, SQ)))
    print('       Cada entrada nova zera o relogio: 500, 800, 1100. Quem renova e a BORDA')
    print('       de entrada do ALFA, no Religa_Fonte (1.0.14).')
    print('\n     (b) o mesmo STATIC SEM ALFA, TOGGLE no CROSS:')
    for rot, ordens in (('um toque so     ', toque(CR, 20, 900)),
                        ('2o toque aos 300', toque(CR, 20, 280) + toque(CR, 20, 900))):
        c = cs1(tipo=1, autofim=4, gTog=ib('CROSS'))
        ev, _, _ = roda(cena_de(c, ordens, watch=[SQ]))
        print('       %s %s' % (rot, tr(ev, SQ)))
    print('       O 2o aperto RENOVA em vez de desligar — "o auto encerramento do STATIC')
    print('       coloca a fonte ALFA ou GAMA praticamente so para ativar" (Delta_Se_Encerra,')
    print('       1.0.14). Ate a 1.0.13 ele desligava o MOD no meio da janela.')
    print('\n     (c) TURBO por CICLOS, 2 ciclos, sem ALFA, TOGGLE no CROSS:')
    for rot, ordens in (('um toque so     ', toque(CR, 20, 900)),
                        ('2o toque aos 120', toque(CR, 20, 100) + toque(CR, 20, 900))):
        c = cs1(tipo=2, gTog=ib('CROSS'), ciclos=2, lat=5, tmp=[3] * 4)
        ev, _, _ = roda(cena_de(c, ordens, watch=[SQ]))
        print('       %s %s' % (rot, tr(ev, SQ)))
    print('       Reinicia a sequencia do primeiro passo. Ja era assim desde a 1.0.21, pelo')
    print('       Disparo_Unico — e foi dele que a regra do STATIC saiu.')
    print('\n     (d) os CICLOS encerram mesmo com a fonte AINDA acionada:')
    c = cs1(tipo=2, fonte=if_('CROSS'), ciclos=2, lat=5, tmp=[3] * 4)
    ev, _, _ = roda(cena_de(c, ['I %d 100' % CR, 'S 600', 'I %d 0' % CR, 'S 400'], watch=[SQ]))
    print('       ALFA no CROSS SEGURADO 600 ms: %s' % tr(ev, SQ))
    print('       dois ciclos e para, com o dedo ainda no botao.')
    print('\n     (e) o que INTERROMPE dentro da janela — AUTO-FIM 1000 ms, ALFA no CROSS,')
    print('         e o gatilho chega aos 300:')
    for nome, kw in (('TOGGLE FINALIZA', dict(gTog=ib('TRIANGLE'), finTog=1)),
                     ('BLOK           ', dict(gBlok=ib('TRIANGLE')))):
        c = cs1(tipo=1, autofim=5, fonte=if_('CROSS'), **kw)
        ev, _, _ = roda(cena_de(c, toque(CR, 20, 280) + toque(TR, 20, 900), watch=[SQ]))
        print('       %s %s' % (nome, tr(ev, SQ)))
    print('       O FINALIZA interrompe. O BLOK NAO interrompe: ele suspende e CONGELA o')
    print('       relogio — cai aos 300, volta aos 320, e a janela de 1000 vence aos 1020,')
    print('       os 20 ms que ficou suspenso. E a definicao de BLOQ: continuo e reversivel.')

    print('\n     (f) e o ZETA EXCL, a outra metade da regra — "somente GAMA com finaliza ou')
    print('     ZETA EXCL que interrompe o processo dentro da janela". MOD_01 STATIC')
    print('     AUTO-FIM 1000 ms, ALFA no CROSS, com EXCL apontando para o MOD_02;')
    print('     o MOD_02 e um STATIC com ALFA no CIRCLE, e sobe aos 300:')
    t = trincas({'a': dict(STATIC, fonte=if_('CROSS'), autofim=5),
                 'b': {'d1': 1, 'tipo': 1, 'fonte': if_('CIRCLE'), 'dst': [id_('L1'), 0, 0, 0]}})
    for z, rot in (((), 'sem EXCL'), (((1, 2, 0, 0),), 'com EXCL no MOD_02')):
        ev, _, _ = roda(cena([t['a']['sp'], t['b']['sp']],
                             toque(CR, 20, 280) + toque(CI, 20, 1200), watch=[SQ], zeta=z))
        print('       %-20s %s' % (rot, tr(ev, SQ)))
    print('     O EXCL interrompe na BORDA de subida do alvo, como o FINALIZA. Com isso as')
    print('     tres excecoes da regra estao medidas: FINALIZA corta, EXCL corta, BLOK nao')
    print('     corta (congela). Nada mais interrompe a janela.')
    print('\n     (g) o ORFAO que o Daniel deixou em aberto: um DIRECT sem ALFA e sem GAMA,')
    print('     adotado pelo ZETA ASSOC. O que ele espelha, se nao tem fonte nenhuma?')
    print('     MOD_01: ALFA no L2 (analogico) -> SQUARE, DIRECT. MOD_02: orfao, DIRECT ->')
    print('     L1, com ASSOC no MOD_01. O L2 vai a 60 e depois a 100:')
    L2g = g('L2')
    for mult, rot in ((9, 'MULT x1.0'), (4, 'MULT x0.5'), (14, 'MULT x1.5')):
        t = trincas({'a': {'d1': 1, 'tipo': 0, 'fonte': if_('L2'), 'dst': [id_('SQUARE'), 0, 0, 0]},
                     'b': {'d1': 1, 'tipo': 0, 'mult': mult, 'dst': [id_('L1'), 0, 0, 0]}})
        ev, _, _ = roda(cena([t['a']['sp'], t['b']['sp']],
                             ['I %d 60' % L2g, 'S 200', 'I %d 100' % L2g, 'S 200',
                              'I %d 0' % L2g, 'S 200'], watch=[SQ, L1],
                             zeta=[(2, 0, 1, 0)]))
        print('       %-12s alvo %-26s orfao %s' % (rot, tr(ev, SQ), tr(ev, L1)))
    print('     O orfao HERDA A INTENSIDADE DO ALVO e o MULT dele escala por cima — e o que')
    print('     a decisao da 1.0.27 escreveu, e e o unico espelho coerente possivel: sem')
    print('     fonte propria, a unica intensidade que existe no MOD e a do alvo.')

def b_alfa(T):
    print('A FONTE DO SINAL. Quem e a fonte, quem chega ao jogo, e o que o DELAY conta.')
    L2x, CRx, oL2 = g('L2'), g('CROSS'), id_('L2')
    def um(spec, ordens, watch, **kw):
        c = trincas({'x': spec})['x']
        return roda(cena_de(c, ordens, watch=watch, **kw))[0], c
    def fmt(ev, nomes):
        return ' '.join('%d:%s=%d' % (t, nomes[b], v) for t, b, v in ev) or '(a saida nunca sobe)'
    N = {L2x: 'L2', RY: 'RY', CI: 'CI', SQ: 'SQ', CRx: 'CR', g('L1'): 'L1'}

    print('\n  1. QUEM E A FONTE — os tres casos do modelo.')
    # sem gatilho e sem toque para "ligar": com ALFA o MOD nasce ligado, e o toque que
    # havia aqui o DESLIGAVA desde a 1.0.13 — esta linha mostrava o ALFA nunca subindo.
    ev, _ = um({'d1': 1, 'tipo': 0, 'fonte': if_('LY'), 'dst': [id_('RY'), 0, 0, 0]},
               ['I %d 70' % LY, 'S 50', 'I %d 0' % LY, 'S 50'], [RY])
    print('     com ALFA (LY):        %s' % fmt(ev, N))
    ev, _ = um({'d1': 1, 'gHold': ib('CIRCLE'), 'gHoldT': 0, 'tipo': 0,
                'dst': [id_('SQUARE'), 0, 0, 0]},
               ['I %d 100' % CI, 'S 300', 'I %d 0' % CI, 'S 200'], [SQ])
    print('     sem ALFA, GAMA HOLD:  %s' % fmt(ev, N))
    print('     (sem ALFA o DIRECT espelha o BOTAO do gatilho: e o GAMA que virou fonte)')
    A = dict(STATIC, **TOG)
    for rot, z, esp in (('com ZETA ASSOC', [(2, 0, 1, 0)], 'adotado'),
                        ('sem relacao',    [],             'inerte'),
                        ('com EXCL',       [(2, 1, 0, 0)], 'inerte'),
                        ('com BLOQ',       [(2, 0, 0, 1)], 'inerte')):
        t = trincas({'a': A, 'b': {'d1': 1, 'tipo': 1, 'dst': [id_('L1'), 0, 0, 0]}})
        ev, _, _ = roda(cena_de([t['a'], t['b']], toque(CI, 20, 300), watch=[SQ, g('L1')], zeta=z))
        print('     orfao %-14s %s' % (rot + ':', fmt([e for e in ev if e[1] == g('L1')], N)))
    print('     (SO o ASSOC adota — Adotar_Orfao() le Get_F1_Assoc e mais nada. O orfao sobe')
    print('      10 ms depois do anfitriao: ele segue o DELTA do alvo, uma volta atras)')

    print('\n  2. ATIVO / PASSIVO — o sinal da fonte chega ao jogo?')
    for fonte, rot, ordens in ((if_('L2'), 'gatilho L2', ['I %d 80' % L2x, 'S 60', 'I %d 0' % L2x, 'S 60']),
                               (if_('CROSS'), 'botao CROSS', ['I %d 100' % CRx, 'S 60', 'I %d 0' % CRx, 'S 60'])):
        for pas, qual in ((0, 'ATIVO'), (1, 'PASSIVO')):
            ev, _ = um({'d1': 1, 'tipo': 0, 'fonte': fonte, 'passivo': pas,
                        'dst': [id_('RY'), 0, 0, 0]}, ordens, [L2x if fonte == if_('L2') else CRx, RY])
            print('     %-12s %-8s %s' % (rot, qual, fmt(ev, N)))
    print('     (em PASSIVO a fonte desaparece da saida; a resposta no RY continua igual)')
    for pas, qual in ((0, 'ATIVO'), (1, 'PASSIVO')):
        ev, _ = um({'d1': 1, 'tipo': 1, 'passivo': pas, 'gTog': ib('CIRCLE'),
                    'dst': [id_('SQUARE'), 0, 0, 0]}, toque(CI, 20, 80), [CI, SQ])
        print('     sem ALFA     %-8s %s' % (qual, fmt(ev, N)))
    print('     (com a fonte em "---" o campo continua valendo: e ele que decide se o')
    print('      BOTAO do GAMA chega ao jogo — Suprime_Gatilhos() zera os cinco)')

    print('\n  3. A FONTE QUE E TAMBEM O DESTINO (L2 -> L2, THR_IN 50, MULT x1.5)')
    for pas, qual in ((0, 'ATIVO'), (1, 'PASSIVO')):
        ev, _ = um({'d1': 1, 'tipo': 0, 'fonte': if_('L2'), 'passivo': pas, 'tin': 10,
                    'mult': 14, 'dst': [oL2, 0, 0, 0]},
                   ['I %d 30' % L2x, 'S 60', 'I %d 80' % L2x, 'S 60', 'I %d 0' % L2x, 'S 60'], [L2x])
        print('     %-8s %s' % (qual, fmt(ev, N)))
    print('     (ATIVO: 30 esta FORA da zona, nenhum DELTA escreve e o fisico passa cru;')
    print('      80 entra na zona e sai 80x1,5 saturado em 100. PASSIVO: fora da zona,')
    print('      nada chega ao jogo. E a frase "fora da subordinacao o sinal passa")')

    print('\n  4. O DELAY — atraso da resposta a contar da SUBIDA da fonte')
    for d, ms in ((1, 300), (2, 700), (3, 1200)):
        ev, _ = um({'d1': 1, 'tipo': 0, 'fonte': if_('L2'), 'delay': d,
                    'dst': [id_('RY'), 0, 0, 0]},
                   ['I %d 80' % L2x, 'S %d' % (ms + 200), 'I %d 0' % L2x, 'S 100'], [RY])
        s = [t for t, b, v in ev if v]
        print('     com ALFA  %-6s tela=%-5d medido=%-5s erro=%s ms'
              % (T['TDELAY'][d], ms, s[0] if s else 'nao sobe', s[0] - ms if s else '-'))
    for d, ms in ((1, 300), (2, 700)):
        ev, _ = um({'d1': 1, 'tipo': 1, 'gTog': ib('CIRCLE'), 'delay': d,
                    'dst': [id_('RY'), 0, 0, 0]}, toque(CI, 20, ms + 200), [RY])
        s = [t for t, b, v in ev if v]
        print('     sem ALFA  %-6s tela=%-5d medido=%-5s erro=%s ms'
              % (T['TDELAY'][d], ms, s[0] if s else 'nao sobe', s[0] - ms if s else '-'))
    ev, _ = um({'d1': 1, 'tipo': 0, 'fonte': if_('L2'), 'delay': 1,
                'dst': [id_('RY'), 0, 0, 0]}, ['I %d 80' % L2x, 'S 80', 'I %d 0' % L2x, 'S 500'], [RY])
    print('     fonte SOLTA antes do prazo (80 ms de toque, DELAY 300 ms): %s' % fmt(ev, N))
    ev, _ = um({'d1': 1, 'tipo': 1, 'gTog': ib('CIRCLE'), 'delay': 1,
                'dst': [id_('L1'), 0, 0, 0]}, toque(CI, 20, 500) + toque(CI, 20, 400), [g('L1')])
    print('     o DELAY atrasa a DESCIDA tambem? %s' % fmt(ev, N))
    print('     (a segunda batida cai em 520 ms, no quadro dela: o DELAY so atrasa a SUBIDA)')
    print('     Erro zero nos seis. Ate a 1.0.37 o Delay_Passou() armava e no MESMO quadro')
    print('     descontava o get_rtime(), e o prazo nascia com um quadro andado: 290 onde a')
    print('     tabela dizia 300. Item 2 do plano, consertado na 1.0.38.')

    print('\n  5. O BETA condiciona o DELTA nos TRES casos')
    print('     %-28s %s' % ('', '  '.join('%7s' % r for r in ('x0.5', 'x1.0', 'x1.9'))))
    def linha(rot, f):
        print('     %-28s %s' % (rot, '  '.join('%7s' % f(mm) for mm in (4, 9, 18))))
    def com_alfa(mm):
        ev, _ = um({'d1': 1, 'tipo': 0, 'fonte': if_('LY'), 'mult': mm,
                    'dst': [id_('RY'), 0, 0, 0]}, ['I %d 50' % LY, 'S 60'], [RY])
        return ([v for t, b, v in ev] or [0])[-1]
    def sem_alfa(mm):
        ev, _ = um({'d1': 1, 'tipo': 1, 'gTog': ib('CIRCLE'), 'mult': mm,
                    'dst': [id_('RY'), 0, 0, 0]}, toque(CI, 20, 100), [RY])
        return ([v for t, b, v in ev] or [0])[-1]
    def orfao(mm):
        t = trincas({'a': A, 'b': {'d1': 1, 'tipo': 1, 'mult': mm, 'dst': [id_('RY'), 0, 0, 0]}})
        ev, _, _ = roda(cena_de([t['a'], t['b']], toque(CI, 20, 200), watch=[RY], zeta=[(2, 0, 1, 0)]))
        return ([v for t, b, v in ev] or [0])[-1]
    linha('com ALFA (LY em 50):', com_alfa)
    linha('sem ALFA (STATIC):', sem_alfa)
    linha('orfao adotado:', orfao)
    for dr, rot in ((0, 'NEG'), (1, 'POS')):
        t = trincas({'a': A, 'b': {'d1': 1, 'tipo': 1, 'dir': dr, 'dst': [id_('RY'), 0, 0, 0]}})
        ev, _, _ = roda(cena_de([t['a'], t['b']], toque(CI, 20, 200), watch=[RY], zeta=[(2, 0, 1, 0)]))
        print('     e o DIR do orfao, %-20s %s' % (rot + ':', fmt(ev, N)))
    print('     (sem fonte nao ha valor a multiplicar: o MULT passa a ser a AMPLITUDE, e')
    print('      o x1.9 satura no mesmo 100 do x1.0 — a saida nao distingue os dois)')

    print('\n  6. "SEM GAMA" quer dizer "sem GAMA QUE LIGUE"')
    for fz, rot in ((0, 'ALTERNA'), (1, 'FINALIZA')):
        c = trincas({'x': {'d1': 1, 'tipo': 1, 'gTog': ib('CIRCLE'), 'finTog': fz,
                           'dst': [id_('SQUARE'), 0, 0, 0]}})['x']
        ev, _, _ = roda(cena_de(c, toque(CI, 20, 150) * 3, watch=[SQ]))
        print('     TOGGLE em %-9s (Fin=%d) tres batidas: %s' % (rot, c['fin'], fmt(ev, N)))
    for fz, rot in ((0, 'ALTERNA'), (1, 'FINALIZA')):
        t = trincas({'a': A, 'b': {'d1': 1, 'tipo': 1, 'gTog': ib('SQUARE'), 'finTog': fz,
                                   'dst': [id_('L1'), 0, 0, 0]}})
        ev, _, _ = roda(cena_de([t['a'], t['b']], toque(CI, 20, 300), watch=[g('L1')], zeta=[(2, 0, 1, 0)]))
        print('     e com ASSOC, o MOD de TOGGLE %-9s e adotado? %s' % (rot, fmt(ev, N)))
    print('     (um gatilho em FINALIZA nao liga nada — Gatilho_Alterna_G() devolve 0 — logo')
    print('      nao conta como gatilho de estado e o MOD volta a ser orfao. E o MOD_03 do')
    print('      futebol, que ficava inerte antes da v7a)')

def b_beta(T):
    print('AS CONDICOES DA FONTE. Entrada no LY, saida no RY, MOD ligado, DIRECT.')
    E = [0, 10, 25, 50, 75, 100, -50, -100]
    def tr(sp):
        o = []        # nada de ligar: com ALFA o MOD ja nasce ligado
        for v in E: o += ['I %d %d' % (LY, v), 'S 30', 'M']
        ev, mk, _ = roda(cena(sp, o, watch=[RY]))
        pts = sorted([(t, v) for t, b, v in ev if b == RY])
        # Comparacao ESTRITA: o "M" imprime o relogio DEPOIS dos tres quadros, e esse
        # instante e tambem o do primeiro quadro do bloco seguinte, que ja viu a entrada
        # seguinte. Com "<=" a tabela sai deslocada de uma coluna.
        return [max([v for t, v in pts if t < m] or [0], key=lambda x: 1) if False else
                ([v for t, v in pts if t < m] or [0])[-1] for m in mk]
    # SEM GATILHO, de proposito. Com ALFA o MOD NASCE LIGADO (regra v3zc, e o que a
    # 1.0.13 tornou visivel ao fazer a chave funcionar de verdade). O toque no TOGGLE que
    # estas cenas davam para "ligar" passou a DESLIGAR, e esta bateria publicou uma tabela
    # inteira de zeros de 05/12/2026 ate ser consertada aqui. Duas licoes: cena que supoe
    # estado inicial envelhece junto com o motor, e saida que nao chama atencao nao e lida.
    D = {'d1': 1, 'tipo': 0, 'fonte': if_('LY'), 'dst': [id_('RY'), 0, 0, 0]}
    print('   %-12s %s' % ('entrada', '  '.join('%5d' % v for v in E)))
    for m, rot in ((0, 'MULT x0.1'), (4, 'x0.5'), (9, 'x1.0'), (14, 'x1.5'), (18, 'x1.9')):
        print('   %-12s %s' % (rot, '  '.join('%5d' % v for v in
              tr(trincas({'x': dict(D, mult=m)})['x']['sp']))))
    print('   (o ganho satura em +-100, que e o limite do eixo)')
    for tin, tout, rot in ((1, 0, 'THR >= 5'), (4, 0, '>= 20'), (10, 0, '>= 50'),
                           (4, 12, '20 a 60')):
        print('   %-12s %s' % (rot, '  '.join('%5d' % v for v in
              tr(trincas({'x': dict(D, tin=tin, tout=tout)})['x']['sp']))))
    for d, rot in ((0, 'DIR NEG'), (1, 'ABS'), (2, 'POS')):
        print('   %-12s %s' % (rot, '  '.join('%5d' % v for v in
              tr(trincas({'x': dict(D, dir=d)})['x']['sp']))))
    print('\n   THR_IN = 0 CALA O MOD, e nao e o que o app promete. A zona da fonte fica')
    print('   ativa desde o boot, o Religa_Fonte so religa as respostas na BORDA de')
    print('   entrada na zona, e sem borda as respostas nunca voltam:')
    for tin in (0, 1):
        for f, rot in ((if_('LY'), 'eixo LY'), (if_('L2'), 'gatilho L2'), (if_('CROSS'), 'botao CROSS')):
            sp = trincas({'x': dict(D, tin=tin, fonte=f)})['x']['sp']
            alvo = g('CROSS') if rot.startswith('botao') else (LY if 'LY' in rot else g('L2'))
            ev, _, _ = roda(cena(sp, toque(CI, 20, 50) + ['I %d 80' % alvo, 'S 100'], watch=[RY]))
            print('     THR_IN %-2d  %-12s -> RY %s' % (tin * 5, rot,
                  'chega a %d' % max(v for t, b, v in ev) if any(v for t, b, v in ev)
                  else 'NUNCA sai de 0'))
    print('   (o botao escapa porque a zona dele e "apertado", e essa borda existe)')
    print('\n   DELAY — o atraso da RESPOSTA')
    print('     %-6s %-10s %-10s %s' % ('idx', 'tabela', 'medido', 'erro'))
    for idx in range(len(T['TDELAY'])):
        sp = sp1(**TOG, delay=idx)
        ev, _, _ = roda(cena(sp, toque(CI, 20) + ['S %d' % (T['TDELAY'][idx] + 600)], watch=[SQ]))
        s = subiu(ev, SQ)
        print('     %-6d %-10s %-10s %s' % (idx, '%d ms' % T['TDELAY'][idx] if idx else 'OFF',
              '%s ms' % s, '%+d ms' % (s - T['TDELAY'][idx])))
    print('     erro zero em todos: desde a 1.0.38 o quadro em que o DELAY arma nao conta,')
    print('     como ja era em todos os outros prazos do projeto.')

    print()
    print('   ONDE CADA MULT SATURA — a partir de que entrada a saida fica em 100')
    for mult, rot in ((18, 'x1.9'), (14, 'x1.5'), (9, 'x1.0')):
        c = trincas({'x': dict(D, mult=mult)})['x']
        o = []; vs = list(range(40, 101))        # idem: nao ligar, nasce ligado
        for v in vs: o += ['I %d %d' % (LY, v), 'S 30', 'M']
        ev, mk, _ = roda(cena_de(c, o, watch=[RY]))
        pts = [(t, x) for t, b, x in ev if b == RY]
        sai = [([x for t, x in pts if t < k] or [0])[-1] for k in mk]
        sat = next((v for v, x in zip(vs, sai) if x >= 100), None)
        print('     MULT %-5s satura a partir da entrada %s' % (rot, sat))
    print('     Acima disso o campo nao distingue mais nada: no x1.9, 48 dos 100 valores')
    print('     de entrada saem iguais. A tela nao diz onde isso comeca.')
    print()
    print('   AS CATEGORIAS DE FONTE — que campos cada uma usa de verdade')
    L2x, FX = g('L2'), g('FINGER1X')
    def tab(fonte, ent, extra):
        c = trincas({'x': dict(D, fonte=if_(fonte), **extra)})['x']
        o = toque(CI, 20, 50)
        for v in (30, 80, -80): o += ['I %d %d' % (ent, v), 'S 40', 'M']
        ev, mk, _ = roda(cena_de(c, o, watch=[RY]))
        pts = [(t, v) for t, b, v in ev if b == RY]
        return [([v for t, v in pts if t < k] or [0])[-1] for k in mk]
    print('     %-22s %s' % ('entrada', '  '.join('%6d' % v for v in (30, 80, -80))))
    for fonte, ent in (('TOUCH_X', FX), ('LY', LY)):
        for rot, extra in (('', {}), ('THR_IN 50', {'tin': 10}), ('DIR POS', {'dir': 2}), ('DIR NEG', {'dir': 0})):
            print('     %-22s %s' % (('%s %s' % (fonte, rot)).strip(),
                  '  '.join('%6d' % v for v in tab(fonte, ent, extra))))
    print('     1.0.10: os eixos do touchpad entraram no CAT_EIXO. As quatro linhas de')
    print('     TOUCH_X sao agora IDENTICAS as de LY — era o DIR que lhes faltava, e o')
    print('     THR_IN sempre funcionou nos dois (eles caem no ramo comum, nao no de botao).')
    print('     L2/R2 ficam sem o DIR de proposito: gatilho nunca e negativo.')
    print()
    print('   A MESMA FONTE NOS DOIS CAMPOS — o L2 como ALFA e como GAMA')
    c = trincas({'x': {'d1': 1, 'tipo': 0, 'fonte': if_('L2'), 'tin': 10,
                       'dst': [id_('RY'), 0, 0, 0]}})['x']
    ev, _, _ = roda(cena_de(c, ['I %d 5' % L2x, 'S 50', 'I %d 80' % L2x, 'S 50',
                                'I %d 0' % L2x, 'S 30'], watch=[RY]))
    print('     ALFA L2, THR_IN 50:  %s' % ' '.join('%d:RY=%d' % (t, v) for t, b, v in ev))
    for v in (1, 5, 50):
        c = trincas({'x': {'d1': 1, 'tipo': 1, 'gTog': ib('L2'), 'tin': 10,
                           'dst': [id_('SQUARE'), 0, 0, 0]}})['x']
        ev, _, _ = roda(cena_de(c, ['I %d %d' % (L2x, v), 'S 50', 'I %d 0' % L2x, 'S 30'], watch=[SQ]))
        s = [t for t, b, x in ev if x]
        print('     GAMA L2, THR_IN 50, L2=%-3d %s' % (v, 'LIGA em %d ms' % s[0] if s else 'nao liga'))
    print('     MULT x0.5, o L2 de 20 a 100:')
    for rot, spec in (('ALFA L2 (DIRECT)', {'d1': 1, 'tipo': 0, 'fonte': if_('L2'), 'mult': 4,
                                            'dst': [id_('RY'), 0, 0, 0]}),
                      ('GAMA L2 (STATIC)', {'d1': 1, 'tipo': 1, 'gTog': ib('L2'), 'mult': 4,
                                            'dst': [id_('RY'), 0, 0, 0]})):
        sa = []
        for v in (20, 50, 100):
            c = trincas({'x': spec})['x']
            ev, _, _ = roda(cena_de(c, ['I %d %d' % (L2x, v), 'S 50'], watch=[RY]))
            x = [q for t, b, q in ev if b == RY]
            sa.append(x[-1] if x else 0)
        print('       %-18s L2=20 -> %-4d L2=50 -> %-4d L2=100 -> %-4d' % tuple([rot] + sa))
    print('     THR_OUT, janela 20 a 60, com o L2 em 80 (FORA da janela):')
    for rot, spec in (('ALFA L2', {'d1': 1, 'tipo': 0, 'fonte': if_('L2'), 'tin': 4, 'tout': 12,
                                   'dst': [id_('RY'), 0, 0, 0]}),
                      ('GAMA L2', {'d1': 1, 'tipo': 1, 'gTog': ib('L2'), 'tin': 4, 'tout': 12,
                                   'dst': [id_('RY'), 0, 0, 0]})):
        c = trincas({'x': spec})['x']
        ev, _, _ = roda(cena_de(c, ['I %d 40' % L2x, 'S 40', 'I %d 80' % L2x, 'S 40'], watch=[RY]))
        print('       %-18s %s' % (rot, ' '.join('%d:RY=%d' % (t, q) for t, b, q in ev)))
    print('     E JUNTAS — ALFA L2 com THR_IN 50 e GAMA TOGGLE no MESMO L2:')
    c = trincas({'x': {'d1': 1, 'tipo': 0, 'fonte': if_('L2'), 'tin': 10, 'gTog': ib('L2'),
                       'dst': [id_('RY'), 0, 0, 0]}})['x']
    for v in (5, 30, 80):
        ev, _, _ = roda(cena_de(c, ['I %d %d' % (L2x, v), 'S 60', 'I %d 0' % L2x, 'S 40'], watch=[RY]))
        print('       L2 = %-3d -> %s' % (v, ' '.join('%d:RY=%d' % (t, q) for t, b, q in ev
                                                      if q) or 'nada'))
    print('     Com ALFA presente o gatilho SO FINALIZA (Gatilho_Alterna_G devolve 0), entao')
    print('     quem liga e a zona do ALFA e o THR_IN volta a valer. A assimetria aparece so')
    print('     quando o GAMA E a fonte — e e exatamente a frase do Daniel: ALFA e GAMA sao a')
    print('     mesma coisa, e so deixam de ser quando atuam juntas.')
    print('     E o tempo de um HOLD em L2 nao ve a forca: sobe no mesmo instante com L2 em 5')
    print('     e com L2 em 80.')
    print()
    print('   A ZONA NO GATILHO ANALOGICO — o conserto da 1.0.11 / 1.0.33')
    R2x = g('R2')
    print('     GAMA TOGGLE em L2, SEM ALFA, THR_IN 50, varrendo a forca:')
    for v in (1, 20, 45, 50, 80):
        c = trincas({'x': {'d1': 1, 'tipo': 1, 'gTog': ib('L2'), 'tin': 10,
                           'dst': [id_('SQUARE'), 0, 0, 0]}})['x']
        ev, _, _ = roda(cena_de(c, ['I %d %d' % (L2x, v), 'S 50', 'I %d 0' % L2x, 'S 30'], watch=[SQ]))
        print('       L2 = %-3d -> %s' % (v, 'LIGA' if [1 for t, b, x in ev if x] else 'nao liga'))
    print('     (antes da 1.0.11 os cinco ligavam, inclusive o de 1 por cento)')
    print('     THR_OUT, janela de 20 a 60, no mesmo GAMA:')
    for v in (10, 40, 80):
        c = trincas({'x': {'d1': 1, 'tipo': 1, 'gTog': ib('L2'), 'tin': 4, 'tout': 12,
                           'dst': [id_('SQUARE'), 0, 0, 0]}})['x']
        ev, _, _ = roda(cena_de(c, ['I %d %d' % (L2x, v), 'S 50', 'I %d 0' % L2x, 'S 30'], watch=[SQ]))
        print('       L2 = %-3d -> %s' % (v, 'LIGA' if [1 for t, b, x in ev if x] else 'nao liga'))
    print('     E O QUE NAO PODE MUDAR:')
    c = trincas({'x': {'d1': 1, 'tipo': 1, 'gTog': ib('CIRCLE'), 'tin': 10,
                       'dst': [id_('SQUARE'), 0, 0, 0]}})['x']
    ev, _, _ = roda(cena_de(c, toque(CI, 20, 60), watch=[SQ]))
    print('       gatilho DIGITAL com THR_IN 50 (CIRCLE): %s' %
          ('ignora o limiar, liga' if [1 for t, b, x in ev if x] else 'NAO LIGA — ERRADO'))
    c = trincas({'x': {'d1': 1, 'tipo': 1, 'gTog': ib('L2'), 'gHold': ib('R2'), 'gHoldT': 0,
                       'tin': 10, 'dst': [id_('SQUARE'), 0, 0, 0]}})['x']
    for rot, o in (('L2 em 20', ['I %d 20' % L2x, 'S 60']), ('L2 em 80', ['I %d 80' % L2x, 'S 60']),
                   ('R2 em 20', ['I %d 20' % R2x, 'S 200']), ('R2 em 80', ['I %d 80' % R2x, 'S 200'])):
        ev, _, _ = roda(cena_de(c, o, watch=[SQ]))
        st = [t for t, b, x in ev if x]
        print('       gatilhos nos DOIS analogicos, %-9s -> %s' %
              (rot, 'LIGA em %d ms' % st[0] if st else 'nao liga'))
    print('     O QUE AINDA FALTA, e e decisao do Daniel: o RELOGIO do HOLD comeca no toque')
    print('     fisico, nao na zona. HOLD em L2, APOS 50 ms, THR_IN 50:')
    c = trincas({'x': {'d1': 1, 'tipo': 1, 'gHold': ib('L2'), 'gHoldT': 0, 'tin': 10,
                       'dst': [id_('SQUARE'), 0, 0, 0]}})['x']
    for rot, o in (('aperta direto em 80', ['I %d 80' % L2x, 'S 500']),
                   ('descansa em 20 por 500 ms, depois 80',
                    ['I %d 20' % L2x, 'S 500', 'I %d 80' % L2x, 'S 300'])):
        ev, _, _ = roda(cena_de(c, o, watch=[SQ]))
        st = [t for t, b, x in ev if x]
        print('       %-38s -> %s' % (rot, 'LIGA em %d ms' % st[0] if st else 'nao liga'))
    print('     No segundo caso a zona abriu em 500 ms e o MOD ligou no MESMO quadro: o')
    print('     get_ptime do L2 ja contava desde o toque leve. O limiar impediu o disparo')
    print('     enquanto a forca era baixa, mas nao reiniciou o relogio quando ela subiu.')
    print('     Consertar custaria 30 inteiros (um por MOD, so o HOLD usa o G_Ptime) mais')
    print('     um par de arvores Get_/Set_: a linha RAM iria de 634 para ~664 de 1.024.')
    print('     DECISAO DO DANIEL, 05/12/2026: FICA COMO ESTA — medido o custo contra o')
    print('     beneficio, nao paga. Limite conhecido e escrito, nao defeito esquecido.')
    print('     BLOK, 2CLK, TOGGLE e AFTER ficaram inteiramente protegidos pela zona:')
    print('     nenhum deles consulta o G_Ptime (conferido: so o Gatilho_HPHOLD_v3 chama, e')
    print('     o Ptime_Btn so e chamado pelo G_Ptime). A limitacao e do HOLD, e so dele.')
    print('     E no AFTER, que conta da SOLTURA, "sair da zona" passou a ser a soltura:')
    c = trincas({'x': {'d1': 1, 'tipo': 1, 'gAfter': ib('L2'), 'gAfterT': 5, 'tin': 10,
                       'dst': [id_('SQUARE'), 0, 0, 0]}})['x']
    for rot, o in (('80, solta de vez em 60 ms', ['I %d 80' % L2x, 'S 60', 'I %d 0' % L2x, 'S 900']),
                   ('80, cai para 20 (ainda toca)', ['I %d 80' % L2x, 'S 60', 'I %d 20' % L2x, 'S 900']),
                   ('so 20: nunca entra na zona', ['I %d 20' % L2x, 'S 60', 'I %d 0' % L2x, 'S 900'])):
        ev, _, _ = roda(cena_de(c, o, watch=[SQ]))
        st = [t for t, b, x in ev if x]
        print('       %-30s -> %s' % (rot, 'LIGA em %d ms' % st[0] if st else 'nao liga'))
    print('       (o dedo continua no gatilho e o AFTER arma; e quem nunca entrou na zona')
    print('        nao arma nada, porque nao houve soltura de nada)')
    print()
    print('   O REPOUSO — uma condicao de zona que nao e campo nenhum (Ent_Trava, v3z1)')
    c = trincas({'x': {'d1': 1, 'tipo': 0, 'fonte': if_('L2'), 'passivo': 1,
                       'dst': [id_('RY'), 0, 0, 0]}})['x']
    for rot, pre in (('sem dominio', []), ('D2 ativo', ['D 2']), ('D1 ativo, com repouso', ['D 1', 'S 30'])):
        ev, _, _ = roda(cena_de(c, pre + ['T0', 'I %d 80' % L2x, 'S 60', 'I %d 0' % L2x, 'S 40'],
                                watch=[L2x, RY], boot='BOOT0'))
        e = {'L2': '0 (suprimido)', 'RY': 'nao sobe'}
        for t, b, v in ev:
            if v: e['L2' if b == L2x else 'RY'] = str(v)
        print('     %-24s L2 no jogo = %-14s resposta = %s' % (rot, e['L2'], e['RY']))
    ev, _, _ = roda(cena_de(c, ['I %d 80' % L2x, 'D 1', 'T0', 'S 200'], watch=[L2x, RY], boot='BOOT0'))
    e = {'L2': '0 (suprimido)', 'RY': 'nao sobe'}
    for t, b, v in ev:
        if v: e['L2' if b == L2x else 'RY'] = str(v)
    print('     %-24s L2 no jogo = %-14s resposta = %s' % ('fonte de pe NA troca', e['L2'], e['RY']))
    print('     Fora do dominio o MOD nao suprime e nao responde: o dominio e inviolavel,')
    print('     e isso vale para o PASSIVO tambem. Dentro dele, depois de uma troca, nada')
    print('     opera ate passar por repouso — travada a instancia AINDA suprime (senao o')
    print('     botao vazaria pro jogo) mas nao detecta nem responde.')


def b_zeta(T):
    print('AS RELACOES. A mascara de um MOD lista os ALVOS, e o efeito cai NO PROPRIO MOD.')
    A = dict(STATIC, **TOG)
    B = {'d1': 1, 'gTog': ib('CROSS'), 'tipo': 1, 'dst': [id_('L1'), 0, 0, 0]}
    t = trincas({'a': A, 'b': B}); sp = [t['a']['sp'], t['b']['sp']]
    nm = {SQ: 'MOD_01 (alvo)', L1: 'MOD_02 (o da relacao)'}
    def mostra(ev):
        for t_, b, v in ev:
            if t_ == 0 and v == 0: continue
            print('     %5d ms  %-24s %s' % (t_, nm[b], 'sobe' if v else 'cai'))
    print('\n   EXCL — o MOD_02 e encerrado quando o alvo SOBE (so na borda)')
    ev, _, _ = roda(cena(sp, toque(CR, 20, 200) + toque(CI, 20, 400), watch=[SQ, L1],
                         zeta=[(2, 1, 0, 0)])); mostra(ev)
    print('   com o alvo JA de pe, o MOD_02 liga normalmente:')
    ev, _, _ = roda(cena(sp, toque(CI, 20, 200) + toque(CR, 20, 400), watch=[SQ, L1],
                         zeta=[(2, 1, 0, 0)])); mostra(ev)
    print('\n   BLOQ — o MOD_02 fica SUSPENSO enquanto o alvo responder, e volta sozinho')
    ev, _, _ = roda(cena(sp, toque(CR, 20, 200) + toque(CI, 20, 300) + toque(CI, 20, 300),
                         watch=[SQ, L1], zeta=[(2, 0, 0, 1)])); mostra(ev)
    print('\n   ASSOC — o MOD_02 so RESPONDE enquanto o alvo responder. O gatilho apertado')
    print('   com a porta fechada nao se perde: vale quando ela abre.')
    ev, _, _ = roda(cena(sp, toque(CR, 20, 200) + toque(CI, 20, 400), watch=[SQ, L1],
                         zeta=[(2, 0, 1, 0)])); mostra(ev)
    print('\n   ASSOC com ORFAO (MOD sem gatilho nenhum): ele ACOMPANHA o alvo.')
    o = {'d1': 1, 'tipo': 1}
    t = trincas({'a': A, 'b': dict(o, dst=[id_('L1'),0,0,0]),
                 'c': dict(o, dst=[id_('TRIANGLE'),0,0,0]), 'd': dict(o, dst=[id_('R1'),0,0,0])})
    ev, _, _ = roda(cena([t['a']['sp'], t['b']['sp'], t['c']['sp'], t['d']['sp']],
                         toque(CI, 20, 300) + toque(CI, 20, 300), watch=[SQ, L1, TR, R1],
                         zeta=[(2, 0, 1, 0), (3, 0, 2, 0), (4, 0, 4, 0)]))
    nome = {SQ: 'MOD_01', L1: 'MOD_02', TR: 'MOD_03', R1: 'MOD_04'}
    for t_, b, v in ev:
        if t_ == 0 and v == 0: continue
        print('     %5d ms  %-8s %s' % (t_, nome[b], 'sobe' if v else 'cai'))
    print('     a cadeia SOBE um elo por quadro, e CAI toda no mesmo quadro.')

def b_menu(T):
    """OS DOIS MENUS, e eles fazem o OPOSTO um do outro.

    A primeira versao desta bateria usava R1+OPTIONS chamando aquilo de "o menu", e com
    isso mediu o menu de CONFIGURACAO acreditando medir o de STATUS — e publicou no
    COMPORTAMENTO.md que "abrir o menu solta o que estava travado", que e verdade de um e
    falso do outro. Os gestos estao no Menu_Nivel: OPTIONS sozinho (no RELEASE, e so com o
    R1 livre) e o menu de status; R1 + OPTIONS e o de configuracao."""
    print('OS DOIS MENUS. Nos dois o motor dos MODs para (Rodar_Mods exige MenuLevel == 0')
    print('e MenuDin == 0) e a saida CAI, porque nada e escrito enquanto ele nao roda. O')
    print('que difere e o ESTADO:')
    sp = sp1(**TOG)
    OP = g('OPTIONS')
    status = ['I %d 100' % OP, 'S 40', 'I %d 0' % OP, 'S 60']
    cfg = ['I %d 100' % R1, 'S 20', 'I %d 100' % OP, 'S 40',
           'I %d 0' % OP, 'S 20', 'I %d 0' % R1, 'S 60']
    for rot, gesto in (('STATUS (OPTIONS sozinho)', status),
                       ('CONFIGURACAO (R1 + OPTIONS)', cfg)):
        ev, _, _ = roda(cena(sp, ['V'] + toque(CI, 20, 200) + gesto + ['S 100', 'V']
                             + gesto + ['S 100', 'V'], watch=[SQ]))
        st = roda.estado
        print('\n   menu de %s' % rot)
        print('     saida: %s' % ' '.join('%d:%s' % (t, 'sobe' if v else 'cai')
                                          for t, b, v in ev if not (t == 0 and v == 0)))
        for e in st:
            print('     t=%-5d menu=%d cfg=%d MODs ativos=%d' %
                  (e['t'], e['menu'], e['cfg'], e['ativos']))
        volta = len([1 for t, b, v in ev if v]) > 1
        print('     o estado %s, e a saida %s ao fechar' % (
              'SOBREVIVE' if st[-1]['ativos'] else 'e ZERADO',
              'VOLTA sozinha' if volta else 'nao volta'))
    print('\n   O de status CONGELA: o estado fica de pe e a resposta recomeca de onde')
    print('   parou. O de configuracao ZERA o estado na SAIDA (Reset_Perfil), porque o que')
    print('   estava rodando pode nao existir mais depois da edicao.')
    print('   Nos dois casos nada fica preso: a saida cai no mesmo quadro em que o menu abre.')
    ev, _, _ = roda(cena(sp, toque(CI, 20, 200) + status + ['S 100'] + status
                         + ['S 100', 'M'] + toque(CI, 20, 300), watch=[SQ]))
    print('   e o primeiro gesto depois de fechar o menu custa um quadro a mais que o')
    print('   normal (as mascaras estaticas sao refeitas na saida).')

def b_carga(T):
    print('A CARGA. O MOD_01 medido e sempre o mesmo; os outros sao carga real — ocupados,')
    print('no mesmo dominio, com TURBO e fonte de eixo, rodando todo quadro.')
    teto = 30 if not EEPROM else 20
    M = dict(STATIC, **TOG, autofim=3)
    C = {'d1': 1, 'gTog': ib('SHARE'), 'tipo': 2, 'fonte': if_('LY'),
         'dst': [id_('RX'), 0, 0, 0], 'lat': 5, 'tmp': [3, 3, 3, 3]}
    t = trincas({'m': M, 'c': C})
    print('   %-8s %-10s %-10s %-18s %s' % ('MODs', 'sobe', 'cai', 'chamadas/quadro', 'por MOD'))
    base = None
    for n in sorted({1, 5, 10, 20, teto}):
        sp = [t['m']['sp']] + [t['c']['sp']] * (n - 1)
        ev, _, ch = roda(cena(sp, ['C'] + toque(CI, 20) + ['S 600', 'P'], watch=[SQ]))
        pq = ch[0] / ch[1]
        if base is None: base = pq
        print('   %-8d %-10s %-10s %-18.1f %s' % (n, '%s ms' % subiu(ev, SQ),
              '%s ms' % caiu(ev, SQ), pq, '' if n == 1 else '%+.1f' % ((pq - base) / (n - 1))))
    print('   A RESPOSTA NAO MUDA com a carga: todos os MODs sao avaliados no mesmo quadro.')
    print('   O custo cresce em linha reta. O simulador nao tem orcamento de tempo, entao')
    print('   ele NAO consegue ver saturacao — essa pergunta e do Build e do aparelho.')

def b_ancora(T):
    print('A ANCORA NO HARDWARE. O MOD_11 do molde do portao: 2CLK no CROSS dispara TURBO')
    print('no CROSS, passo [150,150,150,250] e LAT 50. E o unico numero deste projeto')
    print('medido no aparelho: 149,8 / 50,1 ms no PLOT do Device Monitor.')
    sp = sp1(g2clk=ib('CROSS'), tipo=2, dst=[id_('CROSS'), 0, 0, 0], tmp=[4, 4, 4, 5], lat=5)
    ev, _, _ = roda(cena(sp, toque(CR, 20) + ['S 50'] + toque(CR, 20) + ['S 1400'], watch=[CR]))
    tr = [(t, v) for t, b, v in ev]
    # As duas primeiras transicoes sao o APERTO FISICO do CROSS passando: o destino deste
    # MOD e o proprio botao da fonte. O TURBO comeca na terceira.
    pulsos = [tr[i+1][0] - tr[i][0] for i in range(2, min(len(tr) - 1, 9))]
    print('   transicoes: %s' % ' '.join('%d' % t for t, v in tr[:9]))
    print('   intervalos: %s  (o aperto fisico, nas duas primeiras, ja sai da conta)' %
          ' '.join(str(x) for x in pulsos))
    print('   este banco mede pulso/silencio = %d/%d ms' % (pulsos[1], pulsos[2]))


def b_tremor(T):
    """A medicao que o proposito do projeto pede: o que um contato involuntario faz."""
    print('O CONTATO INVOLUNTARIO. O motor nao tem filtro de tempo minimo: UM QUADRO de')
    print('contato (10 ms) ja e um aperto completo. Isso e otimo para quem tem pouca forca')
    print('e e um risco para quem tem tremor — e as duas coisas sao o mesmo numero.')
    sp = sp1(**TOG)
    print('\n   TOGGLE sob contato repetido (um ciclo aperta-solta a cada N ms, por 600 ms):')
    print('     %-14s %-10s %-14s %s' % ('ciclo', 'contatos', 'trocas de estado', 'termina'))
    for ciclo in (20, 40, 60, 100, 200):
        o, n = [], 0
        while len(o) * 0 + n * ciclo < 600:
            o += toque(CI, ciclo // 2, ciclo - ciclo // 2); n += 1
        o.append('S 200')
        ev, _, _ = roda(cena(sp, o, watch=[SQ]))
        tr = [e for e in ev if not (e[0] == 0 and e[2] == 0)]
        print('     %-14s %-10d %-14d %s' % ('%d ms' % ciclo, n, len(tr),
              'LIGADO' if tr and tr[-1][2] else 'desligado'))
    print('     cada contato vira uma troca. Um tremor de 25 Hz liga e desliga 15 vezes')
    print('     em 600 ms, e onde ele para e sorte.')
    print('\n   o mesmo tremor num HOLD "APOS" de 350 ms, que exige o gesto inteiro:')
    sp = sp1(gHold=ib('CIRCLE'), gHoldT=26, gHoldM=0)
    for ciclo in (20, 60, 200):
        o, n = [], 0
        while n * ciclo < 600:
            o += toque(CI, ciclo // 2, ciclo - ciclo // 2); n += 1
        o.append('S 400')
        ev, _, _ = roda(cena(sp, o, watch=[SQ]))
        tr = [e for e in ev if not (e[0] == 0 and e[2] == 0)]
        print('     ciclo de %3d ms, %2d contatos -> %s' % (ciclo, n,
              '%d trocas' % len(tr) if tr else 'NADA — o gesto nunca se completa'))
    print('     o HOLD e imune ao tremor por construcao: contato curto nao conta.')
    print('     e o BLOK (gBlok) tambem nao resolve isso — ele bloqueia por OUTRO botao,')
    print('     nao por tempo. Nao existe hoje um tempo minimo de contato no D-Sig.')

BATERIAS = [('dominio', b_dominio), ('alfa', b_alfa), ('gama', b_gama), ('delta', b_delta), ('beta', b_beta),
            ('zeta', b_zeta), ('menu', b_menu), ('carga', b_carga), ('tremor', b_tremor), ('ancora', b_ancora)]

def main():
    global EXE
    pedidas = sys.argv[1:] or [n for n, _ in BATERIAS]
    nomes = [n for n, _ in BATERIAS]
    for p in pedidas:
        if p not in nomes: raise SystemExit('bateria desconhecida: %s (tem: %s)' % (p, ' '.join(nomes)))
    T = tabelas()
    EXE = constroi()
    ver = re.search(r'DS_VERSAO\s*=\s*"([^"]+)"', open(GPC, encoding='utf-8').read())
    print('=' * 78)
    print('  BANCO DE MEDICAO — %s   (linha %s)' % (ver.group(1) if ver else '?',
          'com EEPROM' if EEPROM else 'em RAM'))
    print('  quadro de 10 ms; "0 ms" quer dizer NO MESMO QUADRO do gesto')
    print('=' * 78)
    for n, f in BATERIAS:
        if n not in pedidas: continue
        print('\n--- %s %s' % (n.upper(), '-' * (72 - len(n))))
        f(T)
    print()

if __name__ == '__main__':
    main()
