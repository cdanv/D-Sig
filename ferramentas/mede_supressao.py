# mede_supressao.py — as sete cenas do item 6 do COMPORTAMENTO.md (a supressao).
# Observa a ENTRADA FISICA em vez de um destino: e isso que mede supressao, nao resposta.
# uso: python3 ferramentas/mede_supressao.py
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import medir as M
M.EXE = M.constroi()
CI = M.ib('CIRCLE')
P = {'CROSS':6,'CIRCLE':7,'SQUARE':8,'LY':19,'LX':18}

def ver(t, mod, ordens, watch):
    ev = M.roda(M.cena_de(M.trincas({"m":mod})["m"], ordens, watch=watch))[0]
    lim = [x for x in ev if not (x[0]==0 and x[2]==0)]
    print(t); print('    ', ' '.join('%d:out%d=%d'%x for x in lim) or '(NADA chega ao jogo)')

tocar = lambda b: ['I %d 100'%P[b], 'S 100', 'I %d 0'%P[b], 'S 50']

print('=== BOTAO como ALFA ===')
ver('1) CROSS PASSIVO, MOD ligado (nasce ligado)',
    {'d1':1,'fonte':M.if_('CROSS'),'passivo':1,'dst':[0,0,0,0]}, tocar('CROSS'), [P['CROSS']])
ver('2) CROSS PASSIVO, MOD DESLIGADO antes por um gatilho no CIRCLE',
    {'d1':1,'fonte':M.if_('CROSS'),'passivo':1,'gTog':CI,'dst':[0,0,0,0]},
    M.toque(P['CIRCLE'],50,50)+tocar('CROSS'), [P['CROSS']])
ver('3) CROSS PASSIVO, mas o MOD so vale em D2 (aparelho em D1)',
    {'d1':0,'d2':1,'fonte':M.if_('CROSS'),'passivo':1,'dst':[0,0,0,0]}, tocar('CROSS'), [P['CROSS']])
ver('4) CROSS ATIVO (comparacao)',
    {'d1':1,'fonte':M.if_('CROSS'),'passivo':0,'dst':[0,0,0,0]}, tocar('CROSS'), [P['CROSS']])

print('=== o BOTAO DO GATILHO de um MOD PASSIVO ===')
ver('5) ALFA CROSS PASSIVO + gatilho no CIRCLE: o CIRCLE chega ao jogo?',
    {'d1':1,'fonte':M.if_('CROSS'),'passivo':1,'gTog':CI,'dst':[0,0,0,0]},
    tocar('CIRCLE'), [P['CIRCLE']])
ver('6) o mesmo em ATIVO (comparacao)',
    {'d1':1,'fonte':M.if_('CROSS'),'passivo':0,'gTog':CI,'dst':[0,0,0,0]},
    tocar('CIRCLE'), [P['CIRCLE']])

print('=== EIXO como ALFA ===')
ver('7) LY PASSIVO, THR_IN 50: o LY passa ABAIXO do limiar?',
    {'d1':1,'fonte':M.if_('LY'),'passivo':1,'tin':10,'dst':[0,0,0,0]},
    ['I %d 20'%P['LY'],'S 60','I %d 80'%P['LY'],'S 60','I %d 0'%P['LY'],'S 40'], [P['LY']])
