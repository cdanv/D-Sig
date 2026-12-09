#!/usr/bin/env python3
"""Confere TODA tabela que existe nos dois lados: app e script.

POR QUE ESTA E A AUDITORIA MAIS IMPORTANTE DO PROJETO: o app grava um INDICE nos bits, e o
script traduz esse indice em milissegundos. Se as duas tabelas discordarem, o app mostra
"150ms", o Cronus aplica outra coisa, nada dá erro e nada avisa. Nenhum teste de
comportamento pega: o script faz exatamente o que a tabela DELE manda.

Ja aconteceu neste projeto, em escala menor: o Football tinha tmp=250/50 ms no script e
150/30 ms na biblioteca, porque o script era mais novo que a exportacao.

O QUE SE CONFERE:
  - as tabelas de TEMPO, valor por valor: TPASSO, TLAT, TAFTER, TDELAY, THOLD;
  - as tabelas de ESCOLHA, pelo TAMANHO contra o radix do empacotamento: um indice fora
    do radix transborda para o campo vizinho, que foi o defeito do THR_OUT;
  - os limites do editor do OLED contra o que o app oferece.

uso: python3 testa_tabelas.py [script.gpc] [index.html]
"""
import json
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
GPC = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(AQUI, 'D-Sig.gpc')
APP = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.join(AQUI, 'index.html')

g = open(GPC, encoding='utf-8').read()
h = open(APP, encoding='utf-8').read()
_m = re.search(r'<script type="text/plain" id="tpl">(.*?)</script>', h, re.S)
assert _m, 'template nao encontrado no index.html'
app = h[:_m.start(1)] + h[_m.end(1):]

falhas = []


def diz(nome, ok, det=''):
    if not ok:
        falhas.append(nome)
    print(f'  [{"ok " if ok else "FALHOU"}] {nome}' + (f'   {det}' if det else ''))


def tab_script(fn):
    """Le a escada de 'if(idx == N) return V;' de uma funcao e devolve a lista."""
    m = re.search(r'function ' + fn + r'\(\w+\)\s*\{(.*?)\n\}', g, re.S)
    if not m:
        return None
    corpo = m.group(1)
    vals = {int(a): int(b) for a, b in
            re.findall(r'if\(\w+\s*==\s*(\d+)\)\s*return\s*(-?\d+);', corpo)}
    mf = re.search(r'\n\s*return\s*(-?\d+);\s*$', corpo)
    if mf:
        vals[max(vals) + 1 if vals else 0] = int(mf.group(1))
    return [vals[k] for k in sorted(vals)] if vals else None


def tab_app(nome):
    # 1.0.31: a THOLD nao e um literal, e gerada por laco. Reproduzir a geracao aqui seria
    # criar uma terceira copia da regra; em vez disso le-se o PROPRIO laco do app.
    if nome == 'THOLD':
        import subprocess as _sp
        _r = _sp.run(['node', '-e',
                      'const f=require("fs").readFileSync(process.argv[1],"utf8");'
                      'const m=f.match(/var THOLD=\\(function\\(\\)\\{[\\s\\S]*?return v\\}\\)\\(\\);/);'
                      'if(!m){process.exit(3)}eval(m[0]);console.log(THOLD.join(","))',
                      APP], capture_output=True, text=True, timeout=30)
        if _r.returncode != 0:
            return None
        return _r.stdout.strip().split(',')
    m = re.search(r'var ' + nome + r'\s*=\s*\[(.*?)\];', app, re.S)
    if not m:
        return None
    return [x.strip().strip("'\"") for x in m.group(1).split(',')]


def ms(txt):
    """'0.15s' -> 150, '150ms' -> 150, 'OFF'/'---'/'ATIVO' -> None"""
    t = txt.strip()
    if re.match(r'^-?\d+(\.\d+)?s$', t):
        return int(round(float(t[:-1]) * 1000))
    if re.match(r'^\d+ms$', t):
        return int(t[:-2])
    if re.match(r'^\d+\.\d+s$', t):
        return int(round(float(t[:-1]) * 1000))
    return None


