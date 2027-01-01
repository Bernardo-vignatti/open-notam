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
| X iluminado, barreira, cone, cerca, torre de iluminação | 9 | Aprovados. Só a pintura mudou |
| Caminhão basculante | 9 | Aprovado |
| Caminhonete | 9 | Refeita com proporções medidas numa foto. Aprovada |
| Escavadeira | 9 | Refeita do zero. Aprovada |
| Guindaste | 9 | Refeito do zero. Aprovado |
| Rolo compactador | 9 | Refeito do zero, com o teto corrigido. Aprovado |
| Trabalhadores | 9 | Refeitos do zero. O rosto não tem expressão, mas só se nota de muito perto. Aprovados |
| Van de manutenção | 9 | Nova. Aprovada |
| Pá carregadeira | 9 | Nova, com o teto corrigido. Aprovada |
| Monte de terra, monte de brita | 8 | Novos. As bordas são recortadas no chão, sem terra espalhada em volta. Aprovados |
| Tambor, barreira de concreto, tubos, paletes, contêiner, banheiro químico, bobina de cabo, painel de seta | 9 | Novos. Aprovados |
| Trincas, buraco, remendo, faixa fresada, corte para cabo | 9 | Novos. Aprovados |
| Asfalto novo | 9 | Novo. Aprovado |
| Vibroacabadora, fresadora | 9 | Novas. **Falta aprovar** |
| Vala | 8 | Nova. De perto e bem de lado, nota-se que o fundo é plano. Aprovada |

**Peso:** cada veículo usa cerca de 66 MB da memória de vídeo com a textura no máximo. O próprio MSFS reduz isso conforme a opção de texturas da pessoa. O número certo só sai na fase 4.

### Como a caminhonete deixou de ser estranha

Ela foi reprovada três vezes sendo ajustada no olho. Na quarta, as proporções foram medidas numa foto: com a distância entre eixos e o tamanho da roda, dá para calcular onde a câmera estava e a altura de cada linha. Os erros apareceram na hora:

| | Antes | Medido |
|---|---|---|
| Base das janelas e borda da caçamba | 1,13 a 1,17 m | 1,25 m |
| Capô junto ao para-brisa | 1,13 m | 1,27 m |
| Altura das janelas laterais | 0,38 m | 0,44 m |
| Quadrados do xadrez | 11 cm | 20 cm |
| Roda | 77 cm | 74 cm |

A carroceria era baixa para a roda, e o teto compensava virando uma cúpula. Vale para os próximos veículos: medir antes de modelar. Só as proporções vêm da foto. Faróis, grade, rodas e identificação são desenho próprio, sem marca.

### O que faz um veículo não parecer de brinquedo

- Lataria curva em todas as direções, com vincos. Quase nada num carro de verdade é plano.
- Folgas reais entre porta, capô e caçamba.
- Vidro curvo, rente à chapa e com borda preta.
- Farol com refletor e lâmpada atrás de uma lente transparente, e não um bloco branco.
- Roda com aro, porcas e freio, e pneu com lateral arredondada.
- Medidas de veículos reais.

### O que tirou o aspecto de plástico

- **Textura quatro vezes maior** nos veículos (4096 px, contra 2048 antes). Era a causa principal: de perto, a pintura virava um borrão liso.
- **Cor nunca igual:** cada peça tem um tom, o sol desbota o que olha para cima, a chuva deixa riscos e a poeira junta nos cantos.
- **Chapa amassada de leve**, para o reflexo não ser reto como num desenho.
- **Desgaste onde há uso:** lasca com ferrugem na borda, metal polido na caçamba e na esteira, graxa nos pinos, barro embaixo.
- **Vidro com poeira**, limpo só onde o limpador passa.

## Para que serve cada peça

