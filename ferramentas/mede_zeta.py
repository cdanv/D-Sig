# mede_zeta.py — as cenas da secao 6 do MANUAL.md: O ZETA.
#
# O QUE ESTE BANCO MEDE: as tres relacoes entre MODs — ASSOC, EXCL e BLOQ — com DOIS MODs
# que de fato emitem, cada um no seu eixo, para que a cena possa falhar.
#
# ARMADILHA DESTA BATERIA, paga uma vez: uma primeira versao usou um MOD TURBO sem fonte
# como agressor. Ele nunca respondeu, entao a cena com EXCL saiu IDENTICA ao controle e
# parecia dizer que o EXCL nao faz nada. Nao e o que acontece — a cena e que nao podia
# falhar. Toda cena daqui tem o seu controle ao lado por causa disso.
#
# uso: python3 ferramentas/mede_zeta.py
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import medir as M

M.EXE = M.constroi()
RX, RY = 20, 21

def ver(t, mods, ordens, watch, zeta=()):
    cs = M.trincas({str(i): m for i, m in enumerate(mods)})
    cs = [cs[str(i)] for i in range(len(mods))]
    ev = M.roda(M.cena_de(cs, ordens, watch=watch, zeta=zeta))[0]
    lim = [x for x in ev if not (x[0] == 0 and x[2] == 0)]
    print(t)
    print('     ', ' '.join('%d:out%d=%d' % x for x in lim) or '(nada)')

# A MATRIZ e o ORFAO, para o ASSOC.
MATRIZ = {'d1':1, 'fonte':M.if_('LX'), 'mult':9, 'dst':[M.id_('RX'),0,0,0]}
ORF    = {'d1':1,                      'mult':9, 'dst':[M.id_('RY'),0,0,0]}   # sem ALFA
ENT_X  = ['I 18 80','S 80','I 18 0','S 40']
Z_ASC  = [(2, 0, 0b01, 0)]                      # MOD_02 ASSOC -> MOD_01

print('=== ASSOC: de quem e o DELTA, e de quem e o BETA? ===')
ver('A1) matriz LX->RX x1.0 + orfao ASSOC ->RY x1.0  (LX=80)',
    [MATRIZ, ORF], ENT_X, [RX, RY], zeta=Z_ASC)
ver('A2) o ORFAO com MULT x0.5  (o BETA do orfao vale?)',
    [MATRIZ, dict(ORF, mult=4)], ENT_X, [RX, RY], zeta=Z_ASC)
ver('A3) a MATRIZ com MULT x0.5  (o BETA da matriz vem embutido?)',
    [dict(MATRIZ, mult=4), ORF], ENT_X, [RX, RY], zeta=Z_ASC)
ver('A4) orfao com DELTA STATIC (a resposta e a DELE ou a da matriz?)',
    [MATRIZ, dict(ORF, tipo=1)], ENT_X, [RX, RY], zeta=Z_ASC)
ver('A5) orfao com gatilho TOGGLE no CIRCLE, nunca tocado (o GAMA dele vale?)',
    [MATRIZ, dict(ORF, gTog=M.ib('CIRCLE'))], ENT_X, [RX, RY], zeta=Z_ASC)
ver('A6) matriz com THR_IN 50 e LX=20 (fora da zona DA MATRIZ)',
    [dict(MATRIZ, tin=10), ORF], ['I 18 20','S 80','I 18 0','S 40'], [RX, RY], zeta=Z_ASC)

# Para o EXCL e o BLOQ: dois MODs com fonte propria, um em cada eixo.
# O MOD_01 fica de pe desde t=0; o MOD_02 sobe em 300 e cai em 450; o MOD_01 cai em 600.
A   = {'d1':1, 'fonte':M.if_('LX'), 'mult':9, 'dst':[M.id_('RX'),0,0,0]}
B   = {'d1':1, 'fonte':M.if_('LY'), 'mult':9, 'dst':[M.id_('RY'),0,0,0]}
ORD = ['I 18 80','S 300','I 19 70','S 150','I 19 0','S 150','I 18 0','S 60']

print('=== EXCL: a mascara e da VITIMA, e a exclusao NAO devolve ===')
ver('E1) mascara so no MOD_02 -> MOD_01, e o MOD_01 ja de pe: nada deve acontecer',
    [A, B], ORD, [RX, RY], zeta=[(2, 0b01, 0, 0)])