PARES = [
    ('TPASSO', 'Trb_Tempo_Ms',    'tempo de cada passo do TURBO'),
    ('TLAT',   'Trb_Lat_Ms',      'latencia entre passos do TURBO'),
    ('TAFTER', 'After_Ms',        'atraso do GAMA AFTER'),
    # 1.0.30: o AUTO-FIM ganhou tabela propria. Ela divide os BITS com o LAT mas nao
    # divide mais os VALORES, e um par app<->script que ninguem confere e exatamente o
    # tipo de divergencia que este arquivo existe para pegar. Na linha RAM ela passou
    # despercebida na primeira rodada: tabela nova entrando nos DOIS lados ao mesmo
    # tempo nao tem como ser vista por uma lista de pares escrita a mao.
    ('TAFIM',  'Afim_Ms',         'AUTO-FIM do DELTA STATIC'),
    ('TDELAY', 'Delay_Ms',        'DELAY do MOD'),
]
# 1.0.31: a NOTACAO, alem dos valores. O Daniel pediu milissegundos em tudo, e a razao
# de isso virar verificacao e que a tela do Cronus deixou de ter tabela de texto propria:
# ela imprime o retorno da funcao *_Ms com o Print_Num_Ms, que so sabe escrever "Nms" ou
# "---". Uma entrada em "1.0s" no app passaria a mostrar "1000ms" no aparelho e os dois
# nao se contradiriam em valor nenhum — divergiriam so no que a pessoa LE, que e
# exatamente o tipo de coisa que nenhuma outra verificacao olha.
print('--- notacao das tabelas de TEMPO ---')
for _n in ('TPASSO', 'TLAT', 'TAFIM', 'TAFTER', 'TDELAY', 'THOLD'):
    _t = tab_app(_n)
    if _t is None:
        diz(f'{_n} existe no app', False, 'tabela nao encontrada')
        continue
    _ruins = [x for x in _t if not re.match(r'^\d+ms$', x) and x not in ('---', 'OFF')]
    diz(f'{_n} em milissegundos', not _ruins,
        'fora do padrao: ' + ', '.join(_ruins[:6]) if _ruins else f'{len(_t)} valores')

print('--- tabelas de TEMPO, valor por valor ---')
for nome_app, fn, desc in PARES:
    a = tab_app(nome_app)
    b = tab_script(fn)
    if a is None:
        diz(f'{nome_app} existe no app', False, 'tabela nao encontrada')
        continue
    if b is None:
        diz(f'{fn} existe no script', False, 'funcao nao encontrada')
        continue
    av = [ms(x) for x in a]
    # entradas sem milissegundo (OFF, ---, ATIVO) valem 0 no script
    av = [0 if v is None else v for v in av]
    if len(av) != len(b):
        diz(f'{nome_app} x {fn} ({desc})', False,
            f'app tem {len(av)} valores, script tem {len(b)}')
        continue
    difs = [(i, av[i], b[i]) for i in range(len(av)) if av[i] != b[i]]
    diz(f'{nome_app} x {fn} ({desc})', not difs,
        f'{len(av)} valores iguais' if not difs
        else 'divergem: ' + '; '.join(f'idx {i}: app {x} ms, script {y} ms' for i, x, y in difs))

print('\n--- empacotamento a*R+b: quem tem de caber em R e o B ---')
# Erro que eu cometi na primeira versao deste conferidor: em (tin*20 + tout) o limitado e
# o TOUT, nao o TIN. O TIN so precisa que tin*R + (R-1) caiba no campo de bits.
# (operando A, operando B, radix, bits do campo, o que e)
PACK = [
    (r'm\.tin\*(\d+)\+m\.tout', 'THR', 'THR_OUT', 9, 'THR_IN x THR_OUT'),
    (r'm\.mult\*(\d+)\+m\.dir',  'MULT', 'DIR',     6, 'MULT x DIR'),
]
# quantas opcoes cada operando B oferece na tela
OPC_B = {'THR_OUT': None, 'DIR': 3}
mm = re.search(r"sel\(m\.tout,\['OFF'\]\.concat\(THR\.slice\(1(?:,\s*(\d+))?\)\)", app)
if mm:
    _t = tab_app('THR')
    OPC_B['THR_OUT'] = 1 + ((int(mm.group(1)) if mm.group(1) else len(_t)) - 1)