Os nomes entre parênteses são os do arquivo do modelo, `lod0.sculta` ou `model.py`.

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
- **Os dois:** rosto com nariz, boca, pálpebras e orelhas, capacete com nervuras, aba e jugular, óculos, camisa e calça com dobras nas juntas, colete com zíper, bolsos e faixas refletivas, calça com bolso lateral e faixa na canela, botas com cadarço e sola.
- **Com a pá:** curvado sobre ela, com uma mão no punho e outra no cabo, luvas, barba, óculos escuros. Pá com lâmina curva, soquete e degraus para o pé (`blade`, `shaft`, `d_grip`), terra revirada (`soil`).
- **Com o rádio:** prancheta virada para os olhos, segurada pela lateral, com papel escrito e presilha (`board`, `paper`, `lines`, `clip`), rádio com antena e botão (`radio`).

### Torre de iluminação
- **Reboque:** chassi e bacia de contenção (`base`, `bund`), cambão e engate, roda de apoio, eixo com molas, rodas, para-lamas, estabilizadores com faixa de advertência (`tips`).
- **Gerador:** capota, portas, grelhas, trincos (`canopy`, `doors`, `louvres`, `latches`), painel com tela, botões, emergência e tomadas (`panel`, `screen`, `buttons`, `stop_btn`, `sockets`), escapamento, bocal, olhal de içamento (`eye`).
- **Mastro:** quatro seções e guias (`mast`, `collars`, `foot`), guincho, roldanas e cabos (`winch`, `pulleys`, `ropes`), cabo elétrico espiral que acompanha a subida (`coil`, `lead`).
- **Topo:** barra, quatro refletores com aletas, suportes e LEDs (`bar`, `floods`, `yokes`, `leds`), luz de obstáculo (`beacon*`), caixa de ligação (`wind`).

### Caminhonete
- **Carroceria:** cabine, capô, para-lamas e para-choque numa chapa só, com vinco lateral e as folgas de porta, capô e para-choque (`cab`), caçamba separada, a um dedo da cabine (`bed`), abas nos arcos das rodas (`lips`, `liners`), vidros curvos com molduras pretas (`panes`, `seals`, `frames`), estribos (`steps`), retrovisores com seta, maçanetas em rebaixo, tampa do tanque.
- **Identificação de pátio:** amarela, com xadrez preto grande nas portas (`checks`), faixas inclinadas que viram a esquina do para-choque (`slashes`) e atrás (`chevron`), número e placa de operações do aeroporto, com o X de pista fechada (`signs`, `words`, `mark`).
- **Teto:** três giroflex (`beacon`) e a sirene (`siren`) num rack rente ao teto (`tray`), antena.
- **Frente:** grade com colmeia (`grille*`), quebra-mato (`bull`) que protege o guincho com cabo, guia e gancho (`winch`, `cable`, `fairlead`, `hook`), faróis de neblina (`fogs`), entrada de ar (`intake`), protetor inferior e ganchos, limpadores.
- **Luzes:** faróis com caixa, refletores, lâmpadas e lente transparente (`lamp_*`, `reflectors`, `bulbs`), setas, lanternas em quatro cores.
- **Caçamba:** santantônio encostado na cabine, preso na borda (`sport_bar`), caixa de ferramentas, três cones, engate.
- **Embaixo:** longarinas, eixos, diferencial, feixes de mola, cardã, escapamento, para-barros, caixas de roda.
- **Dentro:** bancos, encostos, painel com tela, volante, retrovisor, forro.
- **Rodas:** pneu com blocos, roda de liga com seis raios, porcas, disco e pinça de freio.

### Van de manutenção
- **Carroceria:** furgão de teto alto numa chapa só, porta de correr com trilho, portas traseiras com dobradiças e vidros, frisos, arcos de roda, para-choques com degrau, retrovisores grandes.
- **Identificação:** xadrez laranja e branco, faixas inclinadas atrás, número e "Airport Maintenance".
- **Teto:** barra de luz, giroflex traseiro, rack com escada e tubo para canos.
- **Embaixo e dentro:** eixos, suspensão, escapamento, bancos, painel, volante.

