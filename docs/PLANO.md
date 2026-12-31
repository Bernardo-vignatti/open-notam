# Plano do projeto

Aprovado em 31 de dezembro de 2026.

**Objetivo:** mostrar no MSFS 2020, com objetos 3D, o que os NOTAMs reais dizem sobre pistas e aeroportos. Gratuito e de código aberto.

## Decisões

- **Código e modelos próprios.** O NOTAMO, da Flying Art, inspirou a ideia, mas a licença dele proíbe engenharia reversa e extração dos modelos. Só usamos o que está público no site deles. Não abrir, extrair nem copiar nada do pacote.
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
| 2. Modelos 3D 🔨 | X iluminado, barreira, cone, cerca, guindaste, escavadeira, rolo, caminhão, torre de iluminação, caminhonete de serviço e trabalhadores. Reconhecer obras e guindastes no texto | Cada um aprovado por imagem. Avaliação em [MODELOS.md](MODELOS.md) |
| 3. Interface | Identidade visual, lista de NOTAMs, tipos, densidade | Dá para usar sem ler manual |
| 4. Prova no jogo | Pacote dos modelos e ajuste fino no MSFS | Objetos alinhados e no chão, no MSFS de verdade |
| 5. v1.0 | Instalador, atualização automática, página | Release publicada |

A prova no jogo precisa de um PC com o MSFS 2020 e o SDK, porque o `fspackagetool` abre o próprio simulador. Ela pode vir antes, assim que houver um.

**Depois da v1.0:** painel dentro do jogo, MSFS 2024, drones, balões e incêndios.

## Como o app decide

- **Na dúvida, não coloca.** Trecho desconhecido, horário que não entende ou fechamento só para algumas aeronaves aparecem na lista com o motivo.
- **Pista em uso fica livre.** Nenhum objeto entra na faixa de uma pista aberta, diga o NOTAM o que disser.
- **Pista renumerada.** Se o cenário ainda tem 09R onde o NOTAM diz 10R, o app aceita um número de diferença, desde que só uma pista combine.
- **Aviso repetido** em português e inglês conta uma vez só.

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
