# mede_supressao.py — as cenas do item 6 do COMPORTAMENTO.md: A SUPRESSAO.
#
# O QUE ESTE BANCO MEDE, e que nenhum outro mede: a ENTRADA FISICA, nao um destino.
# Todas as outras baterias perguntam "a resposta saiu?". Esta pergunta "o sinal cru chegou
# ao jogo?" — que e a unica forma de ver supressao, porque supressao nao produz saida
# nenhuma: ela TIRA. Por isso o 'watch' aqui aponta para o indice da propria entrada.
#
# ARMADILHA DESTA BATERIA, paga uma vez: um MOD auxiliar cujo DESTINO coincida com a
# entrada observada mente o resultado inteiro. A cena 8 nasceu assim — o MOD_02 escrevia o
# proprio CROSS que a cena observava, e ela dizia que o BLOQ devolvia o botao. Nao devolve.
#
# uso: python3 ferramentas/mede_supressao.py
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import medir as M

M.EXE = M.constroi()
P = {'L3':2, 'CROSS':6, 'CIRCLE':7, 'SQUARE':8, 'TOUCH':14, 'LY':19, 'FX':24}
CI, SQ = M.ib('CIRCLE'), M.ib('SQUARE')

def ver(t, mods, ordens, watch, zeta=()):
    mods = mods if isinstance(mods, list) else [mods]
    cs = M.trincas({str(i): m for i, m in enumerate(mods)})
    cs = [cs[str(i)] for i in range(len(mods))]
    ev = M.roda(M.cena_de(cs, ordens, watch=watch, zeta=zeta))[0]
    lim = [x for x in ev if not (x[0] == 0 and x[2] == 0)]
    print(t)
    print('     ', ' '.join('%d:out%d=%d' % x for x in lim) or '(NADA chega ao jogo)')

toca   = lambda b: ['I %d 100' % P[b], 'S 100', 'I %d 0' % P[b], 'S 50']
CROSSP = {'d1':1, 'fonte':M.if_('CROSS'), 'passivo':1, 'dst':[0,0,0,0]}
AUX    = {'d1':1, 'gTog':SQ, 'dst':[10,0,0,0]}      # TRIANGLE: nao colide com nada observado

print('=== o BOTAO como ALFA ===')
ver('1) CROSS PASSIVO, MOD ligado (nasce ligado pela regra v3zc)',
    CROSSP, toca('CROSS'), [P['CROSS']])
ver('2) o mesmo, MOD DESLIGADO antes por um gatilho no CIRCLE',
    dict(CROSSP, gTog=CI), M.toque(P['CIRCLE'],50,50) + toca('CROSS'), [P['CROSS']])
ver('3) o mesmo, MOD so em D2, com o aparelho em D1',
    dict(CROSSP, d1=0, d2=1), toca('CROSS'), [P['CROSS']])
ver('4) CROSS ATIVO (comparacao)',
    dict(CROSSP, passivo=0), toca('CROSS'), [P['CROSS']])

print('=== o BOTAO DO GATILHO de um MOD PASSIVO ===')
ver('5) ALFA CROSS PASSIVO + gatilho no CIRCLE: o CIRCLE chega ao jogo?',
    dict(CROSSP, gTog=CI), toca('CIRCLE'), [P['CIRCLE']])
ver('6) o mesmo em ATIVO (comparacao)',
    dict(CROSSP, passivo=0, gTog=CI), toca('CIRCLE'), [P['CIRCLE']])

print('=== o EIXO, e a zona ===')
ver('7) LY PASSIVO com THR_IN 50, entrada em 20 e depois em 80',
    {'d1':1, 'fonte':M.if_('LY'), 'passivo':1, 'tin':10, 'dst':[0,0,0,0]},
    ['I %d 20'%P['LY'],'S 60','I %d 80'%P['LY'],'S 60','I %d 0'%P['LY'],'S 40'], [P['LY']])

print('=== o ZETA alcanca a supressao? ===')
ver('8) MOD_01 CROSS PASSIVO, BLOQUEADO pelo MOD_02 (ligado por SQUARE antes)',
    [CROSSP, AUX], M.toque(P['SQUARE'],50,80) + toca('CROSS'), [P['CROSS']],
    zeta=[(1, 0, 0, 0b10)])
ver('9) o mesmo sem acionar o MOD_02 (controle)',
    [CROSSP, AUX], toca('CROSS'), [P['CROSS']], zeta=[(1, 0, 0, 0b10)])
ver('10) MOD_01 CROSS PASSIVO, DESLIGADO por EXCL do MOD_02',
    [CROSSP, AUX], M.toque(P['SQUARE'],50,80) + toca('CROSS'), [P['CROSS']],
    zeta=[(1, 0b10, 0, 0)])

print('=== o DELAY alcanca a supressao? ===')
ver('11) CROSS PASSIVO com DELAY de 1200 ms, tocando logo no inicio',
    dict(CROSSP, delay=3), toca('CROSS'), [P['CROSS']])

print('=== o TOUCHPAD: tres entradas, nao uma ===')
ver('12) TOUCH_X PASSIVO: o eixo X some?',
    {'d1':1,'fonte':M.if_('TOUCH_X'),'passivo':1,'dst':[0,0,0,0]},
    ['I %d 60'%P['FX'],'S 80','I %d 0'%P['FX'],'S 40'], [P['FX']])
ver('13) TOUCH_X PASSIVO: e o BOTAO do touch?',
    {'d1':1,'fonte':M.if_('TOUCH_X'),'passivo':1,'dst':[0,0,0,0]},
    toca('TOUCH'), [P['TOUCH']])
