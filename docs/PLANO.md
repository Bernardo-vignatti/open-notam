# Plano do projeto

Aprovado em 31 de dezembro de 2026.

**Objetivo:** um add-on que mostra no MSFS 2020, com objetos 3D, o que os NOTAMs reais dizem sobre pistas e aeroportos. Gratuito e de código aberto.

## Decisões

- **Add-on puro, não um programa externo.** A pessoa copia uma pasta para a Community e abre o painel na barra do jogo. Nada para instalar nem abrir à parte. [Como fica](#o-add-on).
- **Código e modelos próprios.** O NOTAMO, da Flying Art, inspirou a ideia, mas a licença dele proíbe engenharia reversa e extração dos modelos. Só usamos o que está público no site deles. Não abrir, extrair nem copiar nada do pacote.
- **Crédito ao NOTAMO sempre à vista:** nos dois READMEs, na tela "Sobre" do painel (fase 3) e na página do projeto (fase 6). Deixar claro que é inspiração, não cópia, e que o escopo aqui é bem menor.
- **Referências reais, sem marca.** Os modelos partem de medidas e fotos públicas de máquinas reais, só para acertar forma e proporção. Nada de logotipos, nomes ou desenho exclusivo de um fabricante.
- **Layout lido do simulador**, para acompanhar o cenário que a pessoa tem instalado.
- **X em pé, iluminado, em vez de pintado no chão.** Há relatos de que objetos estáticos não acompanham a inclinação do terreno.
- **Teto de objetos baixo e ajustável.** A comunidade relata um limite de cerca de 1000, dividido com GSX e tráfego.
- **Elementos do jogo chamados pelo nome**, sem copiar arquivos da Asobo.
- **Ninguém precisa de chave para usar o add-on.** Os NOTAMs vêm do plano do SimBrief (só o nome de usuário) ou do texto colado. Para o mundo todo, sozinho, o projeto pede uma única chave à FAA. Ela fica nos segredos do GitHub, e uma tarefa agendada publica um arquivo por aeroporto. Nunca vai dentro do add-on. Os NOTAMs da IVAO ficam de fora: são da rede, não os reais.
- **Modelos bem detalhados de perto**, com versões leves para longe.

## Fases

A versão para o público, com o que está pronto, é o [ROADMAP](../ROADMAP.pt-BR.md). Ele e a tabela dos dois READMEs mudam junto com esta página.

| Fase | Entrega | Pronta quando |
|---|---|---|
| 0. Base ✅ | Repositório, testes, simulador falso, produção dos modelos | Os testes passam no GitHub |
| 1. NOTAM real ✅ | Pista e taxiway fechadas, com horários, e onde cada objeto fica | Um NOTAM real do Brasil vira objetos no simulador falso |
| 2. Modelos 3D ✅ | X iluminado, barreira, cone, cerca, guindaste, escavadeira, rolo, caminhão, torre de iluminação, caminhonete de operações, trabalhadores, van de manutenção, pá carregadeira e itens de canteiro. Reconhecer obras e guindastes no texto | Cada um aprovado por imagem. Avaliação em [MODELOS.md](MODELOS.md) |
| 2b. Cenas ✅ | [Canteiros de obra](#canteiro-de-obra), com etapas e defeitos no piso, e [fechamentos sem obra](#fechamentos-sem-obra) | Cada cena foi aprovada por imagem |
| 2c. Mais veículos e mecânicas 🔨 | Nove modelos novos, e depois uma [lista aberta](#mais-veículos-e-mecânicas) | Cada um aprovado por imagem. Continua durante o beta |
| 3. Painel no jogo | Identidade visual, lista de NOTAMs, tipos, densidade, num painel da barra do MSFS | Dá para usar sem ler manual |
| 4. Prova no jogo | O módulo cria objetos de dentro do jogo, pacote dos modelos, luzes e sinalizadores funcionando, ajuste fino no MSFS | Objetos alinhados e no chão, luzes piscando, no MSFS de verdade |
| 5. Beta | Primeira versão pública: pacote para a pasta Community, marcada como beta no GitHub | Outras pessoas usam nos cenários delas e dizem o que ficou errado |
| 6. v1.0 | Correções do beta, aviso de versão nova, página | Release publicada |

A prova no jogo precisa de um PC com o MSFS 2020 e o SDK, porque o `fspackagetool` abre o próprio simulador. Ela pode vir antes, assim que houver um.

**Depois da v1.0:** MSFS 2024, drones, balões e incêndios.

## O add-on

| Parte | O que faz | De onde vem |
|---|---|---|
| Painel na barra do jogo (HTML e TypeScript) | Mostra a lista, lê os NOTAMs e decide onde cada objeto fica | O leitor, o planejador e boa parte da tela atual |
| Módulo dentro do jogo (C++ compilado para WASM) | Lê as pistas do cenário, cria e remove os objetos | Novo. Faz as mesmas chamadas do SimConnect que o app faz hoje |
| Modelos | Os objetos 3D | Prontos, falta empacotar |

O que a documentação do SDK diz: um módulo [usa o SimConnect por dentro](https://docs.flightsimulator.com/html/Programming_Tools/SimConnect/SimConnect_SDK.htm), [acessa sites por HTTPS](https://docs.flightsimulator.com/html/Programming_Tools/WASM/Network_API/Network_API.htm) e [troca mensagens com um painel](https://docs.flightsimulator.com/html/Programming_Tools/WASM/Communication_API/Communication_API.htm).

O que ela **não** confirma: se um módulo consegue criar objetos. É o primeiro teste da fase 4, com um cone. Bom sinal: o site do NOTAMO diz que um módulo dentro do MSFS 2024 coloca os objetos dele. Falta provar no 2020. O painel também tem pouca documentação oficial.

**Reserva, se o cone não aparecer:** o mesmo painel, com um ajudante sem janela que abre junto com o MSFS e usa a ligação que já está pronta.

O programa do Windows que existe hoje continua no repositório só para desenvolver e testar sem o jogo. Ele não será publicado.

## O que falta, em ordem

**Dá para fazer agora**

1. Modelar os [veículos novos](#mais-veículos-e-mecânicas) e pôr cada um na sua cena. Feitas e à espera de aprovação: vibroacabadora e fresadora.
2. Painel do jogo: identidade visual, lista de NOTAMs, tipos, densidade e a tela "Sobre", com o crédito ao NOTAMO. Testado no navegador até haver um PC com o jogo.
3. Módulo que cria os objetos: escrever o código. Compilar pode depender do SDK do MSFS.

**Depende de algo de fora**

4. NOTAMs do mundo todo: pedir a chave única do projeto à FAA e criar a tarefa que publica os arquivos.
5. SimBrief: testar com um plano real que tenha NOTAMs.
6. Prova no jogo: PC com o MSFS 2020 e o SDK, para ver se o módulo cria um cone, empacotar os modelos, fazer as luzes piscarem e conferir posição, altura, rumo e memória.

**Para lançar**

7. Beta: pacote para a pasta Community, publicado como pré-lançamento no GitHub.
8. v1.0: correções do beta, aviso de versão nova e página do projeto.

## Mais veículos e mecânicas

Máquinas comuns de obra, com desenho próprio e sem marca:

| Modelo | Onde entra | Situação |
|---|---|---|
| Vibroacabadora | Recapeamento, onde o asfalto novo encontra o piso fresado | Feita, falta aprovar |
| Fresadora | Recapeamento, na ponta da faixa fresada, carregando um caminhão | Feita, falta aprovar |
| Retroescavadeira | Vala, reparo e posição de estacionamento | A fazer |
| Betoneira | Reparo de piso de concreto | A fazer |
| Caminhão com guindaste | Tubos e barreiras de concreto | A fazer |
| Grua de torre | NOTAM de guindaste alto ou fixo | A fazer |
| Gerador de reboque | Ao lado de qualquer frente de trabalho | A fazer |
| Cavalete zebrado com luz | Mais um tipo de fila, na entrada de posições e taxiways | A fazer |
| Trabalhadores em outras posições | Ajoelhado na luz da pista, sinalizando, andando | A fazer |

**Ideias, nada decidido.** Não precisa estar completo para lançar o beta:

- veículos: caminhão-pipa, varredora, caminhão de pintura de faixas, carro de bombeiros, rebocador, cortador de grama;
- mecânicas: máquinas que se movem, obra à noite com luz própria, objetos que seguem o aeroporto onde a pessoa está, mais tipos de NOTAM.

## Como o app decide

- **Na dúvida, não coloca.** Trecho desconhecido, horário que não entende ou fechamento só para algumas aeronaves aparecem na lista com o motivo.
- **Pista em uso fica livre.** Nenhum objeto entra na faixa de uma pista aberta, diga o NOTAM o que disser.
- **Pista renumerada.** Se o cenário ainda tem 09R onde o NOTAM diz 10R, o app aceita um número de diferença, desde que só uma pista combine.
- **Aviso repetido** em português e inglês conta uma vez só.

## Luzes e sinalizadores

Pedido na aprovação dos modelos. Hoje toda lâmpada só tem um brilho fixo na textura. Falta, na fase 4:

- giroflex, barra de luz e lâmpadas de advertência piscando, cada uma no seu ritmo. A peça que pisca já sai separada das outras no arquivo do modelo (`beacon`);
- X da pista piscando como o real, aceso de dia e de noite;
- faróis, lanternas e refletores da torre acesos à noite, iluminando o chão;
- conferir no jogo o brilho de dia, de noite e com neblina.

## Canteiro de obra

**Feito e aprovado.**

### Como um canteiro é montado

De fora para dentro, como numa obra real:

| Camada | O que tem | Modelos |
|---|---|---|
| 1. Isolamento | Fecha a área e guia quem passa perto. Fica um portão aberto numa ponta | cone, tambor, barreira, barreira de concreto, cerca |
| 2. Aviso | Diz de longe que está fechado | X iluminado, painel de seta |
| 3. Frente de trabalho | O defeito no piso, com a máquina certa em volta, e a torre que ilumina tudo | escavadeira, caminhão, rolo, pá carregadeira, trabalhadores |
| 4. Estoque | Material perto da frente, fora do caminho das máquinas | monte de terra, monte de brita, tubos, paletes |
| 5. Apoio | Fica na grama, do lado de fora da pista | contêiner, banheiro, van, caminhonete |

**A obra é uma fila ao longo do piso, em três faixas:** os caminhões esperam de um lado, as máquinas trabalham no meio, e a terra, a brita e as pessoas ficam do outro. Ela é montada com estações, uma depois da outra. Piso com menos de 21 m de largura só tem espaço para uma faixa.

| Tamanho | Quando | O que tem |
|---|---|---|
| Pequeno | Trecho de pista ou taxiway por horas, ou sem espaço para mais | camadas 1 e 3 |
| Médio | Trecho de pista ou taxiway por dias, ou pista inteira por horas | soma 2 e 4 |
| Grande | Pista inteira por dias | todas, e duas frentes de trabalho |

Se o tamanho certo não cabe, entra o menor. Numa **posição de estacionamento** em obra, ela fica dentro da própria posição, em até três por NOTAM.

### Cada tipo de obra com a sua cena

| O NOTAM fala em | O que se vê |
|---|---|
| Recapeamento, fresagem | em fila, como na obra real: rolos sobre o asfalto novo, vibroacabadora onde ele acaba, caminhão que a abastece, piso fresado, fresadora e o caminhão que ela carrega. A fresadora sai quando tudo já foi fresado |
| Buraco, remendo, reparo do piso | buraco, trincas e remendos, com caminhão e brita |
| Drenagem, vala, cabos | valas com a terra ao lado, tubos esperando e a escavadeira recuando |
| Luzes, balizamento | caixas de luz abertas com o cabo exposto, uma depois da outra, van e bobina |
| Só "obras" | escavadeira abrindo o piso trincado e rolo sobre o remendo |

### Etapas

O NOTAM diz quando a obra começa e termina, então dá para saber em que ponto ela está:

| Etapa | Parte do prazo | O que muda |
|---|---|---|
| 1. Preparo | até 15% | material chegando, gente olhando o defeito, nada aberto |
| 2. Abertura | até 50% | escavadeira, vala ou buraco aberto, monte de terra |
| 3. Reconstrução | até 80% | brita, pá carregadeira e rolo; a terra já foi embora |
| 4. Acabamento | o resto | remendos ou asfalto novo, as máquinas grandes saíram |

A conta usa só os dias inteiros, então quem voa no mesmo dia vê a mesma etapa. Obra de um ou dois dias, ou sem data para acabar, fica sempre na etapa 2. A de luzes não muda.

### Defeitos no piso

**Modelos prontos e aprovados.** Até onde sei, um objeto não consegue cavar o piso do jogo. Por isso cada defeito tem duas partes:

- **uma folha rente ao chão**, com o relevo, as sombras e as cores do estrago, e transparente nas bordas, para o piso do próprio cenário aparecer em volta. Serve tanto para asfalto quanto para concreto;
- **peças de verdade em cima**: pedras soltas, terra, tábuas, cabo, tampa.

| Modelo | Tamanho | Onde entra |
|---|---|---|
| Trincas | 4 × 4 m | Reparo e obra genérica |
| Buraco | 1,3 m, com 2,8 m de sujeira e trincas em volta | Reparo. Já aparece em lugar fechado por buraco |
| Remendo | 2 × 3 m | Reparo pronto e obra genérica |
| Faixa fresada | 2 × 6 m | Recapeamento. Uma emenda na outra, no comprimento e na largura |
| Asfalto novo | 4 × 6 m | Recapeamento. Continua onde a faixa fresada acaba |
| Vala | 0,9 × 5 m, com a terra ao lado | Drenagem e cabos |
| Corte para cabo | 4 m, com a caixa da luz aberta | Luzes e balizamento |

As peças são pequenas porque numa pista inclinada uma peça grande mostraria uma ponta flutuando. Vistas quase de lado, bem de perto, o buraco e a vala são planos: a terra em volta da vala disfarça, o buraco não tem como.

### Regras que não mudam

- Nada entra na faixa de uma pista aberta.
- **Cruzamento em uso continua livre.** Se uma taxiway aberta atravessa a pista fechada, as barreiras ficam na pista, dos dois lados dela. Só vale quando ela tem o mesmo nome dos dois lados; com nomes diferentes, não dá para saber se é um cruzamento ou duas saídas, e cada uma é fechada.
- O teto de objetos vale para tudo. Se faltar espaço, saem primeiro o apoio e o estoque, depois a frente de trabalho. O fechamento fica.

### Decidido

- Fora do horário do NOTAM, some tudo: o lugar está aberto. De noite, em horário de obra, os trabalhadores ficam, com a torre acesa.
- Máquinas paradas na v1.0. Movimento só depois de ver os modelos no jogo.

## Fechamentos sem obra

Muitas vezes não há obra nenhuma, só uma taxiway fechada ou algo bloqueado. Nesses casos **não entra máquina, trabalhador nem material**, a não ser que o NOTAM fale em obra ou reparo. **Feito e aprovado.**

| Situação | O que aparece |
|---|---|
| Pista fechada, inteira ou um trecho | X nas cabeceiras e barreiras nas entradas, ou barreiras no começo e no fim do trecho. Cruzamento em uso fica livre |
| Taxiway fechada, inteira ou um trecho | Uma fila em cada entrada, que muda com a duração |
| Posição de estacionamento fechada | Uma fila curta por onde o avião entraria, sem tocar na taxiway ao lado |
| Pátio fechado | Uma fila na boca da taxiway que termina nele. Posições que abrem direto para uma taxiway em uso são fechadas uma a uma |
| Buraco | O próprio buraco no piso, cones em volta e a caminhonete de operações ao lado |
| Água, óleo, destroço | O mesmo, sem mostrar o que é |
| Aeronave ou veículo parado | O mesmo, num círculo do tamanho de um avião |

**A fila muda com a duração**, para fazer sentido e não ficar tudo igual:

| Fechado por | Fila | Por quê |
|---|---|---|
| Algumas horas, ou com horário todo dia | Cones e uma barreira no meio | Alguém tira tudo de manhã |
| Dias | Barreiras | |
| Mais de 30 dias, ou permanente | Barreiras com tambores entre elas | São pesados e ficam no lugar |

**Quando fica só na lista, com o motivo:**

- o cenário não tem a posição com aquele número;
- o aeroporto tem mais de um pátio, ou o NOTAM dá nome a ele. O simulador não diz qual é qual;
- o NOTAM não diz onde está o bloqueio. Vale coordenada com segundos, cruzamento (`INT TWY A/B`) ou posição de estacionamento;
- há um buraco ou água, mas o NOTAM não fecha o lugar. O piso continua em uso;
- o bloqueio é numa pista que continua aberta.

Limite: o avião parado não aparece, só o isolamento em volta, porque não temos modelo de avião. Na fase 4, testar se dá para pedir ao jogo um dos aviões dele pelo nome.

Para ver uma cena sem o jogo: `npm run scene`, explicado em [models/README.md](../models/README.md).

## A conferir sobre os NOTAMs

- O SimBrief: os nomes dos campos vêm de uma biblioteca pública que lê os planos. Falta ver um plano real com NOTAMs.
- A FAA: se a chave é aprovada, se os termos permitem republicar e se a API traz pistas fechadas fora dos Estados Unidos.

## A conferir no MSFS

O simulador falso responde como a documentação do SDK descreve. Falta ver no jogo:

- se um módulo dentro do jogo consegue criar e remover objetos;
- se o painel consegue ler o SimBrief e os arquivos de NOTAM, ou se o módulo tem que buscar por ele;
- se `BIAS_X` é leste e `BIAS_Z` é norte, em metros;
- o que chega quando o aeroporto não existe;
- se os números das posições de estacionamento batem com os dos NOTAMs. Cenários padrão costumam ter numeração própria;
- se um avião do próprio jogo pode ser colocado parado, pelo nome;
- se a folha dos defeitos no piso aparece por cima da pista, sem piscar nem sumir. Ela usa o material de decalque do MSFS ("Decal"), e a documentação não diz se ele funciona sobre o chão do cenário. Se não funcionar, trocar por transparência comum é uma linha em `models/bake.py`;
- se os objetos ficam no chão, na altura e no rumo certos;
- se a frente dos modelos aponta para o rumo pedido;
- se o brilho das lâmpadas agrada de dia e de noite.