for pad, nome_a, nome_b, bits, desc in PACK:
    m2 = re.search(pad, app)
    if not m2:
        diz(f'empacotamento {desc}', False, 'padrao nao encontrado no app')
        continue
    R = int(m2.group(1))
    nb = OPC_B.get(nome_b)
    na = len(tab_app(nome_a) or [])
    if nb is None:
        diz(f'{nome_b} ({desc})', False, 'nao contei as opcoes')
        continue
    diz(f'{desc}: {nome_b} com {nb} opcoes num digito base {R}', nb <= R,
        f'indices 0..{nb-1}' if nb <= R else f'o indice {R} transborda para o {nome_a}')
    pior = (na - 1) * R + (R - 1)
    diz(f'{desc}: pior caso {pior} cabe em {bits} bits ({2**bits - 1})', pior < 2**bits,
        f'{nome_a} chega a {na-1}' if pior < 2**bits else 'ESTOURA o campo')

# o THR_OUT e oferecido com um recorte proprio
mm = re.search(r"sel\(m\.tout,\['OFF'\]\.concat\(THR\.slice\(1(,\s*(\d+))?\)\)", app)
if mm:
    fim = int(mm.group(2)) if mm.group(2) else len(tab_app('THR'))
    ofer = 1 + (fim - 1)
    diz(f'THR_OUT oferece {ofer} opcoes (indices 0..{ofer-1})', ofer <= 20,
        'cabe no digito base 20' if ofer <= 20 else f'o indice {ofer-1} transborda')
else:
    diz('o seletor de THR_OUT foi localizado', False, 'padrao nao encontrado')

print('\n--- o editor do OLED oferece o mesmo que o app? ---')
CLAMPS = [
    (r'if\(Wz_Cond_ThrIn > (\d+)\)', 'THR', 'THR_IN'),
    (r'if\(Wz_Cond_ThrOut > (\d+)\)', None, 'THR_OUT'),
    (r'if\(Wz_Fonte_Tipo > (\d+)\)', 'FONTES', 'FONTE'),
]
for pad, nome_app, desc in CLAMPS:
    mm = re.search(pad, g)
    if not mm:
        diz(f'limite do {desc} no OLED', False, 'clamp nao encontrado')
        continue
    teto = int(mm.group(1))
    if nome_app:
        a = tab_app(nome_app)
        diz(f'{desc}: OLED ate {teto}, app ate {len(a)-1}', teto == len(a) - 1,
            'iguais' if teto == len(a) - 1 else 'o OLED e o app oferecem faixas diferentes')
    else:
        diz(f'{desc}: OLED ate {teto}', teto == 19,
            'cabe no digito base 20' if teto == 19 else f'teto {teto} transborda')

print('\n--- os indices de botao e destino batem com o script? ---')
# BOTOES[0] = '---'; 1..16 tem de casar com Set_Btn_Fisico(idx) 0..15
bot = tab_app('BOTOES')
m = re.search(r'function Set_Btn_Fisico\(idx, val\)\s*\{(.*?)\n\}', g, re.S)
if bot and m:
    mapa = {int(a): b for a, b in re.findall(r'if\(idx == (\d+)\)\s*set_val\(PS5_(\w+),', m.group(1))}
    esp = [x.upper() for x in bot[1:]]
    got = [mapa[k] for k in sorted(mapa)][:len(esp)]
    difs = [(i + 1, esp[i], got[i]) for i in range(min(len(esp), len(got))) if esp[i] != got[i]]
    diz(f'BOTOES x Set_Btn_Fisico ({len(esp)} botoes)',
        not difs and len(esp) == len(got),
        'iguais, na mesma ordem' if not difs and len(esp) == len(got)
        else (f'app tem {len(esp)}, script tem {len(got)}' if len(esp) != len(got)
              else 'divergem: ' + '; '.join(f'idx {i}: app {a}, script {b}' for i, a, b in difs)))