ver('14) o BOTAO TOUCH PASSIVO: e o eixo X?',
    {'d1':1,'fonte':M.if_('TOUCH'),'passivo':1,'dst':[0,0,0,0]},
    ['I %d 60'%P['FX'],'S 80','I %d 0'%P['FX'],'S 40'], [P['FX']])
ver('15) o BOTAO TOUCH PASSIVO: o proprio botao',
    {'d1':1,'fonte':M.if_('TOUCH'),'passivo':1,'dst':[0,0,0,0]},
    toca('TOUCH'), [P['TOUCH']])

print('=== SEM ALFA: o PASSIVO fala do GAMA (24 dos 30 MODs PASSIVOS da biblioteca) ===')
# Sem ALFA o Suprime_Fonte sai na hora (FONTE_NENHUMA), mas o Suprime_Gatilhos NAO olha a
# fonte: ele roda pelo bit PASSIVO. E e este o uso dominante do PASSIVO na biblioteca real.
L3P = {'d1':1, 'passivo':1, 'gHold':M.ib('L3'), 'gHoldT':0, 'gHoldM':0,
       'tipo':2, 'dst':[10,0,0,0]}                 # TURBO no TRIANGLE: nao colide
ver('16) SEM ALFA + PASSIVO + gatilho HOLD no L3: o L3 cru chega ao jogo?',
    L3P, M.toque(P['L3'], 150, 60), [P['L3']])
ver('17) o mesmo em ATIVO (comparacao)',
    dict(L3P, passivo=0), M.toque(P['L3'], 150, 60), [P['L3']])

print('=== 1.0.52: O MODO POR ENTRADA — cada botao com excecao propria ===')
# A FORMA DO MAD MAX 07, com MODs genericos: um MOD PASSIVO, sem ALFA, com TRES gatilhos em
# tres botoes. Ate a 1.0.51 um unico campo calava os tres; a partir da 1.0.52 cada um tem o
# seu. Observa os TRES botoes crus de uma vez, e o DELTA vai para o SQUARE — que nao e
# observado aqui, pela armadilha registrada no alto deste arquivo.
TRES = {'d1':1, 'passivo':1,
        'gTog':   M.ib('L3'),
        'gHold':  M.ib('CROSS'), 'gHoldT':0, 'gHoldM':0,
        'gAfter': M.ib('CIRCLE'), 'gAfterT':0,
        'tipo':1, 'dst':[M.id_('SQUARE'),0,0,0]}
OLHA = [P['L3'], P['CROSS'], P['CIRCLE']]
TOCA3 = toca('L3') + toca('CROSS') + toca('CIRCLE')

ver('18) os tres em PASSIVO (o comportamento de sempre)',
    TRES, TOCA3, OLHA)
ver('19) excecao so no HOLD: so o CROSS chega',
    dict(TRES, atHold=1), TOCA3, OLHA)
ver('20) excecao no TOGGLE e no AFTER: L3 e CIRCLE chegam, o CROSS nao',
    dict(TRES, atTog=1, atAfter=1), TOCA3, OLHA)
ver('21) os tres com excecao: igual ao MOD em ATIVO',
    dict(TRES, atTog=1, atHold=1, atAfter=1), TOCA3, OLHA)
ver('22) controle: o MOD em ATIVO, sem excecao nenhuma',
    dict(TRES, passivo=0), TOCA3, OLHA)
ver('23) controle: excecoes marcadas com o MOD em ATIVO (bits inertes)',
    dict(TRES, passivo=0, atTog=1, atHold=1, atAfter=1), TOCA3, OLHA)

# A EXCECAO NAO DESLIGA A DETECCAO, so a supressao. O gatilho continua ligando o MOD, e o
# DELTA continua saindo — e isso precisa ser medido, senao "nada chega ao jogo" poderia
# estar sendo produzido por um MOD que parou de funcionar.
ver('24) com a excecao, o gatilho AINDA liga o MOD (o DELTA sai no SQUARE)',
    dict(TRES, atHold=1), toca('CROSS'), [P['SQUARE']])
ver('25) controle: sem a excecao, o mesmo DELTA no SQUARE',
    TRES, toca('CROSS'), [P['SQUARE']])

# O ALFA NAO ENTRA NESTA CONTA. O campo Modo do ALFA segue sendo o do ALFA; a excecao de um
# gatilho nao solta a fonte. Sem isto, "cada entrada com o seu campo" seria meia verdade.
ALFA3 = {'d1':1, 'fonte':M.if_('CROSS'), 'passivo':1,
         'gTog':M.ib('L3'), 'tipo':1, 'dst':[M.id_('SQUARE'),0,0,0]}
ver('26) ALFA no CROSS, excecao no TOGGLE: o CROSS do ALFA segue calado',
    dict(ALFA3, atTog=1), toca('CROSS'), [P['CROSS']])
ver('27) a mesma cena, olhando o L3 do gatilho: ele chega',
    dict(ALFA3, atTog=1), toca('L3'), [P['L3']])

# O BLOK e o quinto da lista, e cai no bit 14 pela conta do Gatilho_Idx — nao por escolha.
BLK = {'d1':1, 'passivo':1, 'gBlok':M.ib('CIRCLE'),
       'gTog':M.ib('L3'), 'tipo':1, 'dst':[M.id_('SQUARE'),0,0,0]}
ver('28) BLOK no CIRCLE, sem excecao: o CIRCLE cru nao chega',
    BLK, toca('CIRCLE'), [P['CIRCLE']])
ver('29) o mesmo com excecao no BLOK: o CIRCLE chega',
    dict(BLK, atBlok=1), toca('CIRCLE'), [P['CIRCLE']])
