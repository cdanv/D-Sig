# diag.py — monta as builds de DIAGNOSTICO e de CONTROLE do tempo de volta.
#
# A PERGUNTA: as chamadas de funcao de um quadro cabem nos 10 ms do Cronus?
# O simulador nao pode responder: o sim/gpcrt.h define get_rtime() como a CONSTANTE
# RT = 10. A pergunta e estruturalmente inacessivel ali, e so o aparelho responde.
#
# O INSTRUMENTO JA EXISTE NO APARELHO: get_rtime() devolve quanto tempo a volta anterior
# levou. Se o script nao couber na fatia, a volta seguinte chega atrasada e o numero passa
# de 10. Toda a aritmetica de tempo do D-Sig ja depende disso (23 usos no fonte).
#
# COMO O NUMERO SAI: por set_val() em eixos livres, que e API que este script ja usa em
# toda parte — nao invento chamada nova (regra: nao ser o primeiro a descobrir se o
# compilador aceita algo). O PLOT do Device Monitor grafa esses eixos, e e o mesmo
# instrumento que mediu os 149,8/50,1 ms do TURBO.
#
#   RX = o tempo desta volta, em ms
#   RY = o maior ja visto desde o boot (ignorando os 300 primeiros quadros)
#   LX = so na build de CONTROLE: o degrau da rampa x5
#
# POR QUE IGNORAR 300 QUADROS: o boot carrega configuracao e desenha tela. Um pico ali
# e esperado e fixaria o maximo para sempre, escondendo o regime permanente.
#
# A BUILD DE CONTROLE existe porque leitura que nao pode subir nao prova nada. Ela poe um
# laco de desperdicio que DOBRA a cada 100 quadros ate a volta passar de 25 ms, e entao
# para. Se o RY subir, o instrumento enxerga estouro, e um "10" na build de diagnostico e
# folga de verdade. Se ficar pregado em 10 com a rampa inteira, get_rtime() e constante
# neste firmware, o metodo e cego, e a conclusao e trocar de metodo — nao "esta tudo bem".
#
# A rampa para sozinha em dois lugares (volta > 25 ms, ou 10 duplicacoes) para nao haver
# volta gigante: o pior que acontece sao dois quadros a ~2x o limiar.
#
# AS BUILDS MEXEM NOS EIXOS RX/RY (e LX no controle). Sao builds de medicao, nao de jogo:
# a camera vai andar. Os MODs rodam igual, que e o que se quer medir.
#
# uso: python3 diag.py <entrada.gpc> <saida.gpc> [controle]
import io, sys

DECL_DIAG = """int Dg_Rt = 0; int Dg_Max = 0; int Dg_Fr = 0;
"""

CORPO_DIAG = """    Dg_Rt = get_rtime();
    if(Dg_Fr < 300) Dg_Fr = Dg_Fr + 1;
    else if(Dg_Rt > Dg_Max) Dg_Max = Dg_Rt;
    set_val(PS5_RX, Dg_Rt);
    set_val(PS5_RY, Dg_Max);
"""

DECL_CTRL = """int Dg_Rt = 0; int Dg_Max = 0; int Dg_Fr = 0;
int Dg_N = 1000; int Dg_I = 0; int Dg_Lixo = 0;
int Dg_Passo = 0; int Dg_Parou = 0; int Dg_C = 0;
"""

CORPO_CTRL = """    if(!Dg_Parou) {
        Dg_I = 0;
        while(Dg_I < Dg_N) { Dg_Lixo = Dg_Lixo + Dg_I; Dg_I = Dg_I + 1; }
    }
    Dg_Rt = get_rtime();
    if(Dg_Fr < 300) Dg_Fr = Dg_Fr + 1;
    else if(Dg_Rt > Dg_Max) Dg_Max = Dg_Rt;
    if(Dg_Rt > 25) Dg_Parou = 1;
    if(!Dg_Parou) {
        Dg_C = Dg_C + 1;
        if(Dg_C >= 100) {
            Dg_C = 0;
            Dg_N = Dg_N * 2;
            Dg_Passo = Dg_Passo + 1;
            if(Dg_Passo >= 10) Dg_Parou = 1;
        }
    }
    set_val(PS5_RX, Dg_Rt);
    set_val(PS5_RY, Dg_Max);
    set_val(PS5_LX, Dg_Passo * 5);
"""

ent, sai = sys.argv[1], sys.argv[2]
ctrl = len(sys.argv) > 3 and sys.argv[3] == 'controle'
s = io.open(ent, encoding='utf-8').read()

# 1) as globais, logo antes do main — ponto em que todas as outras ja foram declaradas
anc = '\nmain {\n'
if s.count(anc) != 1:
    sys.exit('nao achei um main unico em ' + ent)
s = s.replace(anc, '\n' + (DECL_CTRL if ctrl else DECL_DIAG) + 'main {\n')

# 2) o corpo, DEPOIS do Saidas_Manter(), que e a ultima coisa que o motor escreve
anc2 = '    Saidas_Manter();\n}\n'
if s.count(anc2) != 1:
    sys.exit('nao achei o fim do main em ' + ent)
s = s.replace(anc2, '    Saidas_Manter();\n' + (CORPO_CTRL if ctrl else CORPO_DIAG) + '}\n')

io.open(sai, 'w', encoding='utf-8').write(s)
print('%s -> %s  (%s)' % (ent.split('/')[-1], sai.split('/')[-1],
                          'CONTROLE, com rampa' if ctrl else 'diagnostico'))