else:
    diz('BOTOES x Set_Btn_Fisico', False, 'nao localizei um dos dois lados')

# DESTINOS[0] = '---'; 1..18 -> Acc_00..Acc_17 via Aplicar_Acc
dst = tab_app('DESTINOS')
m = re.search(r'function Aplicar_Acc\(\)\s*\{(.*?)\n\}', g, re.S)
if dst and m:
    ordem = re.findall(r'set_val\(PS5_(\w+),', m.group(1))
    esp = [x.upper() for x in dst[1:]]
    difs = [(i + 1, esp[i], ordem[i]) for i in range(min(len(esp), len(ordem))) if esp[i] != ordem[i]]
    diz(f'DESTINOS x Aplicar_Acc ({len(esp)} destinos)',
        not difs and len(esp) == len(ordem),
        'iguais, na mesma ordem' if not difs and len(esp) == len(ordem)
        else (f'app tem {len(esp)}, script tem {len(ordem)}' if len(esp) != len(ordem)
              else 'divergem: ' + '; '.join(f'idx {i}: app {a}, script {b}' for i, a, b in difs)))
else:
    diz('DESTINOS x Aplicar_Acc', False, 'nao localizei um dos dois lados')

print('\n--- tabelas por FORMULA: comparadas EXECUTANDO os dois lados ---')
# O THOLD tem 63 valores e e gerado por formula no app e no script. Reimplementar a
# formula em Python aqui faria o teste espelhar o que quer conferir. Os dois lados sao
# EXECUTADOS: o app em node, o script compilado em C.
import subprocess
import tempfile


def _formula_app():
    js = ('''const {JSDOM}=require('jsdom');const fs=require('fs');
const w=new JSDOM(fs.readFileSync(process.argv[2],'utf8'),{runScripts:'dangerously',
 url:'https://cdanv.github.io/D-Sig/',beforeParse(x){
  Object.defineProperty(x,'localStorage',{value:{getItem:()=>null,setItem(){},removeItem(){}}});
  x.matchMedia=()=>({matches:false,addListener(){},addEventListener(){}});
  x.navigator.serviceWorker={register:()=>Promise.resolve()};}}).window;
console.log(JSON.stringify(w.THOLD));''')
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False) as f:
        f.write(js)
        p = f.name
    try:
        env = dict(os.environ)
        for base in (AQUI, os.path.join(AQUI, '..', 'teste')):
            nm = os.path.abspath(os.path.join(base, 'node_modules'))
            if os.path.isdir(os.path.join(nm, 'jsdom')):
                env['NODE_PATH'] = nm
                break
        r = subprocess.run(['node', p, APP], capture_output=True, text=True, env=env, timeout=120)
        if r.returncode != 0:
            return None, (r.stderr or '').strip().split('\n')[-1][:70]
        return json.loads(r.stdout.strip()), ''
    finally:
        os.unlink(p)


def _formula_script():
    SIM = None
    for c in ('sim', os.path.join('..', 'sim')):
        p = os.path.abspath(os.path.join(AQUI, c))
        if os.path.isfile(os.path.join(p, 'gpc2c.py')):
            SIM = p
            break
    if not SIM:
        return None, 'simulador nao encontrado'
    d = tempfile.mkdtemp(prefix='dsig_tab_')
    try:
        c = os.path.join(d, 's.c')
        r = subprocess.run([sys.executable, os.path.join(SIM, 'gpc2c.py'), GPC, c],
                           capture_output=True, text=True)
        if r.returncode != 0:
            return None, 'transpilar: ' + (r.stderr or '').strip().split('\n')[-1][:60]
        main = os.path.join(d, 'm.c')
        open(main, 'w').write('''#include "gpcrt.h"
int IV[64],OV[64],PV[64],PT[64],RT=10,PVAR[128];long OPS=0;
int RUMB=0,RUMBF=0,LEDS[4];int SCREEN=0,CLS=0,PRINTS=0;long NGET=0,NSET=0;
int Hphold_Tempo_Ms(int idx);
int main(void){int i;for(i=0;i<=62;i++)printf("%d\\n",Hphold_Tempo_Ms(i));return 0;}
''')
        exe = os.path.join(d, 'x')
        r = subprocess.run(['gcc', '-w', '-O1', f'-I{SIM}', '-o', exe, main, c],
                           capture_output=True, text=True)
        if r.returncode != 0:
            return None, 'gcc: ' + (r.stderr or '').strip().split('\n')[0][:60]
        r = subprocess.run([exe], capture_output=True, text=True)
        return [int(x) for x in r.stdout.split()], ''
    finally:
        import shutil
        shutil.rmtree(d, ignore_errors=True)


