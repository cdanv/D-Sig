# mede_tela.py — as cenas da secao 7 do MANUAL.md: OS MENUS E A TELA.
#
# O QUE ESTE BANCO MEDE, e que nenhum outro mede: o APARELHO, nao um MOD. As outras
# baterias perguntam "a resposta saiu?"; esta pergunta "o menu abriu?", "o dominio trocou?",
# "o aparelho congelou?" — e todas essas perguntas se respondem pelo MESMO instrumento,
# porque um aparelho congelado nao responde. O MOD_01 daqui e so um indicador: LX -> RX,
# sempre de pe. Se o RX cai sem o LX cair, foi o aparelho.
#
# O instrumento nao le o OLED: le o efeito. Nao da para medir o que esta ESCRITO na tela —
# da para medir se os MODs rodam, se os botoes chegam ao jogo e qual dominio esta valendo.
# O que a tela DIZ fica como coluna do Daniel.
#
# O harness liga o D1 no boot (Switch_Mode(1)), entao toda cena comeca com dominio aceso.
#
# uso: python3 ferramentas/mede_tela.py
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import medir as M

M.EXE = M.constroi()
RX = 20
B  = {'L1':0, 'L3':2, 'R1':3, 'R3':5, 'CROSS':6, 'CIRCLE':7, 'SQUARE':8, 'SHARE':15,
      'DOWN':11, 'OPTIONS':16, 'L2':1}

def ver(t, mods, ordens, watch, zeta=()):
    cs = M.trincas({str(i): m for i, m in enumerate(mods)})
    cs = [cs[str(i)] for i in range(len(mods))]
    ev = M.roda(M.cena_de(cs, ordens, watch=watch, zeta=zeta))[0]
    lim = [x for x in ev if not (x[0] == 0 and x[2] == 0)]
    print(t)
    print('     ', ' '.join('%d:out%d=%d' % x for x in lim) or '(nada)')

def ap(btn, dur=60, folga=60):      # um aperto: sobe, espera, desce, espera
    return ['I %d 100' % B[btn], 'S %d' % dur, 'I %d 0' % B[btn], 'S %d' % folga]

def par(a, b, dur=60, folga=60):    # a segurado + aperto em b (os comandos de dominio)
    return ['I %d 100' % B[a], 'S 20', 'I %d 100' % B[b], 'S %d' % dur,
            'I %d 0' % B[b], 'S 20', 'I %d 0' % B[a], 'S %d' % folga]

# O INDICADOR: LX -> RX, sem gatilho, sempre de pe enquanto o LX estiver de pe.
IND = {'d1':1, 'fonte':M.if_('LX'), 'mult':9, 'dst':[M.id_('RX'),0,0,0]}
LX_SOBE = ['I 18 80','S 100']
LX_CAI  = ['I 18 0','S 60']

print('=== O MENU DE STATUS (OPTIONS solto) CONGELA os MODs? ===')
ver('T1) indicador de pe; OPTIONS em 100ms abre; OPTIONS em 400ms fecha',
    [IND], LX_SOBE + ap('OPTIONS') + ['S 180'] + ap('OPTIONS') + ['S 120'] + LX_CAI, [RX])
ver('T2) controle: os MESMOS tempos sem tocar no OPTIONS',
    [IND], LX_SOBE + ['S 120','S 60','S 180','S 120','S 60','S 120'] + LX_CAI, [RX])

print('=== O MENU DE CONFIGURACAO (R1 + OPTIONS) tambem congela? ===')
ver('T3) indicador de pe; R1+OPTIONS abre o MenuDin',
    [IND], LX_SOBE + par('R1','OPTIONS') + ['S 200'] + LX_CAI, [RX])

print('=== Com o MenuDin aberto, os botoes chegam ao jogo? ===')
ver('T4) abre o MenuDin e depois aperta o CROSS: o CROSS cru chega?',
    [IND], par('R1','OPTIONS') + ['S 100'] + ap('CROSS') + ['S 60'], [B['CROSS']])
ver('T5) controle: o mesmo CROSS sem abrir o MenuDin',
    [IND], ['S 220'] + ap('CROSS') + ['S 60'], [B['CROSS']])

