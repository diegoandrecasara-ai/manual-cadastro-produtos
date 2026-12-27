---
name: edicao-reels-elisandra
description: Edita os Reels da Elisandra Girardi (Jornada do Amor) no padrão aprovado pelo Diego - tela dividida em camadas com cenas do filme em cima, ela sozinha nas falas de autoridade, enquadramento nivelado, cortes sincronizados e respiro para a troca de música. Use quando pedirem para editar, cortar, montar ou revisar um vídeo dela sobre um filme, série ou história (gravação bruta + trailer/cenas). Não coloca legenda, música, preto e branco nem efeito de voz (isso fica com o Diego no CapCut). Também leva a edição que o Diego fez no CapCut sobre uma versão antiga para a versão corrigida (seção 9), para ele não refazer.
---

# Edição dos Reels da Elisandra (padrão aprovado)

Primeiro vídeo aprovado neste padrão: **Cartas para Julieta v6** (02/12/2026). O Diego avaliou a v5 como "99,9%". Referência de estilo: a edição de **Comer, Rezar, Amar** que o Diego fez no CapCut. O roteiro segue a skill `roteiro-estilo-hannah` (11 elementos).

Scripts em `scripts/`. O render completo de referência é `edicao-videos/render_cartas_para_julieta_v3.py`, e o histórico de decisões fica em `edicao-videos/guia-edicao-tela-dividida.md`.

## 0. PRIORIDADE MÁXIMA: personagens principais sempre inteiros no quadro

Ordem direta do Diego (18/12/2026), depois do Bridget Jones v3/v4: **não pode acontecer de novo.**

- Em **toda** cena do filme, os personagens principais aparecem **por inteiro**: rosto completo, sem testa, queixo ou lateral do rosto cortados pela borda, e o casal inteiro quando a frase fala do casal (beijo, abraço). Isso vale mais do que encher a tela.
- Na tela dividida o topo mostra só 1080 px dos 2338 px de largura do filme (~46%), então é fácil cortar alguém. Antes de renderizar, **olhar o início, o meio e o fim de cada clipe já recortado** (`plancheck.py` ou um quadro de `clips/`) e conferir pessoa por pessoa.
- **O padrão da tela dividida vale sempre**: o filme preenche a parte de cima inteira (1080×990), sem tarja, faixa escura ou borda, e some no degradê de 240 px sobre a Elisandra. Toda cena do vídeo, inclusive a abertura, fica igual às outras.
- **Como corrigir, sem sair do padrão:**
  1. Mover o centro do recorte (`cx`) para o personagem.
  2. Se o casal ou as duas pessoas não cabem em 1080 px, **escolher outro momento da mesma cena** em que eles estejam mais próximos ou mais distantes da câmera e caibam inteiros (exemplo: Bridget cena 15, o beijo em close de 1:01, de 22,8 a 25,0 s do clipe, com `cx=.43`, no lugar do beijo largo). Dá para juntar dois trechos da mesma cena no mesmo plano.
  3. Só em último caso, e avisando o Diego, usar `z<1` (o filme menor). Em 19/12/2026 o Diego recusou porque "ficou com tarja preta no meio, não está dentro do padrão".
- **Fim de cada clipe:** conferir os últimos quadros. Os cortes da Lisa às vezes passam alguns décimos do fim da cena e entram na cena seguinte, um quadro escuro ou outro ambiente. No ritual, aos 15 s, a cena 3 passou 0,6 s e entrou um quadro escuro. Cortar antes da troca, com a troca de cena detectada por diferença de quadro.
- Casos que voltaram para correção: o Mark descentralizado (cena 10, 1:24); o rosto do chefe (cena 5); a Bridget cortada na borda esquerda (cena 12); o beijo apertado (cena 15). No vídeo 1 v4 foram resolvidos com `z<1`; no ritual v4, com cenas que cabem no padrão.
- Também vale para os vídeos de cenas extras (pasta da Lisa, "reserva"): cortar as barras pretas, normalizar para 2338×990 e conferir o enquadramento do mesmo jeito.