_a, _ea = _formula_app()
_b, _eb = _formula_script()
if _a is None or _b is None:
    diz('THOLD x Hphold_Tempo_Ms (tempo do GAMA HOLD)', False, _ea or _eb)
else:
    _am = [ms(x) for x in _a]
    _d = [(i, _am[i], _b[i]) for i in range(min(len(_am), len(_b))) if _am[i] != _b[i]]
    diz('THOLD x Hphold_Tempo_Ms (tempo do GAMA HOLD)',
        not _d and len(_am) == len(_b),
        f'{len(_am)} valores iguais, de {_b[0]} a {_b[-1]} ms' if not _d and len(_am) == len(_b)
        else (f'app tem {len(_am)}, script tem {len(_b)}' if len(_am) != len(_b)
              else 'divergem: ' + '; '.join(f'idx {i}: app {x}, script {y}' for i, x, y in _d[:5])))

print()
print('--- ROTULOS: as mesmas palavras no app e no OLED ---')
# POR QUE ISTO EXISTE. O BUG 1 da auditoria foi um campo do GAMA que existia no app e nao
# tinha tela no aparelho. Esta e a versao mais branda do mesmo problema: o campo existe
# nos dois lados e mostra PALAVRAS DIFERENTES. A pessoa configura "FISICO" no celular e
# procura "FISICO" no OLED, que diz outra coisa. Para uma ferramenta de acessibilidade,
# usada com o controle numa mao e o celular na outra, isso e defeito.
# 1.0.49: PORTADO DA LINHA RAM, onde esta regra existe desde a 1.0.1. Aqui ele nao podia
# entrar antes porque reprovava na hora: o VE dizia FISICO/+DELTA no aparelho e
# FISICO/"FISICO + DELTA" no app. Provado contra sabotagem: devolver qualquer um dos dois
# ao que era, so num dos lados, reprova aqui.
ROTULOS = [
    ('MODOP', ['F1_ATIVO', 'F1_PASSIV'],      'MODO do ALFA (ATIVO/PASSIVO)'),
    ('VEOP',  ['GTL_VE_FIS', 'GTL_VE_DLT'],   'VE do GAMA (FISC/FISC+DLT)'),
    # 1.0.44: os dois campos de MODO. O do BLOK e novo; o dos outros quatro
    # gatilhos era literal solta no app desde a v7 e nunca esteve sob esta regra.
    ('GATMODO',  ['GTL_ALT', 'GTL_FIN'],   'MODO do GAMA (ALTERNA/FINALIZA)'),
    ('BLOKMODO', ['GTL_BLQ', 'GTL_FIN'],   'MODO do BLOK (BLOQUEIO/FINALIZA)'),
]
_cs = dict(re.findall(r'const string\s+(\w+)\s*=\s*"([^"]*)"', g))
for nome_app, nomes_gpc, desc in ROTULOS:
    va = tab_app(nome_app)
    if va is None:
        diz(f'{nome_app} existe no app', False, 'lista nao encontrada')
        continue
    faltam = [n for n in nomes_gpc if n not in _cs]
    if faltam:
        diz(f'{desc}: existe no script', False, 'sem const string: ' + ', '.join(faltam))
        continue
    vg = [_cs[n] for n in nomes_gpc]
    diz(f'{nome_app} x {" + ".join(nomes_gpc)} ({desc})', va == vg,
        f'{va} nos dois' if va == vg else f'app {va}, script {vg}')

