# Plano do projeto

Aprovado em 31 de dezembro de 2026.

**Objetivo:** mostrar no MSFS 2020, com objetos 3D, o que os NOTAMs reais dizem sobre pistas e aeroportos. Gratuito e de código aberto.

## Decisões

- **Código e modelos próprios.** O NOTAMO, da Flying Art, inspirou a ideia, mas a licença dele proíbe engenharia reversa e extração dos modelos. Só usamos o que está público no site deles. Não abrir, extrair nem copiar nada do pacote.
- **Crédito ao NOTAMO sempre à vista:** nos dois READMEs, na tela "Sobre" do app (fase 3) e na página do projeto (fase 5). Deixar claro que é inspiração, não cópia, e que o escopo aqui é bem menor.
- **Referências reais, sem marca.** Os modelos partem de medidas e fotos públicas de máquinas reais, só para acertar forma e proporção. Nada de logotipos, nomes ou desenho exclusivo de um fabricante.
- **Layout lido do simulador**, para acompanhar o cenário que a pessoa tem instalado.
- **X em pé, iluminado, em vez de pintado no chão.** Há relatos de que objetos estáticos não acompanham a inclinação do terreno.
- **Teto de objetos baixo e ajustável.** A comunidade relata um limite de cerca de 1000, dividido com GSX e tráfego.
- **Elementos do jogo chamados pelo nome**, sem copiar arquivos da Asobo.
- **Ninguém precisa de chave para usar o app.** Os NOTAMs vêm do plano do SimBrief (só o nome de usuário) ou do texto colado. Para o mundo todo, sozinho, o projeto pede uma única chave à FAA. Ela fica nos segredos do GitHub, e uma tarefa agendada publica um arquivo por aeroporto. Nunca vai dentro do app. Os NOTAMs da IVAO ficam de fora: são da rede, não os reais.
- **Modelos bem detalhados de perto**, com versões leves para longe.

## Fases

| Fase | Entrega | Pronta quando |
|---|---|---|
| 0. Base ✅ | Repositório, testes, simulador falso, produção dos modelos | Os testes passam no GitHub |
| 1. NOTAM real ✅ | Pista e taxiway fechadas, com horários, e onde cada objeto fica | Um NOTAM real do Brasil vira objetos no simulador falso |
| 2. Modelos 3D 🔨 | X iluminado, barreira, cone, cerca, guindaste, escavadeira, rolo, caminhão, torre de iluminação, caminhonete de operações, trabalhadores, van de manutenção, pá carregadeira e itens de canteiro. Reconhecer obras e guindastes no texto | Cada um aprovado por imagem. Avaliação em [MODELOS.md](MODELOS.md) |
| 2b. Canteiros | Montagem das obras, etapas e defeitos no piso. Proposta [mais abaixo](#canteiro-de-obra-proposta) | As decisões estão tomadas e cada cena foi aprovada por imagem |
| 3. Interface | Identidade visual, lista de NOTAMs, tipos, densidade | Dá para usar sem ler manual |
| 4. Prova no jogo | Pacote dos modelos, luzes e sinalizadores funcionando, ajuste fino no MSFS | Objetos alinhados e no chão, luzes piscando, no MSFS de verdade |
| 5. v1.0 | Instalador, atualização automática, página | Release publicada |

A prova no jogo precisa de um PC com o MSFS 2020 e o SDK, porque o `fspackagetool` abre o próprio simulador. Ela pode vir antes, assim que houver um.

**Depois da v1.0:** painel dentro do jogo, MSFS 2024, drones, balões e incêndios.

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

## Canteiro de obra (proposta)

**Nada daqui está decidido nem feito.** Hoje o app usa duas cenas fixas, uma para pista e outra para taxiway, com os 11 primeiros modelos. A van, a pá carregadeira e os itens de canteiro estão prontos, mas ainda não entram em cena nenhuma.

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

São modelos rasos, colados na pista: trincas, buraco, remendo, faixa fresada, vala e corte para cabo. Dois limites:

- Até onde sei, um objeto não consegue cavar o piso do jogo. A vala teria bordas levantadas alguns centímetros e o fundo pintado para parecer fundo. Conferir na fase 4.
- Pista inclinada pode mostrar uma ponta flutuando. Por isso peças pequenas em vez de uma grande.

### Regras que não mudam

- Nada entra na faixa de uma pista aberta.
- O teto de objetos vale para tudo. Se faltar espaço, saem primeiro o apoio e o estoque; o isolamento e o aviso ficam.

### Para decidir

| Pergunta | Sugestão |
|---|---|
| A obra muda de etapa com o tempo? | Sim, pelas datas do NOTAM |
| Uma cena por tipo de obra, ou uma genérica para tudo? | Por tipo, começando por recapeamento, buraco e vala |
| À noite e fora do horário do NOTAM, os trabalhadores somem? | Somem fora do horário. De noite, em horário de obra, ficam, com a torre acesa |
| Máquinas paradas ou se mexendo? | Paradas na v1.0. Movimento depois de ver os modelos no jogo |

## A conferir sobre os NOTAMs

- O SimBrief: os nomes dos campos vêm de uma biblioteca pública que lê os planos. Falta ver um plano real com NOTAMs.
- A FAA: se a chave é aprovada, se os termos permitem republicar e se a API traz pistas fechadas fora dos Estados Unidos.

## A conferir no MSFS

O simulador falso responde como a documentação do SDK descreve. Falta ver no jogo:

- se `BIAS_X` é leste e `BIAS_Z` é norte, em metros;
- o que chega quando o aeroporto não existe;
- se os objetos ficam no chão, na altura e no rumo certos;
- se a frente dos modelos aponta para o rumo pedido;
- se o brilho das lâmpadas agrada de dia e de noite.