### Pá carregadeira
- **Caçamba:** chapa curva com borda de corte, reforços e orelhas (`bucket`, `edge`, `ears`), cheia de brita (`gravel`, `stones`).
- **Braço em Z:** dois braços, travessa, balancim e biela (`arms`, `cross`, `crank`, `link`), dois cilindros que levantam e um que inclina (`rams`, `rods`), pinos em toda junta.
- **Chassi:** duas metades ligadas por um pino, por onde ela faz a curva (`frame_f`, `joint`, `frame_r`), eixos, contrapeso com faixas e pino de reboque (`tail`).
- **Cabine e motor:** cabine curva, teto moldado com os faróis embutidos (`roof`), giroflex, corrimãos, escada, plataforma antiderrapante, capô inclinado com grelhas, escapamento, filtro de ar, para-lamas.

### Vibroacabadora
Espalha o asfalto novo numa faixa de 4,2 m. O caminhão encosta de ré e é empurrado enquanto despeja.
- **Na frente:** rolos que encostam nas rodas do caminhão (`push`), caçamba com abas que levantam (`wings`, `tip_rams`), chapa de desgaste (`liner`), avental de borracha (`apron`), correntes e barras que levam a massa para trás (`slats`), a massa (`mix`, `lumps`).
- **Meio:** esteiras com sapatas de borracha, para não marcar o piso (`pads*`, `chain*`), capô com portas e grelhas, escapamento, filtro de ar.
- **Atrás:** rosca que espalha a massa de ponta a ponta (`auger`, `heap`), mesa que alisa e compacta (`screed`, `plates`), com duas extensões que correm em barras (`slides`), chapas que seguram a borda (`gates`), passarelas vazadas (`walkway`) e um painel em cada ponta (`panels`).
- **Ligação:** dois braços longos puxam a mesa, que flutua sobre a massa (`arms`), cilindros que acertam a espessura e que levantam a mesa (`rams`).
- **Operação:** plataforma aberta, dois bancos, mesa de comando que desliza entre eles (`desk`), extintor, teto com faróis e giroflex.

### Fresadora
Raspa 2 m de piso velho de cada vez e carrega o caminhão que vai à frente.
- **Apoio:** quatro esteiras, cada uma numa coluna que sobe e desce (`columns`, `legs`, `yokes`).
- **Tambor:** fica fechado no meio da máquina (`housing`), entre duas chapas que correm no chão (`skids`, `shoes`), com régua de profundidade (`depth`) e um raspador atrás (`scraper`). Com a máquina trabalhando o tambor não aparece, então não foi modelado.
- **Correias:** uma curta tira o material de baixo (`feed_*`), e a longa o joga no caminhão (`belt`, `load`), com taliscas (`cleats`), tampas contra poeira (`covers`), abas de borracha na ponta (`flap`), mastro e cilindros que a levantam (`mast`, `rams`).
- **Corpo:** tanques de água que resfriam os dentes e baixam a poeira (`tanks`), motor atrás com grelhas, escadas dos dois lados, botões de emergência por fora (`stop_knobs`).
- **Operação:** dois postos iguais, para olhar qualquer um dos lados (`desks`, `screens`), bancos, teto com faróis e giroflex.

### Rolo compactador
- **Tambor:** casca de aço com os discos recuados (`drum`, `drum_plates`), coxins que isolam a vibração (`mounts`), tampa do motor hidráulico (`cap`), raspadores de barro (`scraper`), quadro (`frame`).
- **Articulação:** placas e pino (`joint`, `pins`), cilindros de direção (`rams`, `rods`), mangueiras.
- **Traseira:** chassi, eixo, pneus de trator, para-lamas, capô inclinado com grelhas, filtro de ar, escapamento, contrapeso com faixa.
- **Cabine:** curva, sobre coxins, com teto moldado e faróis embutidos (`roof`), giroflex, banco, volante, alavanca, limpador, retrovisores, corrimãos, degraus, plataforma antiderrapante.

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
- **Esteiras:** 49 sapatas com três garras de cada lado, corrente, roda motriz, roda guia, roletes, quadros.
- **Giro:** coroa giratória e plataforma.
- **Corpo:** laterais curvas com portas e grelhas, capô do motor, contrapeso arredondado que acompanha o giro, corrimãos, pisos antiderrapantes, bocais, escapamento, filtro de ar.
- **Cabine:** curva, com para-brisa em duas partes, escotilha no teto, limpador, porta, banco, alavancas, monitor, retrovisores, faróis, giroflex.
- **Braço:** lança e braço em caixa, com abas soldadas, quatro cilindros com hastes, pinos em toda junta, bielas, mangueiras com presilhas, faróis.
- **Caçamba:** orelhas, dentes, barras de desgaste, terra dentro.