## 1. Divisão de trabalho

| Eu faço | Fica com o Diego (CapCut) |
|---|---|
| Cortes, tirar pausas e erros | Legenda |
| Escolher, em cada frase, tela dividida ou ela sozinha | Música (tensa → leve) |
| Cenas do filme nos lugares certos, em camada | Preto e branco, flash branco |
| Enquadramento nivelado e zoom | Efeito de voz |
| Respiro antes do alívio para a troca de música | |

Entrego: o vídeo em 1080×1920 sem legenda e sem música, uma **prancha** (um quadro de cada plano com tempo, tipo de plano e frase) e uma prévia leve (720p, <14 MB) numa página Artifact, para ele assistir no celular.

## 2. Material de entrada e acesso

- **Gravação da Elisandra:** .mov do iPhone, em take único, num subpasta de "1- Jornada do amor - Elisandra / 0.0 Post Instagram / <Filme>" no Drive.
- **Cenas do filme:** o Diego sobe o **trailer oficial** (gravação de tela) na mesma pasta. Daqui não dá para baixar do YouTube (verificação anti-robô) nem do IMDb. Fotos oficiais do TMDB servem só de reserva.
- **Arquivos grandes do Drive:** o conector só baixa até 10 MB. Com autorização do Diego, abrir o compartilhamento do arquivo como "qualquer pessoa com o link" (`share_file`, `anyoneWithLink`), baixar de `drive.usercontent.google.com/download?id=…&export=download&confirm=t` e **lembrar o Diego de voltar para Restrito** (eu não consigo desfazer). Sem autorização explícita para aquele arquivo, a sessão bloqueia.
- **Entregar o vídeo:** o conector também não sobe mais de ~3 MB. O vídeo final vai pelo `SendUserFile` e a prévia por uma página Artifact privada com o `.mp4` em `files`. Nunca publicar no GitHub: o repositório é público.
- **Hosts do ambiente** (já liberados): drive.usercontent.google.com, drive.google.com, huggingface.co e o CDN dele (us.aws.cdn.hf.co, cas-server.xethub.hf.co…), www.themoviedb.org, image.tmdb.org.

## 3. Passo a passo

1. **Transcrever** com tempo por palavra (`scripts/transcrever.py`, faster-whisper "small" baixado em pasta local; passar o áudio como array, porque o PyAV instalado não aceita `metadata_errors`). Cada frase vira um segmento.
2. **Marcar os 11 elementos** na transcrição e decidir o plano de cada frase (seção 4). Marcar o **alívio**: é ali que a música troca.
3. **Medir o rosto** a cada 0,5 s (`scripts/medir_rosto.py`, Haar do OpenCV 4.x; o OpenCV 5 não tem `CascadeClassifier`). O nivelamento usa a mediana por plano: olhos ≈ topo + 0,40 × altura da caixa.
4. **Mapear o trailer** (`scripts/mapa_cenas_trailer.py`): converte para 30 fps fixo, detecta as cenas e gera `clean_scenes.jpg`. **Olhar a folha** e escolher, para cada frase da história, cenas que ilustrem exatamente o que ela diz.
5. **Conferir os trechos escolhidos** numa folha com início, meio e fim de cada um, com a área do recorte marcada. Nada de preto, clarão, logo (Summit…), cartão de título ("THE GREATEST LOVE STORY", "IS YOUR OWN") ou fusão para outra cena.
6. **Cortar a fala em quadros inteiros** (seção 6) e **medir o sincronismo** antes de renderizar.
7. **Renderizar**, rodando antes o modo de checagem: nenhum trecho com quadro ruim e nenhum congelamento acima de ~0,2 s.
8. **Checagem final automática:** topo de todos os quadros (escuro <22 ou claro >220 = problema); trocas de tela num corte só; duração do áudio = duração da imagem; a última palavra inteira.
9. Entregar o vídeo, a prancha e a prévia, e **registrar no guia** o que mudou e por quê.

