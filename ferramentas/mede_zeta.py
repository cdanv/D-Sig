# mede_zeta.py — as cenas da secao 6 do MANUAL.md (O ZETA), e as da 5.6
# (os auto-finalizadores do DELTA, na secao D), e as da 1.0.50 (quem ENCERRA quem
# pelo DELTA, na secao E no fim deste arquivo).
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

# A VOLTA TAMBEM E UMA BORDA, e o BLOK do GAMA faz o mesmo que o BLOQ do ZETA. As cenas
# C1-C3 mediram a QUEDA; faltavam duas perguntas que o app precisa responder para avisar:
#   C4  o BLOK em BLOQUEIO suspende igual, entao fabrica a mesma borda de soltura?
#   C5  e a DEVOLUCAO? Quem le a subida — o TOGGLE — alterna de novo sem ninguem tocar?
# ALVO_T: sem ALFA, STATIC -> L1, TOGGLE no R1 VENDO O DELTA. Nao tem como ser ligado por
# outra coisa de proposito: tudo o que acontecer com ele veio do R1 que o outro escreve.
EMI_K = dict(EMI, gBlok=M.ib('CIRCLE'))                     # o emissor, com BLOK no CIRCLE
ALVO_S = dict(ALVO, gTog=M.ib('SQUARE'))                    # o alvo do C4, ligado pelo SQUARE
CTRL_S = dict(ALVO_S, dst=[M.id_('L2'),0,0,0]); del CTRL_S['veAfter']
# 0 LX trava o R1 | 100 SQUARE liga os alvos | 300-450 o CIRCLE segura o BLOK do emissor
ORD_K = ['I 18 80','S 100','I 8 100','S 40','I 8 0','S 160',
         'I 7 100','S 150','I 7 0','S 200']
ALVO_T = {'d1':1, 'tipo':1, 'dst':[M.id_('L1'),0,0,0],
          'gTog':M.ib('R1'), 'finTog':0, 'veTog':1}
CTRL_T = dict(ALVO_T, dst=[M.id_('L2'),0,0,0]); del CTRL_T['veTog']
# 100 LX trava o R1 (a SUBIDA) | 300 o bloqueador sobe (a QUEDA) | 450 ele cai (a VOLTA)
ORD_T = ['S 100','I 18 80','S 200','I 19 70','S 150','I 19 0','S 200']

ver('C4) o mesmo com BLOK do GAMA no emissor, em vez de BLOQ do ZETA',
    [EMI_K, BLQ, ALVO_S, CTRL_S], ORD_K, [R1B, L1B, L2B, RY])
ver('C5) a DEVOLUCAO e uma borda de APERTO: o TOGGLE que enxerga alterna duas vezes',
    [EMI, BLQ, ALVO_T, CTRL_T], ORD_T, [R1B, L1B, L2B, RY], zeta=[(1, 0, 0, 0b10)])


# =======================================================================================
# SECAO D — A AUTO-FINALIZACAO DO DELTA, E A POSICAO EM QUE O GAMA FICA
#
# Estas cenas nao sao do ZETA: sao da 5.6 do MANUAL. Moram aqui porque a ultima delas
# precisa de um BLOQUEADOR DE VERDADE, e o aparato de dois MODs que de fato emitem, cada
# um no seu eixo, ja estava montado neste arquivo.
#
# A PERGUNTA, do Daniel em 08/12/2026: "quais sao os casos em que DELTA auto finaliza, e
# qual o resultado disso quando GAMA esta em ALTERNA?", e depois a regra que ele enunciou:
# "por via de regra, toda auto finalizacao concluida pelo DELTA coloca GAMA na posicao de
# ligar novamente", e "o correto e o TURBO com ciclo encerrar a sequencia e ALFA (sem GAMA)
# chamar a sequencia novamente".
#
# O QUE ESTAS CENAS CONFEREM: toda auto-finalizacao que encerra o MOD faz
# "Inst_Ativa = Inst_Ativa & ~bit" — e esse bit E a posicao da chave do GAMA. Apagar o
# estado e devolver o GAMA ao LIGA nao sao duas consequencias, sao a mesma operacao. Por
# isso a regra do Daniel vale, e vale por construcao e nao por coincidencia.
#
# AS DUAS COISAS QUE PARECEM EXCECAO E NAO SAO:
#   D7  o STATIC COM ALFA. O AUTO-FIM dele roda no modo 0 do Estatc_Autofim, que solta a
#       TRAVA e marca o TETO e nunca toca no Inst_Ativa. Nao e auto-finalizacao do DELTA:
#       e o mesmo campo da tela servindo a duas funcoes, e so uma delas encerra o MOD.
#   D2  o DIRECT sem ALFA com HOLD em ATE. O ATE dispara na SOLTURA, e na soltura o valor
#       CRU do botao ja e zero — o MOD liga e se encerra no mesmo quadro, e NAO EMITE NADA.
#       Nao e excecao da regra; e um MOD configuravel, valido e completamente inerte.
#
# CADA CENA TEM O SEU CONTROLE, pela mesma razao da bateria de cima: D2 controla D1, D6
# controla D5, D8 controla D7 e D10 controla D9. Sem o par, D5 e D7 sairiam iguais a um
# MOD que simplesmente nao funciona.
# ---------------------------------------------------------------------------------------
QUATRO = []
for _k in range(4):
    QUATRO += ['I 8 100', 'S 60', 'I 8 0', 'S 240']          # quatro toques IGUAIS no SQUARE
