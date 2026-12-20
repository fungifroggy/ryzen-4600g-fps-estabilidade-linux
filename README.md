# PC com FPS baixo e a placa sobrando? Veja o que achei

![Linux](https://img.shields.io/badge/Linux-Kali-blue) ![CPU](https://img.shields.io/badge/CPU-Ryzen%205%204600G-red) ![GPU](https://img.shields.io/badge/GPU-RX%206650%20XT-red) ![Estado](https://img.shields.io/badge/estado-em%20investiga%C3%A7%C3%A3o-yellow)

O Red Dead Redemption 2 fazia **37 FPS** com a placa de vídeo em só **74%** de uso. Este é o diagnóstico, com os scripts para você repetir no seu PC.

| | O que achei | Situação |
|:-:|---|---|
| 🔴 | O processador **erra contas** com todos os núcleos em turbo | confirmado, causa em aberto |
| 🟡 | O Linux usa um **relógio lento** (HPET), que pode derrubar o FPS | falta comparar antes e depois |
| 🟡 | O processador vai a **94 °C em 7 segundos** no teste pesado | confirmado |
| 🟢 | RAM, memória de vídeo e placa em 3D | passaram em testes curtos |

## Verifique o seu PC em 10 segundos

Só lê informações: não muda nada e não pede senha.

```bash
git clone https://github.com/fungifroggy/ryzen-4600g-fps-estabilidade-linux
cd ryzen-4600g-fps-estabilidade-linux
./scripts/verificar.sh
```

Se aparecer `hpet` no relógio, você pode ter o mesmo problema. O certo é `tsc`.

## Os outros testes

> [!WARNING]
> Teste de estresse pode derrubar um PC instável. Salve tudo antes. Os scripts param sozinhos se esquentar demais, mas use por sua conta e risco.

| Para quê | Comando |
|---|---|
| Resumir o FPS de um registro do MangoHud | `python3 scripts/fps.py registro.csv` |
| Testar processador, RAM ou placa AMD | `python3 scripts/estresse.py cpu` (ou `ram`, `placa`) |
| Procurar erro de conta no processador | `python3 scripts/nucleos.py PASTA_DO_Y-CRUNCHER` |

Programas usados: `sudo apt install stress-ng stressapptest glmark2-x11`. O [y-cruncher](https://github.com/Mysticial/y-cruncher/releases) e o [memtest_vulkan](https://github.com/GpuZelenograd/memtest_vulkan/releases) vêm das páginas oficiais; confira o SHA-256. Só os modos `nucleos` e `semturbo` do `nucleos.py` usam sudo.

<details>
<summary><b>O PC testado</b></summary>

| Peça | Detalhe |
|---|---|
| Processador | Ryzen 5 4600G, 6 núcleos e 12 threads, 8 MB de cache L3 |
| Placa de vídeo | RX 6650 XT 8 GB, limite de 150 W |
| RAM | 2x 8 GB DDR4 a 2400 MT/s |
| Placa-mãe | A520MH 3.0, BIOS 5.17 |
| Sistema | Kali Linux, kernel 7.2.15, Mesa 26.3.2 |

</details>

## FPS no RDR2

Sessão de 1h31 em 3440x1440, Vulkan, FSR 4 em Quality, gravada com MangoHud.

| Medida | Resultado |
|---|---|
| FPS médio | 37,5 |
| 1% piores | 23,3 |
| 0,1% piores | 19,0 |
| Tempo abaixo de 30 FPS | 17% |
| Tempo abaixo de 40 FPS | 70% |
| Uso médio da placa | 74% |
| Uso médio do processador | 53% |
| Máximos | placa 64 °C, processador 71 °C |

```mermaid
%%{init: {"themeVariables": {"xyChart": {"plotColorPalette": "#d1242f"}}}}%%
xychart-beta
    title "FPS médio a cada 5 minutos"
    x-axis "Minuto" [0, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85]
    y-axis "FPS" 0 --> 60
    line [42.8, 39.0, 41.4, 45.8, 38.0, 35.1, 37.3, 34.6, 35.9, 37.5, 32.3, 35.6, 35.0, 34.7, 35.2, 39.2, 36.6, 38.4]
```

Três pausas de uns 8 segundos ficaram fora da conta. O registro gravou valores absurdos nelas, e isso derrubava a média para 1,4 FPS.

## Testes de estresse

| Teste | Ferramenta | Resultado | Máximo |
|---|---|---|---|
| Processador, 3 min | stress-ng | passou | 86 °C |
| RAM, 7,5 GB, 3 min | stressapptest | 0 erros | – |
| Placa em 3D, 3 min | glmark2 | terminou sem travar | 145 W, 79 °C |
| Memória de vídeo, 6 min | memtest_vulkan | 0 erros | – |
| **Todos os núcleos, com turbo (cerca de 4,2 GHz)** | y-cruncher | **7 erros e 3 cortes por calor em 10 rodadas** | 94 °C |
| Cada núcleo sozinho, com turbo | y-cruncher | os 6 passaram | 70 °C |
| Todos os núcleos, sem turbo (3,67 GHz) | y-cruncher | 3 de 3 passaram | 70 °C |

O stress-ng não pegou o problema; o y-cruncher pegou em segundos.

Como todos os núcleos passam sozinhos e alguns erros vieram antes de o calor acumular, a suspeita é tensão caindo quando tudo puxa energia junto. Configuração da BIOS, placa-mãe, fonte e o próprio processador continuam possíveis.

## O relógio lento

- Nas duas vezes em que o PC ligou depois de uma queda com `data fabric sync flood`, o kernel marcou o TSC como instável e passou para o HPET. Nas três vezes anteriores, ficou em TSC.
- Cada leitura do relógio leva 1209 ns em HPET. Os jogos fazem isso o tempo todo.

## O que não se sabe

- Se o HPET é mesmo a causa do FPS baixo neste PC.
- Se a instabilidade do processador causa as quedas. A última queda foi na madrugada do mesmo dia; durante os testes o PC não caiu.
- Se a fonte aguenta processador e placa juntos: esse teste não foi feito.
- O `clpeak` rodou no processador, então o cálculo na placa também não foi testado.

## Próximos passos, um por vez

1. Desligar da tomada por 30 segundos, ligar e ver se o TSC voltou.
2. Jogar no mesmo lugar, com os mesmos gráficos, e comparar o FPS.
3. Carregar os padrões da BIOS, conferir o PBO e repetir o teste com turbo.
4. Limpar o cooler e trocar a pasta térmica.
5. Testar outra fonte.

## Pesquisa que ajudou

- [PC-Check](https://github.com/masterdaweb/pc-check): por que usar ferramentas que conferem as contas e alternar a carga.
- [Teste de VRAM numa RX 6650 XT](https://github.com/T-X/linux-amdgpu-radeon-vram-swapping-test): números para comparar. Lá, 244 GB/s de escrita; aqui, 237.
- [PR 1010 do GE-Proton](https://github.com/GloriousEggroll/proton-ge-custom/pull/1010): explica por que o HPET é lento em jogos no Proton.
- [Fórum da NVIDIA](https://forums.developer.nvidia.com/t/hpet-and-nvidia-on-linux/285470): relatos de FPS muito menor com HPET.

## Pastas

- `scripts/`: os testes. São versões simplificadas das usadas no relatório, conferidas em rodadas curtas.
- `resultados/`: sensores segundo a segundo e resumo por núcleo.

Veja também: [FSR 4 no RDR2 em Vulkan, no Linux](https://github.com/fungifroggy/rdr2-fsr4-vulkan-linux).

<sub>Relatório de 2026-12-20, feito com a ajuda do Claude Code.</sub>
