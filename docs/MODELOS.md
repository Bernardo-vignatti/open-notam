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

| Modelo | Peças | Nota | O que reprovou na primeira passada, e foi refeito |
|---|---|---|---|
| X iluminado | 372 | 9 | Eixo, para-lamas e pés sem apoio; faixa da ponta encostava na lâmpada |
| Barreira | 43 | 9 | As duas pontas tinham o encaixe na mesma altura e não se engatariam; de longe, sem refletivos |
| Cone | 12 | 9 | Nada |
| Cerca | 77 | 9 | Placas a 1 cm da tela, sem nada segurando; a tela sumia na versão média |
| Trabalhadores | 60 | 8 | Botas em bloco, cotovelos inchados, mãos sem tocar nas ferramentas |
| Torre de iluminação | 316 | 9 | Eixo e para-lamas soltos; escapamento sem furo |
| Caminhonete | 428 | 8,5 | Setas a 25 cm do carro, farol quebrado na quina, bancos flutuando |
| Rolo compactador | 241 | 8,5 | Tambor manchado como camuflagem; apoios de braço soltos; de longe, o tambor flutuava |
| Caminhão basculante | 899 | 8,5 | Cabine sem coxins, pedras enterradas na carga, buraco sob a grade |
| Escavadeira | 649 | 9 | Sapatas das esteiras sem elo entre si; roletes sem encostar na esteira; de longe, sem caçamba |
| Guindaste | 811 | 9 | Rodas sem eixo que as tocasse, mesa giratória 3 cm acima do chassi, gancho solto da haste; os cabos sumiam na versão média |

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
- **Com o rádio:** abafador, crachá, prancheta com papel e presilha, rádio.

### Torre de iluminação
- **Reboque:** chassi e bacia de contenção (`base`, `bund`), cambão e engate, roda de apoio, eixo com molas, rodas, para-lamas, estabilizadores com faixa de advertência (`tips`).
- **Gerador:** capota, portas, grelhas, trincos (`canopy`, `doors`, `louvres`, `latches`), painel com tela, botões, emergência e tomadas (`panel`, `screen`, `buttons`, `stop_btn`, `sockets`), escapamento, bocal, olhal de içamento (`eye`).
- **Mastro:** quatro seções e guias (`mast`, `collars`, `foot`), guincho, roldanas e cabos (`winch`, `pulleys`, `ropes`), cabo elétrico espiral que acompanha a subida (`coil`, `lead`).
- **Topo:** barra, quatro refletores com aletas, suportes e LEDs (`bar`, `floods`, `yokes`, `leds`), luz de obstáculo (`beacon*`), caixa de ligação (`wind`).

### Caminhonete
- **Carroceria:** `body`, `cab`, vidros e borrachas, caixas de roda, molduras, faixa refletiva, estribos, retrovisores, maçanetas, tampa do tanque.
- **Embaixo:** longarinas, eixos, diferencial, assoalho, silencioso (`frame`, `floor`, `silencer`).
- **Dentro:** bancos com base e pinos do encosto, painel, coluna e volante.
- **Luzes:** faróis com moldura, setas, neblina, lanternas, giroflex (`bar_base`, `bar_lens`).
- **Serviço:** bandeira quadriculada exigida em pátio, antena, caixa de ferramentas, três cones, engate, placa zebrada.

### Rolo compactador
- **Tambor:** cilindro, cubos, parafusos, coxins que isolam a vibração (`rubber_mounts`), raspadores de barro (`scraper`), quadro e olhais (`rails`, `eyes_f`).
- **Articulação:** `joint`, cilindros de direção (`steer_*`), mangueiras.
- **Traseira:** chassi, eixo, pneus de trator, para-lamas, capô com grelhas, filtro de ar, escapamento, contrapeso com faixa.
- **Cabine:** colunas, teto, vidros, banco, volante, alavanca, corrimãos, escada antiderrapante, retrovisores, faróis de trabalho, giroflex.

### Caminhão basculante
- **Chassi:** longarinas, feixes de mola e balancim, cardã, eixos, rodado duplo atrás (`rails`, `springs`, `shaft`, `rim_in`).
- **Cabine:** grade, para-choque, faróis, quebra-sol com luzes, degraus, corrimãos, retrovisores, buzinas, bancos, volante.
- **Atrás da cabine:** escapamento com protetor furado, filtro de ar, tanque com cintas, baterias, tanque de ar, proteção lateral.
- **Caçamba:** corpo com nervuras, tampa com pinos, cilindro que a levanta (`hoist*`), subchassi, entulho e pedras, faixas refletivas.
- **Traseira:** para-lamas e para-barros, para-choque, lanternas, placa zebrada.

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
