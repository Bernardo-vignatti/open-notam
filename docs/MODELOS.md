# Avaliação dos modelos 3D

Todo modelo passa por aqui antes de ser aceito. Nota mínima: **8**. Quem não passa volta e é refeito.

| O que é avaliado | Como |
|---|---|
| **Coerência** | `models/check.py`: nenhuma peça atravessa outra, some dentro de outra ou flutua. Tudo está preso a alguma coisa, até o chão. |
| **Propósito** | Cada peça da lista abaixo tem uma função no objeto real. |
| **Aparência** | Fotos do arquivo final de vários lados: forma, materiais, texturas. |
| **De longe** | As três versões leves ainda parecem o mesmo objeto. |

As notas são de quem fez os modelos, com base em fotos geradas no computador. **Nenhum foi visto no MSFS ainda.**

## Resultado

| Modelo | Nota | Situação |
|---|---|---|
| X iluminado | 9 | Aprovado |
| Barreira | 9 | Aprovada |
| Cone | 9 | Aprovado |
| Cerca | 9 | Aprovada |
| Torre de iluminação | 9 | Aprovada |
| Caminhonete | 9 | Refeita do zero: a primeira parecia de brinquedo. Falta aprovar |
| Caminhão basculante | 9 | Refeito do zero: o primeiro parecia de brinquedo. Falta aprovar |
| Escavadeira | 8 | Aprovada, mas a cabine e a traseira são retas demais perto dos veículos novos |
| Rolo compactador | 7 | Aprovado, mas a cabine e o quadro da frente são caixas |
| Trabalhadores | 7 | Aprovados, com a prancheta corrigida. Rosto, braços e roupa ainda são lisos |
| Guindaste | 6 | Aprovado, mas a cabine do caminhão é igual à que foi recusada no basculante |

As notas dos quatro últimos baixaram: os veículos novos subiram a régua. **Ordem sugerida para refazer:** guindaste, trabalhadores, rolo, escavadeira.

### O que faz um veículo não parecer de brinquedo

- Lataria curva em todas as direções, com vincos. Quase nada num carro de verdade é plano.
- Folgas reais entre porta, capô e caçamba.
- Vidro curvo, rente à chapa e com borda preta.
- Farol com refletor e lâmpada atrás de uma lente transparente, e não um bloco branco.
- Roda com aro, porcas e freio, e pneu com lateral arredondada.
- Medidas de veículos reais.

## Para que serve cada peça

Os nomes entre parênteses são os do arquivo `lod0.sculta`.

### X iluminado
- **Sinal:** dois braços (`arm_a`, `arm_b`) com nervuras que os deixam rígidos (`ribs_a`, `ribs_b`), placa central parafusada (`hub`, `hub_bolt`), dobradiças para dobrar no transporte (`hinge`), faixa refletiva nas pontas (`tips`).
- **Luzes:** 17 lâmpadas com corpo, lente, viseira contra o sol e parafusos (`lamp_*`), fiação presa por abraçadeiras (`wires`, `clips`).
- **Mastro:** tubo que inclina num pino (`mast`, `mast_top`, `foot`, `pivot_pin`), guias (`collar`), travessas que seguram o X (`cross`), escoras (`stays`, `stay_ends`), guincho com manivela, cabo e roldana para subir (`winch`, `crank`, `rope`, `pulley`).
- **Reboque:** chassi (`rails`, `members`), cambão, engate e corrente de segurança (`drawbar`, `coupler`, `chain`), roda de apoio (`jockey*`), eixo com molas (`axle`), rodas e para-lamas, pés estabilizadores (`outriggers`, `jacks`, `pads`).
- **Energia:** gerador com portas, grelhas, maçanetas, escapamento e bocal (`genset*`, `door`, `louvres`, `handles`, `exhaust`, `soot`, `filler`), painel solar (`solar*`), quadro de comando e conduíte (`control`, `conduit`).
- **Trânsito:** placa zebrada e lanternas (`board`, `tail`).

### Barreira
- Corpo plástico em duas cores (`shell_*`), junta (`joint`), nervuras (`ribs*`), encaixe desencontrado e pino para ligar uma na outra (`knuckle`, `pin`).
- Bocais para encher de água e ralos (`caps`, `plugs`), painéis refletivos (`panels*`).
- Luz fixa com base, gaiola, parafusos e tampa solar (`feet`, `lens`, `cage`, `screws`, `solar`).

### Cone
- Base pesada (`base`), corpo (`body`), faixas refletivas e os frisos que as protegem (`sleeves`, `lips`), lâmpada de advertência com bateria, aro e lente (`lamp_foot`, `ring`, `lens`).

### Cerca
- Quadro e tela soldada (`frame`, `wires_*`), pés de concreto (`feet`), abraçadeiras e parafusos para unir painéis (`clamps`, `bolts`).
- Placa de obra com triângulo, figura e texto (`plate`, `tri*`, `man`, `lines`), placa zebrada (`board`), lacres que as prendem (`ties`), lâmpada (`lamp_box`, `ring`, `lens`).

### Trabalhadores
- **Os dois:** calça, botas e solas, camisa, colete com zíper, bolsos e faixas refletivas, capacete com jugular.
- **Com a pá:** óculos escuros, luvas, barba, cabo, punho e lâmina.
- **Com o rádio:** abafador, crachá, prancheta virada para os olhos, com papel escrito e presilha, segurada pela lateral, rádio.