ver('E2) controle, sem ZETA nenhum  (tem de sair IGUAL a E1)',
    [A, B], ORD, [RX, RY])
ver('E3) mascara nos dois sentidos: o MOD_01 cai 1 quadro depois do MOD_02 subir',
    [A, B], ORD, [RX, RY], zeta=[(1, 0b10, 0, 0), (2, 0b01, 0, 0)])

print('=== BLOQ: a RESPOSTA do bloqueador, e ele DEVOLVE ===')
ver('B1) BLOQ do MOD_01 <- MOD_02: o RX cai em 310 e VOLTA em 450',
    [A, B], ORD, [RX, RY], zeta=[(1, 0, 0, 0b10)])
ver('B2) controle, sem BLOQ',
    [A, B], ORD, [RX, RY])

# ---------------------------------------------------------------------------------------
# A BORDA QUE O BLOQ FABRICA. Este bloco saiu de uma investigacao em jogo (GTA VI, o
# acelerador travado que era encerrado ao frear). O B1 acima mede que o BLOQ derruba a
# resposta do bloqueado e a devolve. O que NINGUEM media e a consequencia disso para
# TERCEIROS: se o destino do bloqueado e um BOTAO, a queda dele e, para quem le aquele
# botao com FISC+DLT, uma SOLTURA — indistinguivel de um dedo saindo.
#
# POR QUE COM DELTA STATIC e nao DIRECT: num DIRECT a queda do destino se confunde com a
# fonte saindo da zona, e quem olha a cena pensa que foi o ALFA. No STATIC a entrada nao
# muda, o MOD segue ligado, e o destino cai mesmo assim. Nao ha outra explicacao possivel.
#
# O AFTER e a vitima natural porque ele conta a partir da SOLTURA (secao 4.4): ele nao
# precisa que ninguem aperte o botao, so que o botao CAIA.
EMI = {'d1':1, 'fonte':M.if_('LX'), 'tipo':1, 'dst':[M.id_('R1'),0,0,0]}   # trava o R1
BLQ = {'d1':1, 'fonte':M.if_('LY'), 'mult':9, 'dst':[M.id_('RY'),0,0,0]}   # o bloqueador
# Sem ALFA, ligado por TOGGLE no CIRCLE. AFTER no R1 em FINALIZA, 50 ms, VENDO O DELTA.
ALVO = {'d1':1, 'tipo':1, 'dst':[M.id_('L1'),0,0,0], 'gTog':M.ib('CIRCLE'),
        'gAfter':M.ib('R1'), 'gAfterT':0, 'finAfter':1, 'veAfter':1}
CTRL = dict(ALVO, dst=[M.id_('L2'),0,0,0])      # o mesmo, SEM veAfter: le so o R1 fisico
del CTRL['veAfter']
# 0 LX entra e o R1 trava | 100 CIRCLE liga os dois alvos | 300 o bloqueador sobe
# 450 o bloqueador cai. Ninguem toca no R1 em instante nenhum.
ORD_B = ['I 18 80','S 100','I 7 100','S 40','I 7 0','S 160',
         'I 19 70','S 150','I 19 0','S 200']
R1B, L1B, L2B = 3, 0, 1

print()
print('=== A BORDA QUE O BLOQ FABRICA no destino do MOD suspenso ===')
ver('C1) BLOQ no emissor: o R1 cai em 310, e o AFTER que enxerga o DELTA finaliza',
    [EMI, BLQ, ALVO, CTRL], ORD_B, [R1B, L1B, L2B, RY], zeta=[(1, 0, 0, 0b10)])
ver('C2) controle SEM BLOQ: o R1 nao cai, e nenhum dos dois alvos morre',
    [EMI, BLQ, ALVO, CTRL], ORD_B, [R1B, L1B, L2B, RY])
ver('C3) controle SEM veAfter nos dois: o R1 cai igual, e ninguem morre',
    [EMI, BLQ, CTRL, dict(CTRL, dst=[M.id_('L1'),0,0,0])], ORD_B,
    [R1B, L1B, L2B, RY], zeta=[(1, 0, 0, 0b10)])