### Guindaste
- **Caminhão:** chassi, quatro eixos, convés antiderrapante, motor com grelhas, escapamento com protetor, escada, armários, tanque, cabine curva completa, para-choques.
- **Estabilizadores:** vigas com faixas, cilindros, sapatas sobre pranchas de madeira.
- **Superestrutura:** coroa giratória, placas laterais, motor, contrapesos empilhados, tambor com as voltas do cabo, cabine curva do operador.
- **Lança:** quatro seções com colares, cilindro de elevação, extensão treliçada dobrada ao lado.
- **Ponta:** roldanas nos seus eixos, pernas de cabo, moitão com gancho, luz vermelha de obstáculo e bandeira quadriculada.

### Itens de canteiro
| Modelo | Para que serve | Peças que fazem sentido de perto |
|---|---|---|
| Monte de terra | O que saiu do buraco | torrões, pedras, pedaços do piso antigo |
| Monte de brita | Base do piso novo | pedras soltas em volta |
| Tambor | Fecha faixas largas | anel de borracha que dá peso, alça, lâmpada com bateria |
| Barreira de concreto | Segura um veículo | vãos para a empilhadeira e para a água, alças de içar, encaixe nas pontas, refletivos, lascas |
| Tubos | Drenagem da vala | bolsa e ponta para encaixar, calços, cunhas, cintas |
| Paletes | Cimento em sacos e paletes vazios | sacos trançados, camada de cima já usada pela metade |
| Contêiner | Depósito e ferramentas | travas, cadeado, dobradiças, cantoneiras, respiros, calços |
| Banheiro químico | Exigido em obra | respiro, trinco com indicador, base para arrastar |
| Bobina de cabo | Cabo das luzes da pista | tábuas cruzadas, eixo, parafusos, ponta solta, cunhas |
| Painel de seta | Avisa de longe para que lado desviar | viseiras, mastro com guincho, painel solar, baterias, pés, engate |

### Defeitos no piso
Todos têm uma folha rente ao chão (`sheet`), que mostra o estrago, e pedaços soltos de asfalto em volta (`crumbs`).

| Modelo | O que a folha mostra | Peças em cima |
|---|---|---|
| Trincas | rede de blocos pequenos onde a roda passa, uma trinca longa, cantos quebrados com a brita à mostra, pó que a chuva tira de dentro | só os pedaços soltos |
| Buraco | duas camadas de asfalto quebradas em degrau, base de terra e brita úmida no meio, trincas em volta, pó espalhado pelas rodas | pedaços grandes da borda (`chunks`), pedras da base (`stones`) |
| Remendo | corte de serra que passa um pouco do canto, asfalto novo mais escuro, junta selada com betume | só os pedaços soltos |
| Faixa fresada | um sulco a cada 15 mm, deixado pelos dentes da máquina, e o degrau dos dois lados | só os pedaços soltos |
| Asfalto novo | duas passadas lado a lado, ainda pretas, com a emenda no meio e as marcas do rolo | só os pedaços soltos |
| Vala | camadas de asfalto, brita e terra, cada vez mais escuras para baixo | terra amontoada de um lado e uma beirada do outro (`soil`), pedras (`stones`), tábuas para atravessar (`plank`) |
| Corte para cabo | canaleta serrada, furo em volta da caixa, lama seca da serra | aro da caixa da luz (`ring`), tampa e parafusos ao lado (`cover`, `bolts`), dois cabos que saem dela e esperam enrolados (`cable`) |

Medidas usadas: fresadora com 2 m de largura e dentes a cada 15 mm, caixa de luz de 12 polegadas.
