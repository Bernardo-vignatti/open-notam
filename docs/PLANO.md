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
| 2b. Cenas 🔨 | [Canteiros de obra](#canteiro-de-obra), com etapas e defeitos no piso, e [fechamentos sem obra](#fechamentos-sem-obra) | Cada cena foi aprovada por imagem |
| 2c. Mais veículos e mecânicas | Ainda faltam muitos. [Lista aberta](#mais-veículos-e-mecânicas), a definir | Cada um aprovado por imagem. Continua durante o beta |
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

O que ela **não** confirma: se um módulo consegue criar objetos. É o primeiro teste da fase 4, com um cone. O painel também tem pouca documentação oficial.

**Reserva, se o cone não aparecer:** o mesmo painel, com um ajudante sem janela que abre junto com o MSFS e usa a ligação que já está pronta.

O programa do Windows que existe hoje continua no repositório só para desenvolver e testar sem o jogo. Ele não será publicado.

## O que falta, em ordem

**Dá para fazer agora**

1. Montagem do canteiro em camadas, nos tamanhos pequeno, médio e grande.
2. Cenas de recapeamento, buraco e vala. Depois luzes e a genérica.
3. Etapas pelas datas e trabalhadores pelo horário.
4. Painel do jogo: identidade visual, lista de NOTAMs, tipos, densidade e a tela "Sobre", com o crédito ao NOTAMO. Testado no navegador até haver um PC com o jogo.
5. Módulo que cria os objetos: escrever o código. Compilar pode depender do SDK do MSFS.
6. Mais veículos e mecânicas, conforme a [lista](#mais-veículos-e-mecânicas).

**Depende de algo de fora**

7. NOTAMs do mundo todo: pedir a chave única do projeto à FAA e criar a tarefa que publica os arquivos.
8. SimBrief: testar com um plano real que tenha NOTAMs.
9. Prova no jogo: PC com o MSFS 2020 e o SDK, para ver se o módulo cria um cone, empacotar os modelos, fazer as luzes piscarem e conferir posição, altura, rumo e memória.

**Para lançar**

10. Beta: pacote para a pasta Community, publicado como pré-lançamento no GitHub.
11. v1.0: correções do beta, aviso de versão nova e página do projeto.

## Mais veículos e mecânicas

Ainda faltam muitos. Esta lista é só um ponto de partida, **nada nela está decidido**. Não precisa estar completa para lançar o beta.

| Tipo | Ideias |
|---|---|
| Veículos de obra | fresadora, vibroacabadora, caminhão-pipa, varredora, caminhão de pintura de faixas |
| Veículos de aeroporto | carro de bombeiros, rebocador, cortador de grama |
| Mecânicas | máquinas que se movem, obra à noite com luz própria, objetos que seguem o aeroporto onde a pessoa está, mais tipos de NOTAM |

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

**Aprovado, ainda não feito.** Hoje o app usa duas cenas fixas, uma para pista e outra para taxiway, com os 11 primeiros modelos. Os defeitos no piso, a van, a pá carregadeira e os itens de canteiro estão prontos, mas ainda não entram em cena nenhuma.

### Como um canteiro é montado

De fora para dentro, como numa obra real:

| Camada | O que tem | Modelos |
|---|---|---|
| 1. Isolamento | Fecha a área e guia quem passa perto | cone, tambor, barreira, barreira de concreto, cerca |
| 2. Aviso | Diz de longe que está fechado | X iluminado, painel de seta |
| 3. Frente de trabalho | O defeito no piso, com a máquina certa em volta | escavadeira, caminhão, rolo, pá carregadeira, trabalhadores |
| 4. Estoque | Material perto da frente, fora do caminho das máquinas | monte de terra, monte de brita, tubos, paletes, bobina de cabo |
| 5. Apoio | Fica na borda, do lado de fora da pista | contêiner, banheiro, torre de iluminação, van, caminhonete |

O tamanho sai do NOTAM: **pequeno** (taxiway ou reparo pontual: camadas 1 e 3), **médio** (trecho de pista: soma 2 e 4) e **grande** (pista inteira por dias: todas).

### Cada tipo de obra com a sua cena

| O NOTAM fala em | Máquinas e material | O que se vê no piso |
|---|---|---|
| Recapeamento, fresagem | caminhão, rolo, pá carregadeira | faixa fresada, com asfalto novo mais escuro ao lado |
| Buraco, remendo, reparo | caminhão, rolo, trabalhadores | buraco, trincas em volta, remendo recortado |
| Drenagem, vala, cabos | escavadeira, tubos ou bobina, monte de terra | vala com a terra ao lado |
| Luzes, balizamento | van, bobina de cabo, trabalhadores | cortes finos e caixas abertas no piso |
| Só "obras" | cena genérica | trincas e um remendo |

### Etapas

O NOTAM diz quando a obra começa e termina, então dá para saber em que ponto ela está:

1. **Preparo:** isolamento, contêiner, material chegando. O piso ainda com o defeito.
2. **Abertura:** escavadeira e caminhão, buraco ou vala aberta, monte de terra crescendo.
3. **Reconstrução:** brita, pá carregadeira e rolo.
4. **Acabamento:** asfalto novo, montes menores, máquinas saindo.

A conta usa só as datas, então quem voa no mesmo dia vê a mesma etapa. Obra com menos de um dia fica sempre na etapa 2.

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
| Vala | 0,9 × 5 m, com a terra ao lado | Drenagem e cabos |
| Corte para cabo | 4 m, com a caixa da luz aberta | Luzes e balizamento |

As peças são pequenas porque numa pista inclinada uma peça grande mostraria uma ponta flutuando. Vistas quase de lado, bem de perto, o buraco e a vala são planos: a terra em volta da vala disfarça, o buraco não tem como.

### Regras que não mudam

- Nada entra na faixa de uma pista aberta.
- O teto de objetos vale para tudo. Se faltar espaço, saem primeiro o apoio e o estoque; o isolamento e o aviso ficam.

### Decidido

- A obra muda de etapa com o tempo, pelas datas do NOTAM.
- Cada tipo de obra tem a sua cena, começando por recapeamento, buraco e vala.
- Fora do horário do NOTAM, os trabalhadores somem. De noite, em horário de obra, ficam, com a torre acesa.
- Máquinas paradas na v1.0. Movimento só depois de ver os modelos no jogo.

## Fechamentos sem obra

Muitas vezes não há obra nenhuma, só uma taxiway fechada ou algo bloqueado. Nesses casos **não entra máquina, trabalhador nem material**, a não ser que o NOTAM fale em obra ou reparo. **Feito e aprovado.**

| Situação | O que aparece |
|---|---|
| Pista fechada, inteira ou um trecho | X nas cabeceiras e barreiras nas entradas, ou barreiras no começo e no fim do trecho |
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
