<div align="center">

<img src="resources/icon.png" width="88" alt="Open-NOTAM">

# Open-NOTAM

**NOTAMs reais, na pista, no Microsoft Flight Simulator 2020.**<br>
Uma pista fechada deixa de ser só uma linha no briefing. Gratuito e de código aberto.

[![Testes](https://github.com/Bernardo-vignatti/open-notam/actions/workflows/tests.yml/badge.svg)](https://github.com/Bernardo-vignatti/open-notam/actions/workflows/tests.yml)
[![Licença: MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-F5B81F)](LICENSE)
![Windows](https://img.shields.io/badge/PC-Windows%2010%2F11-24272C)
![MSFS](https://img.shields.io/badge/sim-MSFS%202020-24272C)
![Electron](https://img.shields.io/badge/Electron-45-47848f?logo=electron&logoColor=white)

[Read in English](README.md) · [Plano do projeto](docs/PLANO.md)

<p align="center">
  <img src="docs/airport.png" width="760" alt="Janela do app com as duas pistas e as taxiways de Guarulhos, lidas do simulador">
</p>

</div>

> [!IMPORTANT]
> **Em começo de desenvolvimento.** Ainda não há nada para baixar. Hoje o app conecta ao simulador e lê o layout de um aeroporto. Ele ainda não lê nem coloca NOTAMs.

## Por que existe

O briefing diz que a 10R/28L está fechada para obras. No simulador, a pista está vazia e parece aberta. O Open-NOTAM vai ler os NOTAMs reais do aeroporto e colocar na sua frente o que eles dizem: o X iluminado, as barreiras, as máquinas trabalhando.

## Situação

| | |
|---|---|
| ✅ **Conexão com o simulador** | Encontra o MSFS, lê pistas e taxiways, coloca e remove objetos. Testado com um simulador falso, ainda não no MSFS. |
| ✅ **Produção dos modelos** | Do texto ao glTF do MSFS 2020, com o exportador da Asobo. Por enquanto, um protótipo. |
| 🔜 **NOTAMs reais** | Primeiro o Brasil, pelo AISWEB do DECEA com a sua chave gratuita. Texto colado para o resto do mundo. |
| 🔜 **Modelos 3D detalhados** | X iluminado, barreira, cone, cerca, guindaste, escavadeira, rolo e caminhão. |
| 🔜 **Fácil de usar** | Liga e desliga por tipo de objeto, densidade, português e inglês. |

## Como funciona

```
NOTAMs ──> leitor ──> planejador ──> SimConnect ──> objetos no MSFS
                          ▲
        layout do aeroporto, lido do simulador
```

O layout vem do cenário que você tem carregado, então os objetos seguem as pistas que você vê.

## Desenvolvimento

Precisa do Node.js 22.12 ou mais novo. Não precisa do simulador.

```powershell
npm install
npm run sim        # MSFS falso na porta 5010
npm run dev        # abre o app; use OPEN_NOTAM_SIM=5010 para ligar no MSFS falso
npm test           # protocolo do SimConnect, layout, geometria e traduções
npm run test:e2e   # usa o app inteiro (precisa do Playwright)
npm run dist       # instalador em dist\
npm run models     # modelos 3D, veja models/README.md
```

A conexão com o simulador fica em `src/main/msfs/`, o simulador falso em `src/sim/`, o que os dois lados usam em `src/shared/` e a interface React em `src/renderer/`. Os textos são escritos em inglês no código e traduzidos em `src/shared/pt.ts`.

## Limitações conhecidas

- A pista fechada vai estar fechada só para os seus olhos. O ATC e o tráfego do simulador vão continuar usando.
- Só MSFS 2020, no Windows.

## Créditos

- [node-simconnect](https://github.com/EvenAR/node-simconnect) (LGPL-3.0).
- [Sculta](https://github.com/wrong-nebula/sculta) (MIT), [Blender](https://www.blender.org) e o [exportador da Asobo](https://github.com/AsoboStudio/glTF-Blender-IO-MSFS) (Apache-2.0) para os modelos 3D.
- [OurAirports](https://ourairports.com/data/) pelas pistas dos testes (domínio público).
- Fonte [B612](https://b612-font.com/), criada pela Airbus para telas de cockpit (OFL).
- Lista completa em [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## Aviso

Só para simulação. Nunca use em voo real. O Open-NOTAM é um projeto independente, sem vínculo com Microsoft, Asobo Studio, DECEA ou FAA.

## Licença

Código sob [MIT](LICENSE), modelos 3D sob [CC BY 4.0](models/LICENSE.md). © 2026 Bernardo Vignatti