DIR_T = {'d1':1, 'tipo':0, 'dst':[M.id_('L1'),0,0,0], 'gTog':M.ib('SQUARE')}
DIR_H = {'d1':1, 'tipo':0, 'dst':[M.id_('L1'),0,0,0],
         'gHold':M.ib('SQUARE'), 'gHoldT':3, 'gHoldM':1}     # gHoldM 1 = modo ATE

print()
print('=== A AUTO-FINALIZACAO DO DELTA, E A POSICAO EM QUE O GAMA FICA ===')
ver('D1) DIRECT sem ALFA, GAMA em ALTERNA, quatro toques iguais: quatro pulsos, nunca desliga',
    [DIR_T], ['S 100'] + QUATRO, [L1B])
ver('D2) controle, o mesmo com HOLD em ATE: liga e encerra no mesmo quadro, nada sai',
    [DIR_H], ['S 100'] + QUATRO, [L1B])

# E se o ATE nao entrega nada, QUANTOS dos cinco entregam? A pergunta nasceu de o MANUAL
# afirmar "um dos cinco" em dois lugares. Sao TRES: os que disparam com o botao ainda
# apertado. Um aperto longo, de 100 a 400, e o 2CLK com dois cliques.
UM_LONGO = ['S 100','I 8 100','S 300','I 8 0','S 400']
DOIS_CLK = ['S 100','I 8 100','S 50','I 8 0','S 50','I 8 100','S 300','I 8 0','S 400']
SQB = M.ib('SQUARE')
ver('D2a) DIRECT sem ALFA, TOGGLE: entrega (dispara na borda, o botao segue apertado)',
    [dict(DIR_T)], UM_LONGO, [L1B])
ver('D2b) DIRECT sem ALFA, HOLD APOS: entrega (conta com o botao apertado)',
    [{'d1':1, 'tipo':0, 'dst':[M.id_('L1'),0,0,0], 'gHold':SQB, 'gHoldT':3, 'gHoldM':0}],
    UM_LONGO, [L1B])
ver('D2c) DIRECT sem ALFA, 2CLK: entrega (dispara no segundo clique)',
    [{'d1':1, 'tipo':0, 'dst':[M.id_('L1'),0,0,0], 'g2clk':SQB}], DOIS_CLK, [L1B])
ver('D2d) DIRECT sem ALFA, HOLD ATE: INERTE (dispara na soltura)',
    [{'d1':1, 'tipo':0, 'dst':[M.id_('L1'),0,0,0], 'gHold':SQB, 'gHoldT':3, 'gHoldM':1}],
    UM_LONGO, [L1B])
ver('D2e) DIRECT sem ALFA, AFTER: INERTE (conta a partir da soltura)',
    [{'d1':1, 'tipo':0, 'dst':[M.id_('L1'),0,0,0], 'gAfter':SQB, 'gAfterT':0}],
    UM_LONGO, [L1B])