print('--- LARGURA: toda string impressa cabe nos 128px do OLED ---')
# A v7i perdeu o "A" do FINALIZA: 8 caracteres a x=75 terminam em 131. O conserto foi mover
# a coluna para x=68, anotado num comentario — que nao compila. O FISC+DLT da 1.0.49 chega
# a 4px dessa mesma borda: 8 caracteres a x=68 terminam em 124, e FISC+DLTA, com um A a
# mais, terminaria em 131 — o mesmo numero que ja custou um rotulo nesta linha.
# Agora o portao mede. 7px por caractere e a largura que a v7i comprovou no aparelho: a 6px
# o FINALIZA a x=75 teria cabido, e ele nao cabia.
LARG_CHAR, OLED_W = 7, 128
_estouros = []
for m in re.finditer(r'print\(\s*(\d+)\s*,\s*[^,]+,\s*0\s*,\s*1\s*,\s*(\w+)\[0\]\s*\)', g):
    x, nome = int(m.group(1)), m.group(2)
    if nome not in _cs:
        continue
    fim = x + len(_cs[nome]) * LARG_CHAR
    if fim > OLED_W:
        _estouros.append(f'{nome} ("{_cs[nome]}", {len(_cs[nome])} chars) a x={x} termina em {fim}')
diz(f'nenhuma string de fonte 1 passa dos {OLED_W}px', not _estouros,
    'todas cabem' if not _estouros else '; '.join(sorted(set(_estouros))[:4]))

print()
print('--- 1.0.51: o teto do nome do MOD e o que a coluna mais estreita do OLED tolera ---')
# O nome do MOD vai para os const string LBL_nn, que o Print_Inst_Label imprime. O teto no
# app (MAXMOD) nao pode ser um numero escolhido: ele e uma CONSEQUENCIA do x em que o
# rotulo e impresso, e o LARGURA de cima nao consegue ve-lo — a regex dele exige x
# literal, e aqui o x e PARAMETRO da funcao. Entao este bloco resolve os x na mao.
#
# O QUE REPROVA, E SAO AS DUAS DIRECOES PERIGOSAS: subir o MAXMOD sem mover a coluna
# (texto fora da tela), e mover a coluna para a direita sem baixar o MAXMOD (o mesmo).
# Um MAXMOD menor que o medido e so conservador, e passa — mas o numero medido e impresso
# ao lado, para que a diferenca nunca seja silenciosa.
_mx = tab_app('MAXMOD')
if _mx is None:
    m = re.search(r'var MAXMOD\s*=\s*(\d+)', app)
    _mx = int(m.group(1)) if m else None
_nm = []
# 1) as chamadas com x literal: a borda e a tela, em 128
for m in re.finditer(r'Print_Inst_Label\(\s*[^,]+,\s*(\d+)\s*,', g):
    _nm.append((int(m.group(1)), OLED_W, 'x=' + m.group(1)))
# 2) a chamada de dentro do Print_Inst_Row, cujo x vem de quem chama. Ali o limite nao e a
# tela: e o indicador de estado impresso DEPOIS, na mesma linha (x=100 nas duas linhas).
_row = re.search(r'function Print_Inst_Row\(idx, x, y\)\s*\{(.*?)\n\}', g, re.S)
if not _row:
    diz('o Print_Inst_Row existe', False, 'nao achei a funcao')
elif 'Print_Inst_Label(idx + 1, x, y)' not in _row.group(1):
    diz('o Print_Inst_Row imprime o rotulo', False, 'a chamada mudou de forma')
else:
    _ind = [int(v) for v in re.findall(r'print\(\s*(\d+)\s*,\s*y\s*,', _row.group(1))]
    _lim = min(_ind) if _ind else OLED_W
    _xs = set()
    for c in re.finditer(r'Print_Inst_Row\(\s*[^,]+,\s*(\w+)\s*,', g):
        v = c.group(1)
        if v.isdigit(): _xs.add(int(v))
        else:
            d = re.search(r'define\s+%s\s*=\s*(\d+)' % re.escape(v), g)
            if d: _xs.add(int(d.group(1)))
    for x in sorted(_xs):
        _nm.append((x, _lim, 'x=%d (lista, ate o indicador em %d)' % (x, _lim)))