## 4. Qual plano em cada frase

A tela dividida é para **a história**; a Elisandra sozinha é para **a autoridade**. Tela dividida em ~40% do tempo, quase toda na história.

| Elemento | Plano |
|---|---|
| Gancho | Tela dividida |
| Curiosidade / bloqueio ("…pode te ensinar…") | **Ela sozinha, a frase inteira.** Nada de 1–2 s de tela dividida antes, que fica desarmônico |
| Storytelling | Tela dividida, 1 a 5 cenas por frase |
| Identificação ("Talvez você…", "Sabe quando você…") | Ela sozinha |
| Autoridade ("Como terapeuta…", "eu percebi…") e lista | Ela sozinha |
| Frase de análise dela em cada item | Ela sozinha |
| Volta à história ("E o noivo?…") | Tela dividida |
| Ahá | Ela sozinha |
| Alívio | Tela dividida (retomada de cenas) e depois ela |
| Frase de impacto e CTA | Ela sozinha, mais perto |

Regra para a dúvida: se a frase fala **do filme**, entra o filme; se fala **com a seguidora** ou é a **leitura terapêutica dela**, ela fica sozinha.

**A cena tem que ilustrar a frase**: quem aparece e o que faz. Exemplos que o Diego corrigiu:
- "Ele só falava de trabalho" → o noivo ao telefone, trabalhando.
- "Não combinava com a vida que ela queria viver" → a Sophie na cozinha do restaurante dele e sozinha andando por Verona. **Não** usar figurantes ou idosos que nada têm a ver com a fala.
- **Confirmar quem é cada personagem antes de usar a cena.** Falar do noivo e mostrar o par romântico (Charlie, na festa) é erro. Fazer uma lista de personagens do trailer, com rosto e trechos, antes de escolher.

## 5. Enquadramento e camadas (medidas da edição do Diego)

- **Ela sozinha:** escala 1,35, olhos em 29% da altura e queixo em ~50%. Do alívio em diante: escala 1,48, olhos em 33%. Frases seguidas sozinha = **um plano contínuo**, com um zoom lento de no máximo +5% no plano inteiro. **Nunca** alternar tamanhos a cada frase: dá "vai e volta" e repique.
- **Tela dividida, em 3 camadas, como no CapCut:**
  1. O vídeo dela inteiro (escala 1,14, olhos em 68% da altura).
  2. O filme no topo, até 990 px (51% da altura), cortado a partir de 1168×476 → 2427×990, centrado no personagem.
  3. Ela **recortada do fundo** (MODNet onnx `Xenova/modnet` no HF, entrada 512×896, matte suavizado 0,6/0,4 entre quadros) por cima de tudo. O topo da cabeça entra um pouco no filme.
- **Degradê na junção, em toda tela dividida:** os últimos **240 px** do filme somem em smoothstep sobre a camada dela, até atrás da cabeça. Assim não fica linha de divisão visível atrás da cabeça. Com 80 px o Diego ainda via a linha; com 320 px o degradê tapava o efeito de ela estar na frente da tela. **240 px** (v7) é o ponto aprovado. Na v1 o degradê ia para uma cor de parede chapada e sem ela recortada na frente, e ficou feio. O que funciona é filme → camada real dela (a parede de verdade) + ela recortada por cima.
- **Aberturas e cenas "de clima":** usar cena real (do filme ou de um vídeo enviado pelo Diego), não animação gerada. Em 18/12/2026 a animação de universo com coração foi recusada por ficar "muito IA". As cartelas de passos do ritual (`ritual_cards.py`) continuam aprovadas.
- Cenas do filme em movimento, de 0,4 a 2 s cada; câmera lenta no máximo até 0,7×; nada congelado no fim.

## 6. Cortes e sincronismo (o que mais deu problema)

