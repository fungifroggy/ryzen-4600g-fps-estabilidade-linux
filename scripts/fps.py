#!/usr/bin/env python3
"""Resume um registro .csv do MangoHud, sem contar pausas. Uso: python3 fps.py registro.csv"""
import csv, sys

if len(sys.argv) != 2:
    sys.exit(__doc__)
linhas, colunas = [], None
with open(sys.argv[1], errors='ignore') as arq:
    for r in csv.reader(arq):
        if r and r[0] == 'fps':
            colunas = r
        elif colunas and len(r) == len(colunas):
            try:
                linhas.append([float(x) for x in r])
            except ValueError:
                pass
if not linhas:
    sys.exit('Nenhum quadro encontrado: este arquivo e do MangoHud?')
i = {n: k for k, n in enumerate(colunas)}
# quadro de mais de 1 s e pausa ou carregamento, nao jogo
bons = [l for l in linhas if l[i['frametime']] < 1000]
if not bons:
    sys.exit('So ha pausas neste registro.')
ft = sorted((l[i['frametime']] for l in bons), reverse=True)
total = sum(ft)

def piores(p):
    k = max(1, int(len(ft) * p))
    return 1000 * k / sum(ft[:k])

print(f'Tempo de jogo:  {total / 60000:.1f} min ({len(linhas) - len(bons)} pausas fora da conta)')
print(f'FPS medio:      {1000 * len(ft) / total:.1f}')
print(f'1% piores:      {piores(.01):.1f}')
print(f'0,1% piores:    {piores(.001):.1f}')
for lim in (30, 40, 60):
    print(f'Abaixo de {lim}:   {100 * sum(x for x in ft if x > 1000 / lim) / total:.0f}% do tempo')
for nome, texto in (('gpu_load', 'Uso da placa'), ('cpu_load', 'Uso da CPU')):
    if nome in i:
        print(f'{texto + ":":15} {sum(l[i[nome]] for l in bons) / len(bons):.0f}%')