_cab = []
if _mx is None:
    diz('o app declara o teto do nome (MAXMOD)', False, 'nao achei o MAXMOD no app')
elif not _nm:
    diz('o script imprime o rotulo do MOD', False, 'nenhuma chamada de Print_Inst_Label')
else:
    _teto = min((lim - x) // LARG_CHAR for x, lim, _ in _nm)
    _pior = [d for x, lim, d in _nm if (lim - x) // LARG_CHAR == _teto]
    diz('MAXMOD (%d) cabe no pior x do OLED' % _mx, _mx <= _teto,
        'a coluna mais estreita tolera %d (%s)' % (_teto, _pior[0]) if _mx <= _teto
        else 'o app deixa %d, e em %s so cabem %d' % (_mx, _pior[0], _teto))
    # e o app tem de CORTAR nesse teto, nao so declara-lo
    diz('o app corta o nome no MAXMOD',
        bool(re.search(r'function limpaMod\(t\)\{return asciiOled\(t\)\.slice\(0,MAXMOD\)', app)),
        'limpaMod = asciiOled + slice(0,MAXMOD)')

print()

print()
print('--- 1.0.43: o menu de configuracao suprime TUDO, nao 14 das 24 entradas ---')
# A REGRA DOS DOIS MENUS, do Daniel: o de STATUS congela os MODs e deixa o controle
# normal; o de CONFIGURACAO suprime TUDO. O segundo zerava so os catorze botoes de
# navegacao, e os eixos, o touchpad, o TOUCH, o SHARE e o PS chegavam ao jogo.
# POR QUE ISTO TEM PORTAO: sao onze linhas identicas de set_val numa funcao de vinte e
# cinco. Apagar uma passa por acidente de edicao, e o efeito e invisivel em teste de MOD
# nenhum — a supressao nao produz saida, ela TIRA.
_TUDO = ['TRIANGLE', 'CIRCLE', 'SQUARE', 'CROSS', 'L1', 'L2', 'L3', 'R1', 'R2', 'R3',
         'UP', 'DOWN', 'LEFT', 'RIGHT',
         'LX', 'LY', 'RX', 'RY',
         'FINGER1', 'FINGER2', 'FINGER1X', 'FINGER1Y',
         'TOUCH', 'SHARE', 'PS']
_mb = re.search(r'function Menu_Din_Bloqueia\(\)\s*\{(.*?)\n\}', g, re.S)
_blo = []
if not _mb:
    _blo.append('nao achei a funcao Menu_Din_Bloqueia')
else:
    corpo = _mb.group(1)
    faltam = [n for n in _TUDO if ('set_val(PS5_%s,' % n) not in corpo]
    if faltam:
        _blo.append('nao suprime: ' + ', '.join(faltam))
    # e o menu de STATUS tem de continuar NAO suprimindo nada: a regra e dos DOIS
    if re.search(r'function Menu_Nivel\(\)\s*\{(.*?)\n\}', g, re.S) and \
       re.search(r'set_val\(PS5_\w+,\s*0\)',
                 re.search(r'function Menu_Nivel\(\)\s*\{(.*?)\n\}', g, re.S).group(1)):
        _blo.append('o menu de STATUS passou a suprimir entrada: a regra e que ele so '
                    'congela os MODs')
diz('o menu de configuracao suprime as %d entradas, e o de status nenhuma' % len(_TUDO),
    not _blo, 'as %d zeradas no Menu_Din_Bloqueia' % len(_TUDO) if not _blo
    else '; '.join(_blo))

print('--- 1.0.37: o THR_IN nunca e oferecido em 0, nem no app nem no aparelho ---')
# Com limiar zero a zona da fonte fica ativa desde o boot, o Religa_Fonte so religa as
# respostas na BORDA de entrada na zona, e sem borda elas nunca voltam: o MOD cala. O app
# oferecia o valor e escrevia "sem condicao"; o aparelho entendia "nunca responde". O valor
# continua existindo no REGISTRO (o campo e de 0 a 20) — o que sai e a oferta.
_t0 = []
# 1) os dois <select> do THR_IN passam o 4o argumento do sel(), o menor indice oferecido
# o literal, e nao uma regex: a chamada carrega uma funcao anonima com parenteses
# dentro, e um [^)]* nao atravessa isso — foi o erro da primeira versao deste teste
_com = app.count('sel(m.tin,THR,function(v){m.tin=v;up()},1)')
_tot = len(re.findall(r'sel\(m\.tin\s*,\s*THR', app))
if _tot != 2:
    _t0.append(f'esperava 2 selects de THR_IN no app, achei {_tot}')
elif _com != 2:
    _t0.append(f'{_tot - _com} select de THR_IN ainda oferece o indice 0')
# 2) o sel() sabe esconder opcoes (o 4o parametro existe)
if not re.search(r'function sel\(v,arr,cb,min\)', app):
    _t0.append('o sel() do app nao tem o parametro do menor indice')
# 3) a normalizacao conserta um JSON antigo gravado com 0
if not re.search(r'if\(mm\.tin<1\)mm\.tin=1', app):
    _t0.append('a normalizacao do app nao conserta tin=0')
# 4) o menu do aparelho trava em 1, nao em 0
if not re.search(r'Wz_Cond_ThrIn--;\s*if\(Wz_Cond_ThrIn < 1\) Wz_Cond_ThrIn = 1;', g):
    _t0.append('o menu do aparelho ainda deixa o THR_IN descer a 0')
# 5) e um MOD gravado com 0 se conserta ao entrar no wizard
if not re.search(r'Wz_Cond_ThrIn\s*=\s*Get_Cond_ThrIn\(num\);\s*\n\s*if\(Wz_Cond_ThrIn < 1\)', g):
    _t0.append('o wizard do aparelho carrega THR_IN=0 sem consertar')
# 6) e a frase que prometia "a qualquer forca (THR_IN em 0)" saiu do app
# a FRASE do usuario, com acento — "THR_IN em 0" cru tambem casa com o comentario que
# registra a remocao, e o teste passaria a reprovar a propria explicacao dele
if 'qualquer força' in app:
    _t0.append('o app ainda descreve o THR_IN em 0')
diz('o THR_IN vai de 5 a 100, no app e no aparelho', not _t0,
    'app e menu travados em 1; JSON antigo e MOD gravado se consertam'
    if not _t0 else '; '.join(_t0))

# ---- 1.0.42: o app continua perguntando se ha versao nova ------------------------------
# Esta e uma conferencia ESTATICA de proposito: jsdom nao tem service worker, e a unica
# forma de medir o comportamento de verdade seria um navegador com dois deploys. O que se
# protege aqui e o que custou o defeito: a checagem existia SO na carga, e um app instalado
# que fica dias aberto nunca mais perguntava. Se alguem apagar um destes tres pedacos, o
# portao fecha em vez de a funcao desaparecer em silencio.
_t1 = []
if 'function reverVersao()' not in app:
    _t1.append('o app nao tem mais a funcao que repergunta a versao')
if "document.addEventListener('visibilitychange',function(){\n        if(!document.hidden)reverVersao()})" not in app:
    _t1.append('o app nao repergunta a versao ao voltar para o primeiro plano')
if 'setInterval(reverVersao,3600000)' not in app:
    _t1.append('o app nao repergunta a versao de hora em hora')
if 'mostrarAviso()' not in app:
    _t1.append('o app nao avisa quando ha versao nova')
diz('o app pergunta por versao nova tambem depois da carga', not _t1,
    'ao voltar ao primeiro plano e de hora em hora, com aviso'
    if not _t1 else '; '.join(_t1))

print()
if falhas:
    print(f'  => {len(falhas)} divergencia(s): ' + '; '.join(falhas))
    sys.exit(1)
print('  => todas as tabelas batem entre o app e o script')