- Cada frase mantém 0,12 s antes e 0,22 s depois; frases que se encostam viram um trecho só.
- **Pausas dentro da frase:** procurar silêncios pela energia do áudio (janelas de 50 ms), não só pelos tempos do Whisper, que esconde as pausas esticando as palavras. Cortar silêncios de ~0,3 s ou mais dentro da frase (na v6 sobrou um depois de "terapeuta há mais de 8 anos").
- **Respiro de ~0,9 s antes do alívio** para a troca de música do Diego.
- Depois da última palavra do CTA, ~0,9 s, limitado ao fim da gravação. Na v4, "…de outro jeito" ficou cortado.
- **Trechos em quadros inteiros:** início e fim arredondados para 1/30 s; a imagem é cortada por número de quadro (`trim=start_frame/end_frame`) e o áudio exatamente do mesmo tamanho (`atrim` + `apad=whole_dur`). Na v4, os milésimos a mais em cada uma das 29 emendas somaram 0,4 s de atraso da voz a partir de ~1:18 (o Diego viu como "legenda atrasada").
- **Medir depois de emendar:** comparar a imagem com o original (diferença de quadro) e o áudio (correlação) em 5 a 9 pontos. Precisa dar 0.
- **A troca de tela cai no mesmo quadro do corte da pausa** (alinhar à emenda mais próxima, até 0,35 s). Sem atraso proposital (L-cut). Dois cortes a 2–9 quadros de distância parecem uma "travadinha".
- **Gravação de tela tem taxa de quadros variável:** sempre converter para 30 fps fixo antes de mapear ou cortar. Na v3, o tempo lido não batia com o tempo do corte, e entraram o logo da Summit e telas pretas.

## 6b. Juntar gravações em partes e reaproveitar frases (Vidas Passadas, 13/12/2026)

- **Várias partes:** converter cada uma para 30 fps fixo e transcrever. Montar a ordem do roteiro por faixas (parte, início, fim). Se ela **regravou uma frase**, usar a melhor versão (ex.: "não permitem" no lugar de "não permite").
- **Cortar os espaços pela energia do áudio:** janelas de 20 ms, limiar = piso (10º percentil) + 14 dB, ignorando trechos de voz < 0,06 s. Juntar falas separadas por menos de 0,25 s; manter 0,08 s antes e 0,14 s depois. **Descartar fragmentos < 0,45 s sem fala** (movimento, mão indo parar a gravação).
- Cortar com `-ss` antes do `-i` + `-frames:v N` + `apad`/`-t` em fonte CFR: rápido e exato. Medir o sincronismo depois (deu 0).
- **Quando uma frase sai do meio** (fala fora do roteiro aprovado), a frase seguinte começa seca, sem o respiro natural. Devolver ~0,4 s de respiro antes dela (5º campo `lead` da faixa no `cortar.py`). O Diego apontou isso em Bridget Jones, aos 1:11.
- **CTA padrão** (o Diego cobra quando falta, porque contextualiza quem cai de paraquedas): "Eu sou Elisandra Girardi, terapeuta há mais de 8 anos, e trago histórias como essa para você olhar para o amor de outro jeito." Se ela não gravou essa frase, **reaproveitar de outro vídeo** (Cartas para Julieta, raw 146,76–154,24 s): ampliar e posicionar para o rosto bater com a gravação nova (mesma largura e topo da caixa do rosto), igualar a cor por canal e o volume (RMS).
- Ordem do fechamento aprovada: quem ela é (com "trago histórias…") → o que ela vai trazer → "me segue por aqui".

## 6c. Divisão de planos vinda do Diego

- O Diego pode mandar o roteiro com **as frases em tela dividida marcadas em itálico** (entre asteriscos); o resto é a Elisandra inteira. Confirmar a leitura com ele em uma lista curta e seguir.
- O plano fica em `edicao-videos/vidas_plan.py` (começo da frase → cenas). O render `edicao-videos/render_vidas_passadas.py` trabalha direto sobre o vídeo já cortado da etapa 1: alinha cada troca de tela à emenda mais próxima (`parts.json`) e não aplica zoom (o Diego faz os zooms).
- Trailer de 1168×618 (Vidas Passadas): o filme é escalado para 990 px de altura (1871 px de largura) e recortado em 1080 px, centrado no personagem.

