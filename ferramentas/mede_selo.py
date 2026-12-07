# mede_selo.py — a cena da secao 8 do MANUAL.md, e SO a linha antiga a tem:
# QUANDO o app sobrescreve o que foi ajustado no aparelho?
#
# A linha RAM nao tem este banco porque nao tem o que medir: ela nao grava nada. A medida
# equivalente dela e uma contagem — zero get_pvar e zero set_pvar no script —, e ela esta
# no portao, nao aqui.
#
# O instrumento e sim/selo.c, e o desligamento e de verdade: TRES processos, com a EEPROM
# atravessando em arquivo. Ver o cabecalho do .c para o que se observa e por que.
#
# uso: python3 ferramentas/mede_selo.py
import os, subprocess, sys, tempfile
AQUI = os.path.dirname(os.path.abspath(__file__))
SIM  = os.path.join(AQUI, 'sim')
GPC  = os.path.join(AQUI, '..', 'D-Sig.gpc')

tmp = tempfile.mkdtemp(prefix='selo-')
c   = os.path.join(tmp, 'script.c')
exe = os.path.join(tmp, 'selo')
eep = os.path.join(tmp, 'eeprom.bin')

def roda(args, **kw):
    r = subprocess.run(args, capture_output=True, text=True, **kw)
    if r.returncode:
        raise SystemExit('%s:\n%s' % (args[0], (r.stderr or r.stdout)[-600:]))
    return r.stdout

roda([sys.executable, os.path.join(SIM, 'gpc2c.py'), GPC, c])
roda(['gcc', '-w', '-Werror=implicit-function-declaration', '-O1', '-I' + SIM,
      '-o', exe, os.path.join(SIM, 'selo.c'), c])

print('=== O SELO e o arbitro: o reboot NAO perde, o selo NOVO sobrescreve ===')
for fase in ('A', 'B', 'C'):
    sys.stdout.write(roda([exe, fase, eep]))

print("""
LEITURA: o historico do aparelho (a permutacao) sobrevive ao religar com o MESMO selo e e
DESFEITO pelo selo NOVO — e o Perm_Identidade() do ramo "o app e autoridade" no init. Entao
nao e o reboot que faz o app ganhar: e a MUDANCA DO SELO, que so acontece quando a
biblioteca do app muda e um script novo e gerado.""")