# Os dois auto-finalizadores configuraveis, sem ALFA: caem sozinhos, e UM toque religa.
EST_S = {'d1':1, 'tipo':1, 'autofim':4, 'dst':[M.id_('L1'),0,0,0], 'gTog':M.ib('CROSS')}
TRB_S = {'d1':1, 'tipo':2, 'ciclos':1, 'lat':0, 'tmp':[5,3,3,3],
         'dst':[M.id_('L1'),0,0,0], 'gTog':M.ib('CROSS')}
DOIS  = ['S 100','I 6 100','S 60','I 6 0','S 1200','I 6 100','S 60','I 6 0','S 500']
ver('D3) STATIC sem ALFA com AUTO-FIM de 500 ms: cai sozinho, e UM toque religa',
    [EST_S], DOIS, [L1B])
ver('D4) TURBO sem ALFA com CICLOS: cai sozinho, e UM toque religa',
    [TRB_S], DOIS, [L1B])

# O TURBO com CICLOS *COM* ALFA. O ramo que encerra a rajada nao tem trava de FONTE_NENHUMA,
# entao ele apaga o estado com ALFA ou sem. Quem rearma depois disso e a regra da 1.0.13,
# "quem tem chave manda na chave": havendo gatilho de estado, o Inst_Ativa pertence a ele.
TRB_A = {'d1':1, 'tipo':2, 'fonte':M.if_('L2'), 'ciclos':1, 'lat':0, 'tmp':[5,3,3,3],
         'dst':[M.id_('L1'),0,0,0], 'gTog':M.ib('SQUARE')}
TRB_N = dict(TRB_A); del TRB_N['gTog']                        # o mesmo MOD, sem GAMA
SUBE2 = ['S 100','I 1 100','S 900','I 1 0','S 360','I 1 100','S 500','I 1 0','S 200']
ver('D5) TURBO com CICLOS, COM ALFA e COM GAMA: duas subidas do L2, UMA rajada so',
    [TRB_A], SUBE2, [L1B])
ver('D6) controle, o mesmo SEM GAMA: o ALFA chama a sequencia de novo a cada SUBIDA',
    [TRB_N], SUBE2, [L1B])
SEGURA = ['S 100','I 1 100','S 1400','I 1 0','S 300']
ver('D6b) e SEGURAR o ALFA nao repete: uma sequencia, e nao entra em loop',
    [TRB_N], SEGURA, [L1B])

# O STATIC COM ALFA. A sonda: o MOD com ALFA nasce ligado, entao se ele continuar
# respondendo DEPOIS da janela do AUTO-FIM, o AUTO-FIM nao o desligou. D8 mostra como e
# a mesma sonda num MOD de fato desligado, para a cena poder falhar.
EST_A = {'d1':1, 'tipo':1, 'fonte':M.if_('LY'), 'autofim':4, 'mult':9,
         'dst':[M.id_('RY'),0,0,0], 'gTog':M.ib('SQUARE')}
PROVA = ['S 200','I 19 70','S 700','I 19 0','S 200','I 19 70','S 300','I 19 0','S 200']
DESL  = ['S 50','I 8 100','S 60','I 8 0'] + PROVA             # um toque no GAMA: desliga
ver('D7) STATIC COM ALFA + AUTO-FIM: o MOD segue de pe e responde depois da janela',
    [EST_A], PROVA, [RY])
ver('D8) controle, o mesmo com UM toque no GAMA antes: ai sim nada responde',
    [EST_A], DESL, [RY])

# A SUSPENSAO CONGELA O RELOGIO DO AUTO-FIM. A 5.6 do MANUAL ja media isso para o BLOK em
# BLOQUEIO (20 ms de suspensao adiando a janela de 1000 para 1020). Aqui e o ZETA BLOQ, com
# margem grande o bastante para nao haver duvida: 140 ms de suspensao, 600 -> 740.
PAUSA = ['S 100','I 6 100','S 60','I 6 0','S 80','I 19 70','S 150','I 19 0','S 700']
ver('D9) o BLOQ congela o relogio do AUTO-FIM: suspenso de 250 a 390, a queda vai de 600 a 740',
    [EST_S, BLQ], PAUSA, [L1B, RY], zeta=[(1, 0, 0, 0b10)])
ver('D10) controle, o mesmo SEM BLOQ: a queda vem no prazo cheio, em 600',
    [EST_S, BLQ], PAUSA, [L1B, RY])