## 6d. Scripts genéricos (a partir de 14/12/2026)

- `edicao-videos/cortar.py config.json saida.mp4`: etapa 1. A config lista as fontes CFR, os wavs e o plano `[fonte, início, fim, cauda]`. Exemplos em `amor_cut.json` e `ilha_cut.json`. Regravações e tropeços ("E trago interpretações") ficam fora das faixas.
- `edicao-videos/render_tela.py tela.json saida.mp4 modnet.onnx`: etapa 2. A config aponta o vídeo cortado, o trailer CFR (largura e altura), o plano (`*_plan.py`), a transcrição, os rostos, `parts.json` e `clean_scenes.json`. Com `CHECK_ONLY=1`, só lista os planos, o tempo de imagem parada e os quadros ruins. Quando os trechos não cobrem a fala, cada um é **esticado até o fim limpo da própria cena**.
- `plancheck.py tela.json saida.jpg`: folha de conferência de todos os trechos (início, meio e fim, com o recorte marcado). `big_sheet.py`: folha grande das cenas do trailer, para identificar os personagens.
- **Gravação de tela do trailer:** o começo e o fim podem ter os **botões do player** (pausar, avançar, "assista a seguir"). Na v1 de O Amor Não Tira Férias, o primeiro trecho do trailer entrou com os botões. Descartar a primeira e a última cena do mapa e conferir a prancha procurando interface.
- O plano de cenas (Amor, Ilha) segue a seção 4, quando o Diego não marca as frases: história = tela dividida; bloqueio, identificação, análise, virada, ahá, alívio de autoridade e CTA = ela inteira.

## 6e. Cena extra enviada pelo Diego

- Quando o trailer não tem a cena citada na fala (ex.: o senhor de 90 anos em O Amor Não Tira Férias), o Diego sobe um trecho do filme. Converter para 30 fps fixo, emendar ao fim do trailer (`trailer_plus.mp4`) e somar o deslocamento (duração do trailer) aos tempos. Evitar notificações do celular que aparecem na gravação de tela (ex.: "Voyage", de 34 a 37 s).
- **Interface do player nos clipes gravados da tela:** botões (pausar, avançar), título do vídeo ("Sharing drinks and stories"), "inscreva-se" e notificações podem aparecer no meio do clipe. Começar cada trecho pelo menos 0,5 s depois que a interface some, porque o primeiro quadro pode carregar o anterior. Depois do render, conferir numa folha o primeiro e o último quadro de cada trecho. Na v3 de O Amor Não Tira Férias, entrou um quadro com o player aos 1:52.
- Cena muito mais escura que o resto: clarear só esses trechos (`bright_from` + `bright_eq` na config: `eq=gamma=1.35:brightness=0.02:contrast=1.05:saturation=1.08`).
- Evitar a mesma pessoa ao telefone em vários trechos seguidos: o Diego achou repetitivo.

## 7. Padrão de música (para encaixar os cortes)

Medido na edição do Diego (grave de 30–150 Hz e tom):
- **0–16 s, gancho e bloqueio:** tensa e contida.
- **~16 s, começo da história:** a tensa cresce, com um flash.
- **Até o fim do ahá:** a tensa chega ao auge.
- **2 a 3 s de respiro/queda:** o grave cai ~20 dB, com um flash.
- **Alívio → frase de impacto → CTA (~25 s finais):** música leve, em tom maior.

É o mesmo padrão em todos os posts: a repetição é o que deixa a seguidora confortável e viciada no formato.

## 8. Antes de entregar