### Torre de iluminação
- **Reboque:** chassi e bacia de contenção (`base`, `bund`), cambão e engate, roda de apoio, eixo com molas, rodas, para-lamas, estabilizadores com faixa de advertência (`tips`).
- **Gerador:** capota, portas, grelhas, trincos (`canopy`, `doors`, `louvres`, `latches`), painel com tela, botões, emergência e tomadas (`panel`, `screen`, `buttons`, `stop_btn`, `sockets`), escapamento, bocal, olhal de içamento (`eye`).
- **Mastro:** quatro seções e guias (`mast`, `collars`, `foot`), guincho, roldanas e cabos (`winch`, `pulleys`, `ropes`), cabo elétrico espiral que acompanha a subida (`coil`, `lead`).
- **Topo:** barra, quatro refletores com aletas, suportes e LEDs (`bar`, `floods`, `yokes`, `leds`), luz de obstáculo (`beacon*`), caixa de ligação (`wind`).

### Caminhonete
- **Carroceria:** cabine e capô numa chapa só, com vincos e folgas de porta de verdade (`cab`), caçamba separada, a um dedo da cabine (`bed`), vidros curvos com borda preta (`panes`, `seals`, `posts`), molduras dos para-lamas (`flares`), estribos com piso antiderrapante (`steps`, `step_pads`, `step_arms`), retrovisores com seta, maçanetas em rebaixo, tampa do tanque.
- **Frente:** grade com colmeia (`grille*`), para-choque com entrada de ar, protetor inferior e ganchos (`bumper`, `intake`, `skid`, `hooks`), limpadores que acompanham a curva do vidro (`wipers`, `cowl`).
- **Luzes:** faróis com caixa, refletores, lâmpadas e lente transparente (`lamp_*`, `reflectors`, `bulbs`), neblina, setas, lanternas em quatro cores (`tails`, `stops`, `turn_r`, `reverse`), barra de luz (`bar_base`, `bar_lens`).
- **Embaixo:** longarinas, eixos, diferencial, feixes de mola, cardã, escapamento, para-barros, caixas de roda.
- **Dentro:** bancos, encostos, painel com tela, volante, retrovisor, forro.
- **Rodas:** pneu com blocos, roda de liga com seis raios, porcas, disco e pinça de freio.
- **Serviço:** bandeira quadriculada exigida em pátio, santantônio com grade que protege o vidro, caixa de ferramentas, três cones, engate, antena, faixas refletivas e identificação de operações do aeroporto.

### Rolo compactador
- **Tambor:** cilindro, cubos, parafusos, coxins que isolam a vibração (`rubber_mounts`), raspadores de barro (`scraper`), quadro e olhais (`rails`, `eyes_f`).
- **Articulação:** `joint`, cilindros de direção (`steer_*`), mangueiras.
- **Traseira:** chassi, eixo, pneus de trator, para-lamas, capô com grelhas, filtro de ar, escapamento, contrapeso com faixa.
- **Cabine:** colunas, teto, vidros, banco, volante, alavanca, corrimãos, escada antiderrapante, retrovisores, faróis de trabalho, giroflex.

### Caminhão basculante
- **Cabine:** chapa curva com para-brisa curvo, porta que acompanha o para-lama (`cab`, `panes`, `seals`), grade, quebra-sol, limpadores, corrimãos, maçanetas em rebaixo, retrovisores de caminhão, com o espelho extra que mostra a frente (`mirrors`, `front_mirror`), luzes de teto, dois giroflex.
- **Frente:** para-choque de aço em três peças, com faróis embutidos, neblina, degrau e pinos de reboque (`bumper*`, `lamp_*`, `tow`), degraus de subir (`steps`, `step_treads`).
- **Dentro:** bancos, painel, volante, forro.
- **Chassi:** longarinas em C com travessas, motor, câmbio, cardã, três eixos com diferenciais, feixes de mola (`frame`, `springs`).
- **Atrás da cabine:** tanque com cintas, baterias, dois tanques de ar, silencioso e escapamento com protetor, tomada de ar alta (`intake`), proteção lateral.
- **Caçamba:** chapa dobrada que abre para cima, sete nervuras por lado que seguem a dobra, viga de cima, aba que protege a cabine, tampa com dobradiças, cilindro que a levanta (`ram*`), vigas de apoio, lona enrolada (`tarp`), faixas refletivas.
- **Carga:** monte de entulho que cai para as paredes, com pedras de vários tamanhos.
- **Traseira:** para-lamas, para-barros, lanternas em quatro cores, para-choque com placa zebrada.
- **Rodas:** discos de aço com furos, cubos e porcas. Simples na frente, duplas atrás.

### Escavadeira
- **Esteiras:** 48 sapatas parafusadas de cada lado, roda motriz, roda guia, roletes, quadros.
- **Giro:** base, coroa giratória com parafusos, plataforma.
- **Corpo:** motor com grelhas, contrapeso, caixa de ferramentas, bocais, trincos, guarda-corpo, piso antiderrapante, escapamento.
- **Cabine:** vidros, limpador, porta, banco, alavancas, pedais, monitor, retrovisores, faróis, giroflex.
- **Braço:** lança, braço, quatro cilindros com hastes, pinos em toda junta, bielas, mangueiras com presilhas, farol.
- **Caçamba:** orelhas, dentes, barras de desgaste, terra dentro.

### Guindaste
- **Caminhão:** chassi, quatro eixos, convés antiderrapante, motor, escapamento, escada, armários, cabine completa, para-choques.
- **Estabilizadores:** vigas, cilindros, sapatas sobre pranchas de madeira. Os pneus ficam 2 cm acima do chão, como numa operação real.
- **Superestrutura:** coroa giratória, motor, contrapesos empilhados, tambor com as voltas do cabo, cabine do operador com alavancas.
- **Lança:** quatro seções com guias, cilindro de elevação, extensão treliçada dobrada ao lado.
- **Ponta:** roldanas nos seus eixos, oito pernas de cabo, moitão com gancho, luz vermelha de obstáculo e bandeira quadriculada.