# =====================================================================================
# SECAO E — QUEM ENCERRA QUEM, PELO DELTA (1.0.50)
# =====================================================================================
# O app passou a avisar que a SAIDA de um MOD encerra outro, quando o botao que ele
# escreve e gatilho de terceiro em MODO:FINALIZA com FISC+DLT. Afirmacao que nada
# confere e opiniao, entao aqui esta a medida.
#
# O QUE AS CENAS C1-C5 JA MEDIAM E O QUE FALTAVA: as C mediam a borda que a SUSPENSAO
# fabrica — o destino do MOD suspenso CAI e VOLTA sem dedo nenhum. Falta a forma simples,
# que nao precisa de suspensao alguma: o emissor simplesmente RESPONDE, o botao SOBE, e o
# gatilho de terceiro conta aquela subida.
#
# POR QUE O GATILHO E UM HOLD APOS, e nao o AFTER das cenas C: o AFTER conta a partir da
# SOLTURA, e aqui o que interessa e a SUBIDA do destino do emissor. O HOLD APOS dispara
# com o botao ainda em pe, que e exatamente o estado que um STATIC travado produz.
EMI_E  = {'d1':1, 'fonte':M.if_('LX'), 'tipo':1, 'dst':[M.id_('R1'),0,0,0]}
# a vitima: STATIC -> L1, ligada pelo TOGGLE no CIRCLE (fisico, ALTERNA). O gatilho que a
# mata e outro: HOLD APOS de 50 ms no R1, em FINALIZA, ENXERGANDO O DELTA.
ALVO_E = {'d1':1, 'tipo':1, 'dst':[M.id_('L1'),0,0,0], 'gTog':M.ib('CIRCLE'),
          'gHold':M.ib('R1'), 'gHoldT':0, 'gHoldM':0, 'finHold':1, 'veHold':1}
CTRL_E = dict(ALVO_E, dst=[M.id_('L2'),0,0,0]); del CTRL_E['veHold']   # o mesmo, em FISC
ALTN_E = dict(ALVO_E, dst=[M.id_('L2'),0,0,0]); ALTN_E['finHold'] = 0  # o mesmo, em ALTERNA
# 50 CIRCLE liga as vitimas | 250 o LX entra e o emissor trava o R1 | 600 o LX sai
ORD_E  = ['S 50','I 7 100','S 60','I 7 0','S 140','I 18 80','S 350','I 18 0','S 200']
# o mesmo, com o LX entrando DUAS vezes: o R1 sobe em 250 e outra vez em 750
ORD_E2 = ['S 50','I 7 100','S 60','I 7 0','S 140','I 18 80','S 350','I 18 0','S 150',
          'I 18 80','S 350','I 18 0','S 200']

print()
print('=== A SAIDA DE UM MOD ENCERRA O OUTRO (ninguem toca no R1) ===')
ver('E1) HOLD APOS 50ms no R1, FINALIZA + FISC+DLT: o L1 cai em 310, sem dedo nenhum',
    [EMI_E, ALVO_E, CTRL_E], ORD_E, [R1B, L1B, L2B])
ver('E2) controle, os dois em FISC: o R1 sobe igual e ninguem cai',
    [EMI_E, CTRL_E, dict(CTRL_E, dst=[M.id_('L1'),0,0,0])], ORD_E, [R1B, L1B, L2B])
ver('E3) o mesmo em ALTERNA: cai igual na PRIMEIRA vez — aqui os dois sao indistinguiveis',
    [EMI_E, ALTN_E], ORD_E, [R1B, L1B, L2B])

# A DISTINCAO QUE JUSTIFICA AVISAR SO NO FINALIZA. Na primeira vez os dois modos dao o
# mesmo resultado, porque a vitima estava ligada e qualquer um dos dois a desliga. A
# diferenca aparece no SEGUNDO acionamento: o FINALIZA e de mao unica, o ALTERNA volta.
print()
print('=== A DIFERENCA ESTA NO SEGUNDO ACIONAMENTO (o R1 sobe duas vezes) ===')
ver('E4) FINALIZA: cai em 310 e NAO VOLTA, mesmo o R1 subindo de novo em 750',
    [EMI_E, ALVO_E], ORD_E2, [R1B, L1B, L2B])
ver('E5) ALTERNA: cai em 310 e VOLTA em 810, 60 ms depois da segunda subida',
    [EMI_E, ALTN_E], ORD_E2, [R1B, L1B, L2B])