- [ ] **Personagens principais inteiros em todas as cenas (seção 0): nenhum rosto cortado na borda, casal inteiro. Conferido quadro a quadro no vídeo final.**
- [ ] Plano de cada frase conforme a seção 4; as cenas ilustram a frase.
- [ ] Nenhum quadro do filme preto, estourado, com logo ou com texto.
- [ ] Nenhum congelamento acima de 0,2 s.
- [ ] Sincronismo medido = 0; duração do áudio = duração da imagem; a última palavra inteira.
- [ ] Cada troca de tela é um corte só.
- [ ] Olhos na mesma linha em todos os planos do mesmo tipo; queixo e pescoço visíveis.
- [ ] Degradê de 240 px na junção, em toda tela dividida, sem linha visível atrás da cabeça.
- [ ] Respiro antes do alívio.
- [ ] Prancha e prévia entregues; lembrete de voltar os arquivos do Drive para Restrito.
- [ ] Guia atualizado com o que mudou.

## 9. Levar a edição do CapCut para a versão corrigida (padrão desde 24/12/2026)

Aprovado pelo Diego no Bridget Jones vídeo 1: "Isso mesmo... agora tu vai fazer sempre nesse padrão."

**Quando usar:** o Diego manda o vídeo já editado no CapCut (legendas, música, efeitos de som, transições, zooms, preto e branco) feito em cima de uma versão minha antiga, e depois a versão foi corrigida (enquadramento, troca de cena). Ele **não refaz** a edição: eu levo a edição dele para a versão nova.

**Como fazer** (`scripts/capcut_transfer.py capcut.mp4 antiga.mp4 nova.mp4 saida.mp4`):
1. **Descobrir em qual versão ele editou:** comparar quadros do vídeo dele com as minhas versões (diferença média na parte de cima). A que dá ~3–7 é a base (no Bridget, a v3). Conferir que a duração e o número de quadros são iguais e que o alinhamento é de 0 quadro, comparando a parte de baixo nos deslocamentos -2 a +2.
2. **Áudio:** é o dele, copiado sem recodificar: voz, música com a troca de tom, flash de câmera e cliques nas trocas de tela, transições.
3. **Imagem:** os quadros em que a parte do filme não mudou entre a versão antiga e a nova saem iguais aos dele. Nos quadros que mudaram:
   - a parte do filme (até y=1010 em 1080×1920) vem da versão nova;
   - ganho e deslocamento por canal são ajustados para ficar com a cor e o brilho do quadro dele (filtro e fade);
   - as legendas dele (faixa y 760–1010 na tela dividida) são recortadas e postas por cima;
   - a junção com a parte de baixo fica suave.
4. **Transições do CapCut** (flash, zoom, desfoque) nos quadros alterados: se o ajuste não vale (ganho < 0,7 ou resíduo alto), manter o quadro dele. No flash o conteúdo antigo já está irreconhecível.
5. **Não usar diferença simples** (capcut + nova − antiga): deixou "fantasma" do enquadramento antigo (testado e recusado).
6. **Conferir antes de entregar:**
   - cada cena trocada, quadro a quadro, com a legenda legível por cima;
   - as transições perto das cenas trocadas;
   - áudio igual ao do arquivo dele.
7. **Entregar** em 1080×1920 ("FINAL com edição do CapCut") mais a prévia. Avisar que legenda e efeitos têm a resolução do arquivo dele: se ele exportar em 720p, pedir 1080p para legenda mais nítida.

**Estilo da edição do Diego** (referência, Bridget Jones vídeo 1):
- **Legenda:** branca, minúscula, fonte sem serifa pequena, com sombra escura, frase curta de 1 a 2 linhas. Na tela dividida fica na junção do filme com a Elisandra; com ela sozinha, na altura do peito.
- **Imagem:**
  - zoom-in leve nos planos dela sozinha;
  - um trecho em preto e branco (frase de virada emocional);
  - transições com brilho/flash branco desfocado entre blocos (14 s, 72 s e 118 s no Bridget).
- **Som:** clique e flash de câmera nas trocas de tela; a música muda de tom na virada (tensa → leve).

