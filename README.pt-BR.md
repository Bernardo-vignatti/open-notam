<div align="center">

<img src="resources/icon.png" width="88" alt="Open-NOTAM">

# Open-NOTAM

**NOTAMs reais, na pista, no Microsoft Flight Simulator 2020.**<br>
Uma pista fechada deixa de ser só uma linha no briefing. Gratuito e de código aberto.

[![Testes](https://github.com/Bernardo-vignatti/open-notam/actions/workflows/tests.yml/badge.svg)](https://github.com/Bernardo-vignatti/open-notam/actions/workflows/tests.yml)
[![Licença: MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-F5B81F)](LICENSE)
![Windows](https://img.shields.io/badge/PC-Windows%2010%2F11-24272C)
![MSFS](https://img.shields.io/badge/sim-MSFS%202020-24272C)
[![Beta](https://img.shields.io/badge/beta-janeiro%20de%202027-F5B81F)](ROADMAP.pt-BR.md)

[Read in English](README.md) · **[Acompanhe o progresso](ROADMAP.pt-BR.md)** · [Contribua](CONTRIBUTING.md)

<p align="center">
  <img src="docs/machines.jpg" width="860" alt="Modelos num pátio: caminhonete, van, guindaste, caminhão, rolo, X iluminado, pá carregadeira, escavadeira, torre de iluminação e pessoas trabalhando">
</p>

</div>

> [!NOTE]
> **Beta prevista para a segunda quinzena de janeiro de 2027.** Ainda não há nada para baixar. Vai ser uma pasta na Community e um painel na barra do jogo, sem programa para abrir. Antes dela vêm os testes no MSFS, e as imagens daqui foram geradas no computador.

## Por que existe

O briefing diz que a 10R/28L está fechada para obras. No simulador, a pista está vazia e parece aberta. O Open-NOTAM vai ler os NOTAMs reais do aeroporto e colocar na sua frente o que eles dizem: o X iluminado, as barreiras, as máquinas trabalhando.

## Inspirado no NOTAMO

A ideia vem do **[NOTAMO](https://notamo.flyingart.dev), da Flying Art**, que mostrou NOTAMs reais como objetos 3D no simulador antes deste projeto. Todo o crédito pela ideia é deles.

O Open-NOTAM **não é uma cópia, nem uma versão, nem um substituto** dele. É um projeto independente, de escopo bem menor, gratuito e de código aberto, para o MSFS 2020. O código, os modelos e as texturas foram feitos aqui, e as pessoas partem de um [corpo humano livre](https://github.com/makehumancommunity/makehuman), em domínio público. Nada foi tirado do NOTAMO, e ninguém abriu os arquivos dele para ver como funciona. Se você quer o produto completo, vá no deles.

## Progresso

<p align="center">
  <a href="ROADMAP.pt-BR.md"><img src="docs/progress.pt-BR.png" width="860" alt="Beta em janeiro de 2027, previsão para a segunda quinzena. Prontos: NOTAMs, cenas, modelos e painel. Em andamento: testes. Depois: beta."></a>
</p>

Mais na página de **[progresso](ROADMAP.pt-BR.md)**. Para saber quando o beta sair, use **Watch → Custom → Releases** no topo desta página.

## O que aparece no jogo

- **Pistas e taxiways fechadas**, inteiras ou só um trecho, no horário do aviso. Uma taxiway em uso que cruza a pista fechada continua livre.
- **Fechamentos sem obra:** cones, cavaletes zebrados, barreiras ou tambores em taxiways, posições e pátios fechados, conforme a duração.
- **Algo no caminho**, como um buraco ou uma aeronave parada: cones e a caminhonete de operações em volta.
- **Obras:** máquinas, material e trabalhadores no piso fechado, longe do que está em uso. Seguem o que o aviso diz (recapeamento, reparo, placas de concreto, drenagem, luzes) e em que ponto das datas ele está. Cada canteiro é arrumado de um jeito, e nada fica estacionado com régua.
- **Guindastes** na coordenada do aviso: uma grua de torre quando ele diz isso, quando é muito alto ou quando fica por meses, e um guindaste móvel nos outros casos.
- **Canteiro trabalhando:** escavadeiras cavam e enchem o caminhão, rolos vão e voltam, o basculante alimenta a vibroacabadora e a fresadora enche o próximo caminhão. As pessoas cavam, rastelam, medem, conversam, sinalizam com bastões de luz e andam de um lado para o outro.
- **Luzes:** o X, os giroflex e as lâmpadas dos cones e cavaletes piscam no ritmo dos de verdade, e os faróis e as torres de luz acendem à noite.

Os avisos vêm do seu plano do SimBrief, só com o nome de usuário, ou de um texto colado, em português ou inglês. **Você nunca vai precisar de uma chave de API.**

<p align="center">
  <img src="docs/moving.gif" width="760" alt="Uma escavadeira cava o piso de uma taxiway fechada e enche o caminhão ao lado, sem parar, enquanto um rolo vai e volta">
</p>

<p align="center">
  <img src="docs/night.gif" width="760" alt="Uma pista fechada à noite: as lâmpadas do X, dos cavaletes, dos cones e dos veículos piscam, cada uma no seu ritmo">
</p>

<p align="center">
  <img src="docs/scene.jpg" width="760" alt="Uma taxiway fechada por causa de um buraco: cones em volta e a caminhonete de operações ao lado">
</p>

<p align="center">
  <img src="docs/works.jpg" width="760" alt="Obra de drenagem numa taxiway fechada: vala aberta, tubos, escavadeira, caminhão e trabalhadores atrás das barreiras">
</p>

## O painel

Ele abre na barra do jogo. Cada aviso vira a placa do que ele fecha, acesa enquanto está valendo, com até quando vai e o que colocou no aeroporto. Abrir um aviso leva o mapa até lá. Você pode desligar um aviso, um tipo inteiro, ou escolher menos objetos.

<p align="center">
  <img src="docs/panel.pt-BR.jpg" width="860" alt="O painel em três telas: o mapa do aeroporto com a pista fechada e a lista de avisos como placas; um aviso aberto, com o mapa aproximado na obra; e os ajustes, com o que mostrar e em que quantidade">
</p>

## Como funciona

```
NOTAMs ──> leitor ──> planejador ──> módulo ──> objetos no MSFS
                          ▲
        layout do aeroporto, lido do simulador
```

O leitor e o planejador rodam no painel. O módulo, também dentro do jogo, lê o cenário, cria os objetos e os remove. O layout é o do cenário que você tem carregado, então os objetos seguem as pistas que você vê.

## Limitações conhecidas

- A pista fechada vai estar fechada só para os seus olhos. O ATC e o tráfego do simulador vão continuar usando.
- Quando o aviso fecha só uma parte e o Open-NOTAM não sabe qual, ou o horário não está claro, ele avisa e não coloca nada.
- O simulador não dá nome aos pátios. Quando o aeroporto tem mais de um, o pátio fechado aparece só na lista.
- As posições são achadas pelo número, e o cenário pode ter uma numeração diferente da real.
- Só MSFS 2020, no Windows.

## Créditos

- [NOTAMO](https://notamo.flyingart.dev), da Flying Art, pela ideia.
- [node-simconnect](https://github.com/EvenAR/node-simconnect) (LGPL-3.0).
- [Sculta](https://github.com/wrong-nebula/sculta) (MIT), [Blender](https://www.blender.org) e o [exportador da Asobo](https://github.com/AsoboStudio/glTF-Blender-IO-MSFS) (Apache-2.0) para os modelos 3D.
- [MakeHuman](https://github.com/makehumancommunity/makehuman) pelo corpo de que as pessoas partem (CC0, domínio público).
- [OurAirports](https://ourairports.com/data/) pelas pistas dos testes (domínio público), e [AISWEB do DECEA](https://aisweb.decea.mil.br/) pelos avisos dos testes.
- Fonte [B612](https://b612-font.com/), criada pela Airbus para telas de cockpit (OFL).
- Lista completa em [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## Aviso

Só para simulação. Nunca use em voo real. O Open-NOTAM é um projeto independente, sem vínculo com Flying Art, Microsoft, Asobo Studio, DECEA ou FAA.

## Licença

Código sob [MIT](LICENSE), modelos 3D sob [CC BY 4.0](models/LICENSE.md). © 2026 Bernardo Vignatti
