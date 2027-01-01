# Progresso

[Read in English](ROADMAP.md) · [Voltar ao README](README.pt-BR.md)

Onde o Open-NOTAM está e o que vem a seguir. Esta página muda junto com o código.

**Agora: mais veículos, fase 2c.** Quatro de nove fases estão prontas. Ainda não há nada para baixar, e nada foi visto dentro do MSFS: todas as imagens daqui foram geradas no computador.

| | Fase | Situação |
|---|---|---|
| 0 | [Base](#0-base-) | ✅ Pronta |
| 1 | [NOTAM real](#1-notam-real-) | ✅ Pronta |
| 2 | [Primeiros modelos 3D](#2-primeiros-modelos-3d-) | ✅ Pronta, 30 modelos |
| 2b | [Cenas](#2b-cenas-) | ✅ Pronta |
| 2c | [Mais veículos e mecânicas](#2c-mais-veículos-e-mecânicas-) | 🔨 Dois de nove feitos, em avaliação |
| 3 | [Painel no jogo](#3-painel-no-jogo-) | ⏳ |
| 4 | [Prova no jogo](#4-prova-no-jogo-) | ⏳ Precisa de um PC com o simulador |
| 5 | [Beta](#5-beta-) | ⏳ Primeira versão para baixar |
| 6 | [v1.0](#6-v10-) | ⏳ |

Não há datas. É um projeto de tempo livre, e cada fase termina quando fica boa o bastante.

## 0. Base ✅

- [x] Conexão com o simulador, testada com um falso
- [x] Do texto ao glTF do MSFS 2020
- [x] Testes a cada mudança

## 1. NOTAM real ✅

- [x] Pistas e taxiways fechadas, inteiras ou só um trecho
- [x] Horários de cada aviso, em português e inglês
- [x] Onde cada objeto fica, no layout do cenário carregado
- [x] Avisos colados, e os NOTAMs de um plano do SimBrief (ainda não testado com um plano real)

## 2. Primeiros modelos 3D ✅

- [x] X iluminado, barreiras, cone, tambor, cerca, torre de iluminação e painel de seta
- [x] Escavadeira, pá carregadeira, rolo, caminhão, guindaste, van e caminhonete de operações
- [x] Trabalhadores e itens de canteiro: contêiner, banheiro, tubos, paletes, bobina de cabo, terra e brita
- [x] Defeitos no piso: trincas, buraco, remendo, faixa fresada, asfalto novo, vala e corte para cabo

![Seis defeitos no piso: trincas, buraco, remendo, faixas fresadas, vala e corte para cabo](docs/pavement.jpg)

## 2b. Cenas ✅

- [x] Fechamentos sem obra: taxiways, posições, pátios e algo no caminho
- [x] Modelos dos defeitos no piso
- [x] Canteiro de obra em três tamanhos, ao longo do piso: caminhões de um lado, máquinas no meio, terra e brita do outro
- [x] Uma cena para cada tipo de obra: recapeamento, reparo, vala, luzes e uma genérica
- [x] Etapas: o canteiro muda conforme as datas do aviso passam

![Obra de drenagem numa taxiway fechada: vala aberta, tubos, escavadeira, caminhão e trabalhadores atrás das barreiras](docs/works.jpg)

![Uma taxiway fechada por causa de um buraco: cones em volta e a caminhonete de operações ao lado](docs/scene.jpg)

## 2c. Mais veículos e mecânicas 🔨

Ainda falta muita coisa, e isso continua durante o beta. Os próximos:

- [ ] Vibroacabadora e fresadora (feitas, em avaliação)
- [ ] Retroescavadeira, betoneira e caminhão com guindaste
- [ ] Grua de torre
- [ ] Gerador de reboque e cavalete zebrado com luz
- [ ] Trabalhadores em outras posições

![Recapeamento de uma pista fechada: rolo, vibroacabadora abastecida por um caminhão, piso fresado e a fresadora carregando outro caminhão](docs/resurfacing.jpg)

Depois deles a lista está aberta: são ideias, não promessas. [Sugira uma](https://github.com/Bernardo-vignatti/open-notam/issues/new/choose).

- **Veículos:** caminhão-pipa, varredora, caminhão de pintura de faixas, carro de bombeiros, rebocador, cortador de grama
- **Mecânicas:** máquinas que se movem, obra à noite com luz própria, objetos que seguem o aeroporto onde você está, mais tipos de aviso

## 3. Painel no jogo ⏳

- [ ] Painel na barra do jogo, com a lista de avisos e o que cada um colocou
- [ ] Liga e desliga por tipo de objeto, e densidade
- [ ] Português e inglês
- [ ] Tela "Sobre", com o crédito ao NOTAMO

## 4. Prova no jogo ⏳

- [ ] Um módulo que coloca um cone de dentro do jogo. Se não der, um pequeno ajudante faz isso
- [ ] Modelos empacotados para a pasta Community
- [ ] Luzes e giroflex piscando, e refletores à noite
- [ ] Posição, altura, rumo e memória conferidos no jogo de verdade

## 5. Beta ⏳

- [ ] Primeira versão pública para baixar, marcada como beta
- [ ] Uma página para avisar o que ficou errado, por aeroporto e aviso
- [ ] Correções a partir do que as pessoas acharem nos cenários delas

## 6. v1.0 ⏳

- [ ] Aviso de versão nova
- [ ] Página do projeto
- [ ] Lançamento

## Depende de outros

- [ ] NOTAMs do mundo todo sem você precisar de chave: o projeto tem que conseguir acesso a uma fonte
- [ ] Um plano real do SimBrief com NOTAMs, para conferir a leitura

**Depois da v1.0:** MSFS 2024, drones, balões e incêndios.

## Como acompanhar

- **Watch → Custom → Releases**, no topo do repositório, avisa quando o beta sair.
- Os [commits](https://github.com/Bernardo-vignatti/open-notam/commits/main) mostram cada passo.
- O plano detalhado está em [docs/PLANO.md](docs/PLANO.md), e a nota de cada modelo em [docs/MODELOS.md](docs/MODELOS.md).