### 9.1 Aplicar o estilo do CapCut do Diego num vídeo novo (sem edição dele)
Pedido do Diego (24/12, ritual da virada): "use tudo isso nesse arquivo". Medido no Bridget vídeo 1 e aplicado no ritual v4 (`scripts/aplicar_estilo_capcut.py`):
- **Flash nas trocas de tela** (dividida ↔ sozinha, e na entrada/saída do preto e branco): o brilho sobe em cerca de 0,23 s com desfoque, fica branco até o corte e volta em cerca de 0,33 s. Em telas sozinha longas, também um flash em cortes que mudam de assunto (ex.: "me segue", "eu sou Elisandra").
- **Sons nos flashes, alternados:** "clique" (rajada de 4 cliques, último cerca de 0,12 s antes do corte) e "flash de câmera" (dois estalos separados por 0,113 s, cerca de 0,23 s antes do corte). Os modelos vêm de `sfx_extract.py`, com média dos 8 casos de cada som e redução da música.
- **Zoom lento quando ela está sozinha:** de 1,0 a no máximo 1,18 (+0,045 por segundo), recomeçando em cada corte. Na tela dividida não tem zoom.
- **Preto e branco: SÓ em close dela sozinha** (tela cheia) quando ela fala de algo negativo, como uma crença negativa ou dor. Vai junto com uma edição de áudio na voz e entre dois flashes. **Nunca na tela dividida** (Diego, 24/12: no ritual eu pus P&B na tela dividida e estava errado). Se o vídeo não tem esse close, fica sem P&B.
- **Legendas:** Inter Medium 57 px, brancas, minúsculas e sem pontuação (nomes próprios com maiúscula), sombra escura desfocada, até 2 linhas equilibradas, passo de linha de 62 px. O centro fica em y=875 na tela dividida e em y=1500 com ela sozinha. Os blocos são frases curtas escritas à mão, com os tempos das palavras (whisper large-v3-turbo).
- **Música:** a do Diego, separada da voz **por IA**: `audio-separator` com o modelo UVR-MDX-NET-Inst_HQ_3 no áudio do CapCut, **uma passada só** (a 2ª tira melodia da música). Depois, `music_clean_ml.py` remove os efeitos sonoros embutidos. **Não usar a subtração da voz** (`music_extract.py`): o CapCut processa a voz, a subtração deixa a voz da Elisandra no fundo e o Diego ouviu (24/12). Conferir: o volume da música não pode acompanhar a fala do vídeo de origem (correlação perto de 0).
  - Intro calma desde o início.
  - A música "entra" no 1º flash (alinhar o ponto de 10,17 s do vídeo 1 ao 1º corte).
  - A troca de tom (106,27 s do vídeo 1) vai no fechamento (ritual: "Acredite no poder dela").
  - Fade de 2 s no fim.
- **Voz:** ×0,843 (como no mix dele). No fim, loudnorm em -17 LUFS (o mix dele).

### 9.2 Erros a evitar (Bridget vídeo 1, 27/12)
- **Sub-clipe não pode passar do corte do filme:** um quadro a mais vira 5 a 7 quadros com a câmera lenta. Achar os cortes com `select='gt(scene,0.3)',showinfo` e terminar cada sub-clipe pelo menos 0,03 s antes do corte.
- **Nada de plano com menos de cerca de 1 s no meio da tela dividida** (o escritório de 0,7 s na cena 5): o Diego achou a troca picada, "não fica harmonizada". Melhor dois planos com câmera lenta leve.
- **Close dentro de um clipe longo:** conferir o enquadramento de cada plano (no close final da cena 4, o rosto da Bridget ficava cortado na beirada). Se precisar, separar o close num sub-clipe com outro cx.
- **Legenda do CapCut errada** (palavra repetida, nome errado como "Marky"): corrigir na própria legenda dele com `scripts/fix_legenda.py`, que corta a palavra e recentraliza a linha mantendo a fonte dele. Conferir sempre as legendas contra a transcrição.
