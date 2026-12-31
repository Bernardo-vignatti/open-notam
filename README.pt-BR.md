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
  <img src="docs/airport.png" width="760" alt="Janela do app com uma pista fechada num aeroporto de exemplo: um X em cada ponta, barreiras nas taxiways e o aviso ao lado">
</p>

</div>

> [!IMPORTANT]
> **Em começo de desenvolvimento.** Ainda não há nada para baixar. Ele vai ser um add-on: uma pasta na Community e um painel na barra do jogo, sem programa para abrir. Hoje um app de desenvolvimento lê NOTAMs e coloca pistas e taxiways fechadas num simulador falso, com os modelos 3D já feitos mas ainda fora do jogo. Ainda não foi testado no MSFS.

## Por que existe

O briefing diz que a 10R/28L está fechada para obras. No simulador, a pista está vazia e parece aberta. O Open-NOTAM vai ler os NOTAMs reais do aeroporto e colocar na sua frente o que eles dizem: o X iluminado, as barreiras, as máquinas trabalhando.

## Inspirado no NOTAMO

A ideia vem do **[NOTAMO](https://notamo.flyingart.dev), da Flying Art**, que mostrou NOTAMs reais como objetos 3D no simulador antes deste projeto. Todo o crédito pela ideia é deles.

O Open-NOTAM **não é uma cópia, nem uma versão, nem um substituto** dele. É um projeto independente, de escopo bem menor, gratuito e de código aberto, para o MSFS 2020. O código, os modelos e as texturas daqui foram feitos do zero. Nada foi tirado do NOTAMO, e ninguém abriu os arquivos dele para ver como funciona. Se você quer o produto completo, vá no deles.

## Situação

| | |
|---|---|
| ✅ **Conexão com o simulador** | Encontra o MSFS, lê pistas e taxiways, coloca e remove objetos. Testado com um simulador falso, ainda não no MSFS. |
| ✅ **Produção dos modelos** | Do texto ao glTF do MSFS 2020, com o exportador da Asobo. |
| ✅ **Pistas e taxiways fechadas** | Pelo texto do aviso, em português ou inglês, no horário dele. Inteiras ou só um trecho. |
| ✅ **Fechamentos sem obra** | Cones, tambores ou barreiras, conforme a duração, em taxiways, posições e pátios fechados. Cones e a caminhonete de operações em volta de algo no caminho, como um buraco ou uma aeronave parada, quando o aviso diz onde. |
| ✅ **Obras e guindastes** | Máquinas, cones e trabalhadores no trecho fechado para obras, longe do que está em uso. O guindaste fica na coordenada do aviso. |
| ✅ **Modelos 3D** | X iluminado, barreira, cone, cerca, escavadeira, rolo, caminhão, guindaste, torre de iluminação, caminhonete e trabalhadores. Também há um tambor e um buraco, e uma van, uma pá carregadeira, nove itens de canteiro e cinco defeitos no piso que ainda não entram em cena. Ainda não vistos no MSFS. |
| ✅ **NOTAMs colados** | De qualquer país, no formato da OACI. |
| 🧪 **Seu plano do SimBrief** | Digite seu nome de usuário, sem chave e sem senha. Os NOTAMs da origem, do destino e das alternativas vêm do seu último plano. Ainda não testado com um plano real. |
| 🔜 **Qualquer aeroporto, sozinho** | NOTAMs do mundo todo sem você precisar de chave, quando o projeto tiver acesso a uma fonte. |
| 🔜 **Add-on dentro do jogo** | Um painel na barra e um módulo, no lugar do app do Windows usado no desenvolvimento. Falta provar no MSFS que um módulo consegue colocar objetos. |
| 🔜 **Fácil de usar** | Liga e desliga por tipo de objeto, densidade, português e inglês. |

## Como funciona

```
NOTAMs ──> leitor ──> planejador ──> SimConnect ──> objetos no MSFS
                          ▲
        layout do aeroporto, lido do simulador
```

O layout vem do cenário que você tem carregado, então os objetos seguem as pistas que você vê.

## Desenvolvimento

Precisa do Node.js 22.12 ou mais novo. Não precisa do simulador. O app do Windows é só para desenvolver e não será publicado.

```powershell
npm install
npm run sim        # MSFS falso na porta 5010
npm run dev        # abre o app; use OPEN_NOTAM_SIM=5010 para ligar no MSFS falso
npm test           # avisos, horários, posições, protocolo do SimConnect e traduções
npm run test:e2e   # usa o app inteiro (precisa do Playwright)
npm run dist       # instalador em dist\
npm run models     # modelos 3D, veja models/README.md
```

A conexão com o simulador fica em `src/main/msfs/`, o simulador falso em `src/sim/`, o que os dois lados usam em `src/shared/` e a interface React em `src/renderer/`. O que um aviso significa e onde os objetos ficam está em `src/shared/notam/`, testado com avisos oficiais do DECEA. Os textos são escritos em inglês no código e traduzidos em `src/shared/pt.ts`.

## Limitações conhecidas

- A pista fechada vai estar fechada só para os seus olhos. O ATC e o tráfego do simulador vão continuar usando.
- Quando o aviso fecha só uma parte e o Open-NOTAM não sabe qual, ou o horário não está claro, ele avisa e não coloca nada.
- O simulador não dá nome aos pátios. Quando o aeroporto tem mais de um, o pátio fechado aparece só na lista.
- As posições são achadas pelo número, e o cenário pode ter uma numeração diferente da real.
- Você digita o aeroporto. Ele ainda não acompanha o avião.
- Só MSFS 2020, no Windows.

## Créditos

- [NOTAMO](https://notamo.flyingart.dev), da Flying Art, pela ideia.
- [node-simconnect](https://github.com/EvenAR/node-simconnect) (LGPL-3.0).
- [Sculta](https://github.com/wrong-nebula/sculta) (MIT), [Blender](https://www.blender.org) e o [exportador da Asobo](https://github.com/AsoboStudio/glTF-Blender-IO-MSFS) (Apache-2.0) para os modelos 3D.
- [OurAirports](https://ourairports.com/data/) pelas pistas dos testes (domínio público), e [AISWEB do DECEA](https://aisweb.decea.mil.br/) pelos avisos dos testes.
- Fonte [B612](https://b612-font.com/), criada pela Airbus para telas de cockpit (OFL).
- Lista completa em [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## Aviso

Só para simulação. Nunca use em voo real. O Open-NOTAM é um projeto independente, sem vínculo com Flying Art, Microsoft, Asobo Studio, DECEA ou FAA.

## Licença

Código sob [MIT](LICENSE), modelos 3D sob [CC BY 4.0](models/LICENSE.md). © 2026 Bernardo Vignatti
