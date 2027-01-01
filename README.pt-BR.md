<div align="center">

<img src="resources/icon.png" width="88" alt="Open-NOTAM">

# Open-NOTAM

**NOTAMs reais, na pista, no Microsoft Flight Simulator 2020.**<br>
Uma pista fechada deixa de ser só uma linha no briefing. Gratuito e de código aberto.

[![Testes](https://github.com/Bernardo-vignatti/open-notam/actions/workflows/tests.yml/badge.svg)](https://github.com/Bernardo-vignatti/open-notam/actions/workflows/tests.yml)
[![Licença: MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-F5B81F)](LICENSE)
![Windows](https://img.shields.io/badge/PC-Windows%2010%2F11-24272C)
![MSFS](https://img.shields.io/badge/sim-MSFS%202020-24272C)
[![Progresso](https://img.shields.io/badge/fases-3%20de%209%20prontas-F5B81F)](ROADMAP.pt-BR.md)

[Read in English](README.md) · **[Acompanhe o progresso](ROADMAP.pt-BR.md)** · [Contribua](CONTRIBUTING.md)

<p align="center">
  <img src="docs/machines.jpg" width="860" alt="Modelos num pátio: caminhonete, van, guindaste, caminhão, rolo, X iluminado, pá carregadeira, escavadeira, torre de iluminação e dois trabalhadores">
</p>

</div>

> [!IMPORTANT]
> **Em começo de desenvolvimento.** Ainda não há nada para baixar. Ele vai sair primeiro em beta: uma pasta na Community e um painel na barra do jogo, sem programa para abrir. Hoje um app de desenvolvimento lê NOTAMs e coloca os objetos num simulador falso. Ainda não foi testado no MSFS, e as imagens daqui foram geradas no computador. Ainda faltam muitos veículos e mecânicas.

## Por que existe

O briefing diz que a 10R/28L está fechada para obras. No simulador, a pista está vazia e parece aberta. O Open-NOTAM vai ler os NOTAMs reais do aeroporto e colocar na sua frente o que eles dizem: o X iluminado, as barreiras, as máquinas trabalhando.

## Inspirado no NOTAMO

A ideia vem do **[NOTAMO](https://notamo.flyingart.dev), da Flying Art**, que mostrou NOTAMs reais como objetos 3D no simulador antes deste projeto. Todo o crédito pela ideia é deles.

O Open-NOTAM **não é uma cópia, nem uma versão, nem um substituto** dele. É um projeto independente, de escopo bem menor, gratuito e de código aberto, para o MSFS 2020. O código, os modelos e as texturas daqui foram feitos do zero. Nada foi tirado do NOTAMO, e ninguém abriu os arquivos dele para ver como funciona. Se você quer o produto completo, vá no deles.

## Progresso

| Fase | |
|---|---|
| 0. Base | ✅ Pronta |
| 1. NOTAM real | ✅ Pronta |
| 2. Primeiros modelos 3D | ✅ Pronta, 30 modelos |
| 2b. Cenas | 🔨 As cinco feitas, três em avaliação |
| 2c. Mais veículos e mecânicas | ⏳ A seguir: nove modelos novos |
| 3. Painel no jogo | ⏳ |
| 4. Prova no jogo | ⏳ Precisa de um PC com o simulador |
| 5. Beta | ⏳ Primeira versão para baixar |
| 6. v1.0 | ⏳ |

O que cada uma tem e o que falta: **[ROADMAP.pt-BR.md](ROADMAP.pt-BR.md)**. Para saber quando o beta sair, use **Watch → Custom → Releases** no topo desta página.

## O que ele já faz

No app de desenvolvimento, com um simulador falso:

- **Pistas e taxiways fechadas**, inteiras ou só um trecho, no horário do aviso. Em português e inglês. Uma taxiway em uso que cruza a pista fechada continua livre.
- **Fechamentos sem obra:** cones, tambores ou barreiras em taxiways, posições e pátios fechados, conforme a duração. Cones e a caminhonete de operações em volta de algo no caminho, como um buraco ou uma aeronave parada, quando o aviso diz onde.
- **Obras:** um canteiro com máquinas, material e trabalhadores na pista, taxiway ou posição fechada, longe do que está em uso. Ele segue o que o aviso diz (recapeamento, reparo, drenagem, luzes), quanto tempo dura e em que ponto das datas está.
- **Guindastes** na coordenada do aviso.
- **De onde vêm os avisos:** texto colado de qualquer país, no formato da OACI, ou o seu último plano do SimBrief, só com o nome de usuário. Ainda não testado com um plano real.

<p align="center">
  <img src="docs/scene.jpg" width="760" alt="Uma taxiway fechada por causa de um buraco: cones em volta e a caminhonete de operações ao lado">
</p>

<p align="center">
  <img src="docs/works.jpg" width="760" alt="Obra de drenagem numa taxiway fechada: vala aberta, tubos, escavadeira, caminhão e trabalhadores atrás das barreiras">
</p>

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

<details><summary>O app de desenvolvimento</summary>
<img src="docs/airport.png" width="760" alt="Janela do app com uma pista fechada num aeroporto de exemplo: um X em cada ponta, barreiras nas taxiways e o aviso ao lado">
</details>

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
