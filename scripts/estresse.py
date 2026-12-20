#!/usr/bin/env python3
"""Testa processador, RAM ou placa AMD, com corte por temperatura. Nao precisa de root.

Uso: python3 estresse.py cpu|ram|placa [segundos]     (padrao: 180 s)
Precisa de: stress-ng (cpu), stressapptest (ram), glmark2 (placa)
"""
import glob, os, shutil, signal, subprocess, sys, time

def ler(p):
    try:
        with open(p) as a:
            return int(a.read())
    except (OSError, ValueError):
        return 0

def sensor(nome):
    for h in glob.glob('/sys/class/hwmon/hwmon*'):
        with open(h + '/name') as a:
            if a.read().strip() == nome:
                return h
    return None

if len(sys.argv) not in (2, 3) or sys.argv[1] not in ('cpu', 'ram', 'placa'):
    sys.exit(__doc__)
alvo = sys.argv[1]
seg = int(sys.argv[2]) if len(sys.argv) == 3 else 180
with open('/proc/meminfo') as a:
    livre = next(int(l.split()[1]) // 1024 for l in a if l.startswith('MemAvailable'))
cmd = {
    'cpu': ['stress-ng', '--cpu', '0', '--cpu-method', 'matrixprod', '--verify', '-t', str(seg)],
    'ram': ['stressapptest', '-M', str(livre * 6 // 10), '-s', str(seg), '-W'],
    'placa': ['glmark2', '--off-screen', '-s', '2560x1440', '-b', f'terrain:duration={seg}'],
}[alvo]
if not shutil.which(cmd[0]):
    sys.exit(f'Falta instalar: {cmd[0]}')
cpu, gpu = sensor('k10temp'), sensor('amdgpu')
if not cpu or (alvo == 'placa' and not gpu):
    sys.exit('Sensor de temperatura nao encontrado; sem ele nao ha corte seguro.')

p = subprocess.Popen(cmd, start_new_session=True)
inicio, mc, mg, mw, corte = time.time(), 0, 0, 0, ''
try:
    while p.poll() is None:
        c = ler(cpu + '/temp1_input') / 1000
        g = ler(gpu + '/temp2_input') / 1000 if gpu else 0
        w = ler(gpu + '/power1_average') / 1e6 if gpu else 0
        mc, mg, mw = max(mc, c), max(mg, g), max(mw, w)
        if c >= 92 or g >= 102:
            corte = 'temperatura'
        elif time.time() - inicio > seg + 60:
            corte = 'tempo'
        if corte:
            break
        time.sleep(1)
finally:
    if p.poll() is None:
        os.killpg(p.pid, signal.SIGTERM)
        p.wait()
print(f'\nMaximos: processador {mc:.0f} C, placa {mg:.0f} C, {mw:.0f} W')
print(f'Resultado: CORTADO por {corte}' if corte else 'Resultado: ' + ('passou' if p.returncode == 0 else f'FALHOU (codigo {p.returncode})'))