print('=== O DOMINIO: duplo clique liga e desliga (D1 = L1 + duplo L3) ===')
ver('T6) indicador de pe; L1 + duplo L3 DESLIGA o D1 (ja aceso no boot)',
    [IND], LX_SOBE + ['I 0 100','S 20'] + ap('L3',40,40) + ap('L3',40,40) +
           ['I 0 0','S 200'] + LX_CAI, [RX])
ver('T7) o mesmo com UM clique so (a janela fecha, nada troca)',
    [IND], LX_SOBE + ['I 0 100','S 20'] + ap('L3',40,40) +
           ['I 0 0','S 400'] + LX_CAI, [RX])

print('=== D3 = L1 + L3 SEGURADO (TIME_HOLD 500ms) ===')
ver('T8) indicador de pe no D1; L1 + L3 segurado 600ms cai no D3',
    [IND], LX_SOBE + ['I 0 100','S 20','I 2 100','S 600','I 2 0','S 20','I 0 0','S 120'] +
           LX_CAI, [RX])
ver('T9) o mesmo soltando em 300ms (nao chega ao TIME_HOLD)',
    [IND], LX_SOBE + ['I 0 100','S 20','I 2 100','S 300','I 2 0','S 20','I 0 0','S 300'] +
           LX_CAI, [RX])

print('=== Sem dominio nenhum, o MenuDin abre? ===')
ver('T10) desliga o D1, tenta R1+OPTIONS, e aperta o CROSS: o CROSS chega?',
    [IND], ['I 0 100','S 20'] + ap('L3',40,40) + ap('L3',40,40) + ['I 0 0','S 100'] +
           par('R1','OPTIONS') + ['S 100'] + ap('CROSS') + ['S 60'], [B['CROSS']])

print('=== Voltar ao dominio com a entrada AINDA DE PE reativa o MOD? ===')
# Switch_Mode -> Reset_Perfil -> Ent_Trava = 0x7FFFFFFF: "nenhuma instancia opera ate
# passar por repouso". Entao nao basta o dominio voltar: a entrada tem de ter caido.
DUPLO = ['I 0 100','S 20'] + ap('L3',40,40) + ap('L3',40,40) + ['I 0 0','S 100']
ver('T11) LX de pe; desliga o D1; religa o D1 — o LX nunca caiu',
    [IND], LX_SOBE + DUPLO + DUPLO + ['S 200'] + LX_CAI, [RX])
ver('T12) o mesmo, mas SOLTANDO o LX antes de religar',
    [IND], LX_SOBE + DUPLO + LX_CAI + DUPLO + LX_SOBE + ['S 200'] + LX_CAI, [RX])

print('=== O touchpad nasce anulado ou chegando ao jogo? ===')
ver('T13) dedo apoiado num aparelho recem-ligado (FingOff_Enabled nasce FALSE)',
    [IND], ['I 22 100','I 24 60','S 150','I 22 0','I 24 0','S 60'], [22, 24])
# ARMADILHA, paga aqui: com o menu de status ABERTO o Rodar_Mods sai antes de chamar o
# Util_Touchpad, entao o dedo chega ao jogo por CONGELAMENTO, nao por configuracao. A cena
# tem de FECHAR o menu antes de medir, senao ela mede a coisa errada e parece dizer que o
# L2 + duplo DOWN nao funciona.
ver('T14) abre o status, L2 + duplo DOWN, FECHA o status, e so entao apoia o dedo',
    [IND], ap('OPTIONS') + ['S 60','I 1 100','S 20'] + ap('DOWN',40,40) + ap('DOWN',40,40) +
           ['I 1 0','S 60'] + ap('OPTIONS') + ['S 100'] +
           ['I 22 100','I 24 60','S 150','I 22 0','I 24 0','S 60'], [22, 24])
ver('T15) controle: o mesmo caminho SEM o L2 + duplo DOWN',
    [IND], ap('OPTIONS') + ['S 60','S 20','S 160','S 60'] + ap('OPTIONS') + ['S 100'] +
           ['I 22 100','I 24 60','S 150','I 22 0','I 24 0','S 60'], [22, 24])

