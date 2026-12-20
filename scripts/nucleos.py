#!/usr/bin/env python3
"""Procura erro de conta no processador com o y-cruncher, com corte em 94 C.

Uso: python3 nucleos.py PASTA_DO_Y-CRUNCHER [todos|nucleos|semturbo] [segundos]
  todos     todos os nucleos juntos, 3 vezes (padrao; sem root)
  nucleos   um nucleo por vez (usa sudo so para isolar o nucleo)
  semturbo  todos juntos com o turbo desligado (usa sudo; o turbo volta no fim)
Nos modos com sudo, rode "sudo -v" antes.
"""
import glob, os, re, signal, subprocess, sys, tempfile, time

BOOST = '/sys/devices/system/cpu/cpufreq/boost'
signal.signal(signal.SIGTERM, lambda *_: sys.exit(1))   # garante a volta do turbo
if len(sys.argv) not in (2, 3, 4):
    sys.exit(__doc__)
pasta = os.path.abspath(sys.argv[1])
yc = os.path.join(pasta, 'y-cruncher')
modo = sys.argv[2] if len(sys.argv) > 2 else 'todos'
seg = int(sys.argv[3]) if len(sys.argv) > 3 else 45
if not os.path.isfile(yc) or modo not in ('todos', 'nucleos', 'semturbo'):
    sys.exit(__doc__)
temp = None
for h in glob.glob('/sys/class/hwmon/hwmon*'):
    with open(h + '/name') as a:
        if a.read().strip() == 'k10temp':
            temp = h + '/temp1_input'
if not temp:
    sys.exit('Sensor k10temp nao encontrado; sem ele nao ha corte seguro.')

def ler(p):
    with open(p) as a:
        return a.read().strip()

def roda(nome, cpus=None):
    cmd, un = [yc, 'stress', '-M:512M', '-D:10', f'-TL:{seg}', 'SFTv4', 'SNT'], f'teste-nucleo-{os.getpid()}'
    if cpus:   # o y-cruncher ignora taskset; so o cpuset do systemd segura
        cmd = ['sudo', '-n', 'systemd-run', '--quiet', '--pipe', '--wait', '--collect', '--unit=' + un,
               f'--uid={os.getuid()}', f'--gid={os.getgid()}', '-p', 'AllowedCPUs=' + cpus,
               '-p', f'RuntimeMaxSec={seg + 30}', '-p', 'WorkingDirectory=' + pasta] + cmd
    maximo, corte, inicio = 0, '', time.time()
    with tempfile.TemporaryFile('w+', errors='ignore') as saida:
        p = subprocess.Popen(cmd, cwd=pasta, stdin=subprocess.DEVNULL, stdout=saida, stderr=subprocess.STDOUT, start_new_session=not cpus)
        def para():
            if cpus:
                subprocess.run(['sudo', '-n', 'systemctl', 'stop', un], stderr=subprocess.DEVNULL)
            elif p.poll() is None:
                os.killpg(p.pid, signal.SIGTERM)
        try:
            while p.poll() is None:
                c = int(ler(temp)) / 1000
                maximo = max(maximo, c)
                if c >= 94 or time.time() - inicio > seg + 30:
                    corte = 'temperatura' if c >= 94 else 'tempo'
                    para()
                    p.wait()
                time.sleep(.5)
        finally:
            para()
        saida.seek(0)
        s = re.sub(r'\x1b\[[0-9;]*m', '', saida.read())
    if 'AlgorithmFailedException' in s or 'Stress test failed' in s:
        r = 'ERRO DE CONTA'
    elif corte:
        r = 'cortado por ' + corte
    else:
        r = 'passou' if ': Passed' in s else 'sem resultado (rodou "sudo -v"?)'
    print(f'{nome:12} {r:26} max {maximo:.0f} C', flush=True)
    time.sleep(10)

if modo == 'nucleos':
    grupos = {ler(f) for f in glob.glob('/sys/devices/system/cpu/cpu[0-9]*/topology/thread_siblings_list')}
    for g in sorted(grupos, key=lambda x: int(re.match(r'\d+', x)[0])):
        roda('nucleo ' + g, g)
elif modo == 'todos':
    for n in (1, 2, 3):
        roda(f'todos {n}')
else:
    antes = ler(BOOST)
    try:
        subprocess.run(['sudo', '-n', 'tee', BOOST], input=b'0', stdout=subprocess.DEVNULL, check=True)
        for n in (1, 2, 3):
            roda(f'sem turbo {n}')
    finally:
        subprocess.run(['sudo', '-n', 'tee', BOOST], input=antes.encode(), stdout=subprocess.DEVNULL)
        print('Turbo agora:', 'ligado' if ler(BOOST) == '1' else 'desligado')
