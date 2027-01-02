<div align="center">

<img src="docs/open-notam.webp" width="100%" alt="Uma taxiway vazia. Um aviso é digitado sobre ela: TWY D BTN TWY G AND TWY H CLSD DUE WIP. Aparece a obra de que ele fala: uma escavadeira cava um buraco e enche um caminhão, outro descarrega num monte e pessoas trabalham entre os cones">

# Open-NOTAM

**O aviso diz que está fechado. Agora você vê.**<br>
NOTAMs reais como objetos 3D no Microsoft Flight Simulator 2020. Gratuito e de código aberto.

[![Beta](https://img.shields.io/badge/beta-janeiro%20de%202027-F5B81F?style=flat-square&labelColor=17191C)](ROADMAP.pt-BR.md)
![MSFS](https://img.shields.io/badge/MSFS-2020-F5B81F?style=flat-square&labelColor=17191C)
[![Licença: MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-F5B81F?style=flat-square&labelColor=17191C)](LICENSE)
[![Testes](https://img.shields.io/github/actions/workflow/status/Bernardo-vignatti/open-notam/tests.yml?branch=main&style=flat-square&label=testes&labelColor=17191C)](https://github.com/Bernardo-vignatti/open-notam/actions/workflows/tests.yml)

**[Progresso](ROADMAP.pt-BR.md)** · **[English](README.md)** · **[Contribua](CONTRIBUTING.md)**

</div>

> [!NOTE]
> **Beta previsto para a segunda quinzena de janeiro de 2027.** Ainda não há nada para baixar. Para saber quando sair: **Watch → Custom → Releases**, no topo desta página.

## O que você vai ver

<table>
<tr>
<td width="50%" valign="top"><img src="docs/see-runway.jpg" alt="Um X iluminado na frente da cabeceira de uma pista fechada, no fim da tarde"><br><b>Pistas fechadas</b><br>O X iluminado em cada ponta, como na vida real.</td>
<td width="50%" valign="top"><img src="docs/see-works.jpg" alt="Um basculante levanta a caçamba na vibroacabadora que recapeia uma pista, enquanto o próximo caminhão espera a vez"><br><b>Obras trabalhando</b><br>Os caminhões são carregados, saem, descarregam e voltam. As máquinas cavam, asfaltam, varrem e pintam, com alguém na cabine. A cena segue o que o aviso diz.</td>
</tr>
<tr>
<td valign="top"><img src="docs/see-stand.jpg" alt="Uma posição em reparo ao lado do terminal: tapume, retroescavadeira, van, carrinho de serviço, gerador e trabalhadores, com um avião no portão vizinho"><br><b>Posições e taxiways fechadas</b><br>Tapumes, barreiras ou cones, conforme a duração.</td>
<td valign="top"><img src="docs/see-night.jpg" alt="O mesmo recapeamento à noite, sob as torres de luz, com as lâmpadas dos tambores e dos veículos acesas"><br><b>De noite também</b><br>Torres de luz, faróis e sinalizadores que funcionam como os de verdade: espelho que gira, estrobo, LEDs que se revezam.</td>
</tr>
</table>

Também há guindastes na coordenada do aviso, com a altura que ele diz, e cones em volta de um buraco ou de uma aeronave parada, com o rebocador que vai tirá-la dali. Os bombeiros aparecem em caso de fogo, acidente ou vazamento. Obra ao lado da pista ou da taxiway fica na grama, e um trator corta a grama quando o aviso fala disso.

Com um plano de voo, os objetos aparecem conforme você chega perto de cada aeroporto dele. Sem plano, ele começa pelo aeroporto onde você está. Tudo aparece no horário do aviso e some quando ele acaba. O que continua em uso fica livre.

## Simples de propósito

- **Nada para instalar.** Uma pasta na Community e um painel na barra do jogo.
- **Nunca pede chave de API.** Ele usa o seu plano do SimBrief, só com o nome de usuário, ou os avisos que você cola do seu briefing, em português, espanhol ou inglês.
- **Do seu jeito.** Desligue um aviso ou um tipo inteiro, ou escolha menos objetos. Siga a hora real ou a hora do seu voo, e veja de uma vez tudo o que há no dia, se quiser.

<p align="center">
  <img src="docs/panel.pt-BR.jpg" width="100%" alt="O painel em três telas: o mapa do aeroporto com a pista fechada e a lista de avisos como placas de aeroporto; um aviso aberto, com o mapa perto da obra; e os ajustes, com o que mostrar e quanto">
</p>

## Inspirado no NOTAMO

A ideia vem do **[NOTAMO](https://notamo.flyingart.dev), da Flying Art**, que mostrou NOTAMs reais como objetos 3D no simulador antes deste projeto. Todo o crédito pela ideia é deles.

O Open-NOTAM **não é uma cópia, nem uma versão, nem um substituto** dele. É um projeto independente, de escopo bem menor, gratuito e de código aberto. Nada foi tirado do NOTAMO, e ninguém abriu os arquivos dele para ver como funciona. Se você quer o produto completo, vá no deles.

## Bom saber

<details>
<summary><b>O que ele não faz</b></summary>
<br>

- Uma pista fechada fica fechada só para os seus olhos. O ATC e o tráfego do simulador continuam usando.
- Quando o aviso fecha só um trecho e o Open-NOTAM não sabe qual, ou o horário não está claro, ele avisa e não coloca nada.
- O simulador não dá nome aos pátios. Quando o aeroporto tem mais de um, o pátio fechado aparece na lista, mas não no chão.
- As posições são achadas pelo número, e um cenário pode numerar diferente do aeroporto real.
- Só MSFS 2020, no Windows.

</details>

<details>
<summary><b>Quanto pesa</b></summary>
<br>

Uma estimativa, feita com os modelos e as regras do simulador. Ainda não foi medida dentro dele.

| Cena | Objetos | Quadros por segundo | Memória de vídeo |
|---|---|---|---|
| Uma pista ou taxiway fechada | 25 a 40 | 3 a 5% menos | até 20 MB |
| Uma posição em reparo | 25 | 3% menos | 230 MB |
| Obra numa pista ou taxiway | 110 | 13% menos | até 335 MB |
| Várias ao mesmo tempo, em "Muitos" | 230 | 24% menos | 335 MB |

- O que pesa é a quantidade de objetos, mais do que o detalhe de cada um: de longe, todos viram formas simples. A perda pode ser metade disso ou o dobro. Ela aparece quando o limite é o processador, como em aeroportos grandes.
- Nada é colocado até você chegar a 10 km do aeroporto. Escolher menos objetos nos ajustes também ajuda.
- A memória de vídeo é com as texturas em Alto. No Ultra é cerca do dobro.
- O arquivo para baixar deve ter de 1 a 1,5 GB, e no disco ele ocupa até 2,5 GB.

</details>

<details>
<summary><b>Como funciona</b></summary>
<br>

```
NOTAMs ──> leitor ──> planejador ──> módulo ──> objetos no MSFS
                          ▲
        desenho do aeroporto, lido do simulador
```

O leitor e o planejador rodam no painel. O módulo, também dentro do simulador, lê o cenário, cria os objetos e os remove. O desenho é o do cenário que você tem carregado, então os objetos seguem as pistas que você vê.

Os 66 modelos e as texturas foram feitos para este projeto, sem marcas. Para montar ou mudar o add-on, veja o [CONTRIBUTING.md](CONTRIBUTING.md) (em inglês).

</details>

<details>
<summary><b>Créditos</b></summary>
<br>

- [NOTAMO](https://notamo.flyingart.dev), da Flying Art, pela ideia.
- [MakeHuman](https://github.com/makehumancommunity/makehuman), pelo corpo de onde partem as pessoas (CC0, domínio público).
- [Sculta](https://github.com/wrong-nebula/sculta) (MIT), [Blender](https://www.blender.org) e o [exportador da Asobo](https://github.com/AsoboStudio/glTF-Blender-IO-MSFS) (Apache-2.0), para os modelos 3D.
- Fonte [B612](https://b612-font.com/), desenhada pela Airbus para telas de cockpit (OFL).
- [node-simconnect](https://github.com/EvenAR/node-simconnect) (LGPL-3.0), [OurAirports](https://ourairports.com/data/) (domínio público) e [AISWEB, do DECEA](https://aisweb.decea.mil.br/), no desenvolvimento e nos testes.
- As imagens desta página mostram Florianópolis (SBFL), desenhada a partir de © [colaboradores do OpenStreetMap](https://www.openstreetmap.org/copyright) (ODbL), via Overture Maps. Contém dados modificados do Copernicus Sentinel 2026. Relevo: [Terrain Tiles](https://registry.opendata.aws/terrain-tiles/).
- Lista completa em [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

</details>

---

<sub>**Só para simulação. Nunca use em voo real.** O Open-NOTAM é um projeto independente, sem vínculo nem apoio da Flying Art, da Microsoft, da Asobo Studio, do DECEA ou da FAA. As imagens foram feitas no computador, fora do simulador, e as do painel usam avisos de exemplo. Código sob [MIT](LICENSE), modelos 3D sob [CC BY 4.0](models/LICENSE.md). © 2026 Bernardo Vignatti</sub>
