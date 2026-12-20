#!/bin/bash
# Verificacao rapida: so le, nao muda nada e nao precisa de root.
c=$(cat /sys/devices/system/clocksource/clocksource0/current_clocksource)
echo "Processador: $(grep -m1 'model name' /proc/cpuinfo | cut -d: -f2 | xargs)"
echo "Kernel:      $(uname -r)"
if [ "$c" = tsc ]; then echo "Relogio:     tsc (rapido, certo)"; else echo "Relogio:     $c (LENTO: pode derrubar o FPS; o certo e tsc)"; fi
b=/sys/devices/system/cpu/cpufreq/boost
[ -r $b ] && { [ "$(cat $b)" = 1 ] && echo "Turbo:       ligado" || echo "Turbo:       desligado"; }
for h in /sys/class/hwmon/hwmon*; do case "$(cat $h/name)" in
  k10temp|coretemp) echo "Temperatura: processador $(( $(cat $h/temp1_input) / 1000 )) C";;
  amdgpu) echo "Temperatura: placa $(( $(cat $h/temp1_input) / 1000 )) C";; esac; done
awk '/MemTotal/{t=$2}/MemAvailable/{a=$2}/SwapTotal/{s=$2}/SwapFree/{f=$2}END{printf "RAM:         %.1f GB livres de %.1f GB; swap em uso %.1f GB\n",a/1048576,t/1048576,(s-f)/1048576}' /proc/meminfo