print('=== O que o MenuDin NAO bloqueia ===')
# O Menu_Din_Bloqueia zera 14 BOTOES. Os quatro EIXOS nao estao na lista.
ver('T16) com o MenuDin aberto, o LX cru chega ao jogo?',
    [IND], par('R1','OPTIONS') + ['S 100','I 18 80','S 150','I 18 0','S 60'], [18])
ver('T17) e o OPTIONS, que fica fora de proposito?',
    [IND], par('R1','OPTIONS') + ['S 100'] + ap('OPTIONS') + ['S 60'], [B['OPTIONS']])
ver('T18) e o SHARE, que a tela CONFIRMAR usa para gravar?',
    [IND], par('R1','OPTIONS') + ['S 100'] + ap('SHARE') + ['S 60'], [15])

print('=== O menu de status DEVOLVE o touchpad anulado enquanto esta aberto? ===')
# Util_Touchpad vive DENTRO do Rodar_Mods, que o MenuLevel barra. Entao o anulamento
# tambem congela — e o dedo volta a chegar ao jogo enquanto o menu de status esta aberto.
LIGA_TP = (ap('OPTIONS') + ['S 60','I 1 100','S 20'] + ap('DOWN',40,40) + ap('DOWN',40,40) +
           ['I 1 0','S 60'] + ap('OPTIONS') + ['S 100'])
ver('T19) touchpad anulado, menu FECHADO (o controle de T14)',
    [IND], LIGA_TP + ['I 22 100','I 24 60','S 150','I 22 0','I 24 0','S 60'], [22, 24])
ver('T20) o mesmo, mas com o menu de status ABERTO na hora do dedo',
    [IND], LIGA_TP + ap('OPTIONS') + ['S 100','I 22 100','I 24 60','S 150',
                                      'I 22 0','I 24 0','S 60'], [22, 24])

print('=== 1.0.22: A REGRA DOS DOIS MENUS, entrada por entrada ===')
# A regra do Daniel: o menu de STATUS congela os MODs e deixa o controle NORMAL; o de
# CONFIGURACAO suprime TUDO. Estas duas cenas conferem as 24 entradas do controle de uma
# vez, e nao um botao de amostra.
#
# ARMADILHA, paga aqui: o R1 do COMBO DE ABERTURA chega ao jogo nos ~20ms antes de o
# OPTIONS fechar a combinacao — ele e botao normal ate o combo disparar. Uma primeira
# versao desta varredura contou isso e relatou "o R1 passa com o menu aberto", que e
# falso. Por isso o corte de tempo abaixo.
TODAS = {0:'L1',1:'L2',2:'L3',3:'R1',4:'R2',5:'R3',6:'CROSS',7:'CIRCLE',8:'SQUARE',
         9:'TRIANGLE',10:'UP',11:'DOWN',12:'LEFT',13:'RIGHT',14:'TOUCH',15:'SHARE',
         17:'PS',18:'LX',19:'LY',20:'RX',21:'RY',22:'FINGER1',24:'FINGER1X',25:'FINGER1Y'}

def inventario(titulo, abre, desde):
    alvos = list(TODAS)
    ordens = list(abre)
    for k in alvos:
        ordens += ['I %d 100' % k, 'S 80', 'I %d 0' % k, 'S 40']
    cs = M.trincas({'0': IND}); cs = [cs['0']]
    ev = M.roda(M.cena_de(cs, ordens, watch=alvos))[0]
    chegou = sorted({b for t, b, v in ev if v and t >= desde})
    passa = [TODAS[k] for k in alvos if k in chegou]
    bloq  = [TODAS[k] for k in alvos if k not in chegou]
    print(titulo)
    print('      CHEGA (%2d): %s' % (len(passa), ' '.join(passa) or '(nenhuma)'))
    print('      BLOQ  (%2d): %s' % (len(bloq),  ' '.join(bloq)  or '(nenhuma)'))

inventario('T21) menu de STATUS: o controle fica NORMAL',
           ['I 16 100', 'S 60', 'I 16 0', 'S 200'], 260)
inventario('T22) menu de CONFIGURACAO: TUDO e suprimido',
           par('R1', 'OPTIONS') + ['S 200'], 100)
ver('T23) e o MOD, no menu de status, esta congelado?',
    [IND], ['I 16 100','S 60','I 16 0','S 200','I 18 80','S 150','I 18 0','S 60'], [RX])
