# Roteiro — abrir as conversas novas do dia no WhatsApp Web

> Leia inteiro antes de abrir o Chrome. Decisão do Felipe (10/11/2026): a Claude abre no Chrome dele cada conversa nova com a mensagem já escrita na caixa de texto; **ele aperta Enter**. Só empresas nunca contatadas (sem follow-up, sem retomada). Mensagem: o texto do painel (modelo 4), com "Bom dia/Boa tarde/Boa noite" pelo horário de Brasília.

## Regras que não mudam

- **Quem envia é o Felipe.** Nunca aperte Enter, nunca clique no botão de enviar, nunca simule tecla. Você só abre a conversa (a URL já coloca o texto na caixa).
- Uma empresa por vez, na mesma aba (o WhatsApp Web não aceita duas abas abertas).
- Não edite o texto da mensagem; se algo parecer errado (nome estranho, cidade errada), pule a empresa e avise no fim.
- Não abra nem leia outras conversas.
- Nenhum telefone ou e-mail em notificação, commit ou mensagem final.
- Resposta final da execução (e notificações) sempre em português (pedido do Felipe, 24/11/2026).

## Passo a passo

1. **Dados:**
   - `Artifact` action `read`, url `https://claude.ai/artifact/BAJojSBRshrr1MRC4Eoujg`, `path: "index.html"` → arquivo local com a lista (não leia; o script lê).
   - `ArtifactData` action `list`, coleção `status`, `query.limit` 1000, `out_dir` = `<pasta>/db` (siga `next_cursor`).
   - `ArtifactData` action `list`, coleção `pericia_alvo`, `query.limit` 1000, `out_dir` = `<pasta>/db` (escritórios que atuam na área elétrica; ver passo 1b).
   - **1b. Perícia só para quem atua na área (decisão do Felipe, 02/12/2026):** atualize a coleção `pericia_alvo` com o Diário de Justiça Eletrônico antes da fila:
     1. No Chrome, numa aba nova (não a do WhatsApp), abra `https://comunicaapi.pje.jus.br/api/v1/comunicacao?siglaTribunal=TJPR&texto=x&itensPorPagina=1` (o CNJ bloqueia o GitHub Actions e a nuvem; só o Chrome do Felipe alcança).
     2. `javascript_tool`: `window.__DJEN_DESDE='<dia seguinte ao maior ultimaPublicacao/atualizadoEm da coleção, no máximo 7 dias atrás>'; window.__DJEN_ATE='<ontem>';` + o conteúdo de `prospeccao/djen.js`. Repita a chamada enquanto devolver "PENDENTE".
     3. `javascript_tool`: `window.__djenTexto()` e depois `get_page_text` → salve as linhas em `<pasta>/djen.txt` (Write).
     4. `python prospeccao/djen.py casar --painel <index.html> --linhas <pasta>/djen.txt --alvos <pasta>/db/pericia_alvo --saida <pasta>/alvos` → grave cada `lote*.json` com `ArtifactData` `batch`; para os CNPJs em `existentes_atualizar`, faça `get` e ponha `if_version` no item antes de gravar. Feche a aba do DJEN.
     5. Se o DJEN falhar, siga com a coleção como está (não pare os envios).
   - `python prospeccao/envio.py fila --painel <index.html> --status <pasta>/db/status --alvos <pasta>/db/pericia_alvo --meta 80` (sem `--alvos` a perícia sai sem filtro: não use). → lista numerada e o arquivo `<pasta>/db/fila_envio.json` com `url`, `inicio` (40 primeiros caracteres da mensagem) de cada uma. Se o script estiver no computador e o banco na nuvem (ou o contrário), copie os arquivos para o mesmo lado antes.
   - Lista vazia: notifique "Prospecção: as 50 de hoje já foram enviadas" e encerre.
2. **Avisar que começou** (PushNotification, status proactive): "Prospecção: abrindo as conversas de hoje no Chrome (meta 50) — é só dar Enter em cada uma."
   - **Meta (decisão do Felipe, 02/12/2026): 50 ENVIADAS por dia** (antes 15). Sem WhatsApp/sem envio não conta; siga pela fila (`--meta 80` dá folga para as puladas) até completar 50.
3. **Para cada empresa, em ordem** (Claude in Chrome, uma aba só, de preferência a do WhatsApp Web se já existir):
   1. `navigate` para a `url` (web.whatsapp.com/send?phone=…&text=…). Espere a conversa carregar (até 25 s).
   2. Se aparecer "número de telefone compartilhado por url é inválido" (ou equivalente): marque como pulada (passo 5 com `--pulada "sem WhatsApp"`) e vá para a próxima.
   3. Confira, lendo a página (JavaScript ou `get_page_text`), que a caixa de mensagem contém o `inicio` da mensagem. Se a caixa estiver vazia, recarregue a URL uma vez; ainda vazia, pule e anote.
   4. **Espere o Felipe enviar:** a cada 4 s, verifique se a caixa de mensagem ficou vazia e se a última mensagem enviada (bolha de saída, `.message-out`) contém o `inicio`. Limite: 4 min por empresa.
      - Enviou → passo 5 (contatado) e próxima.
      - Passou o limite sem enviar → não marque nada, siga para a próxima e anote "não enviada".
      - Se o Felipe fechar a aba ou o Chrome parar de responder: encerre e vá ao passo 6.
4. Entre uma empresa e outra não precisa esperar além do carregamento.
5. **Marcar no painel:** `python prospeccao/envio.py marcar --painel <index.html> --status <pasta>/db/status --cnpj <cnpj> --saida <pasta>/marcar` → imprime `doc_id` e `file_path`. Grave com `ArtifactData` action `set`, coleção `status`, esse `doc_id` e `file_path`. Se `existe` for true (ou o set for recusado por versão), faça `get` do documento e repita o `set` com `if_version` = a versão lida.
6. **Varredura (pedido do Felipe, 10/11/2026):** com o mesmo WhatsApp Web aberto, faça a triagem do dia seguindo `prospeccao/triagem-whatsapp.md` do passo 1 ao 4 (baixe de novo a coleção `status`, porque ela mudou com os envios; reaproveite o `index.html`). Ela classifica no controle: sem interesse → descartado, "vou deixar anotado" → contato futuro em 30 dias, sem resposta em 5 dias úteis → sem resposta.
7. **Fim** (PushNotification, uma notificação só): "Prospecção [dia/mês]: <x> enviadas de <n> (<y> sem WhatsApp, <z> não enviadas). Triagem: <resumo do triagem.py gravar>. Destaque: <empresa — motivo>. Painel: https://claude.ai/artifact/BAJojSBRshrr1MRC4Eoujg"

> **Meta diária: 50 ENVIADAS** (pedido do Felipe em 02/12/2026; antes eram 15). Nas lições antigas, onde está "15", leia 50; a fila de reserva passa a ser `fila --meta 150`.

## Lições (atualize aqui)

<!-- - AAAA-MM-DD — o que mudou e por quê -->
- 2026-11-10 — roteiro criado. 1ª execução (10/11): 12 enviadas, 2 puladas (sem WhatsApp), ~24 min.
- 2026-11-10 (1ª execução, ~15h30) — 4 enviadas de 15. Lições:
  - Modelos de perícia vêm com "Bom dia!" fixo (sem {saudacao}); à tarde ficam errados → pulei 2 (Vitorio Karan, Del Claro). Corrigir os modelos no painel/envio.py.
  - Detectar o envio pelo texto do #main contendo um trecho próprio da empresa (ex.: "<nome> foi uma delas") com a caixa vazia; `.message-out` não achou nada e o `inicio` é igual em todas as mensagens.
  - browser_batch estoura o tempo com ~90 s; use lotes de ~50 s (5 × espera de 10 s + checagem).
  - Se aparecer "O WhatsApp está aberto em outra janela", não clique em "Usar nesta janela" (derrubaria a sessão do Felipe): encerre e avise.
  - Se a caixa esvaziar mas a mensagem não aparecer na conversa, não marque na hora, mas reconfira depois abrindo a conversa sem texto (na Engecon a mensagem tinha ido, às 15:35).
  - Git na pasta montada: precisa de permissão de exclusão (arquivos .lock) e `git -c core.autocrlf=true` (senão todo arquivo aparece modificado por CRLF).
- 2026-11-10 (tarde, com o Felipe) — regras novas:
  - Meta é 15 ENVIADAS por dia (sem WhatsApp/sem envio não conta): siga pela fila (`fila --meta 45`) até completar 15.
  - ANTES de abrir com texto, abra `web.whatsapp.com/send?phone=…` SEM `text` e conte as mensagens do #main (ignore o aviso de criptografia). Se já houver mensagem: não abra com texto; se for a nossa de hoje, marque contatado (conta nas 15); senão pule.
  - O painel pode não saber de envios feitos pelo Felipe (ele envia rápido, às vezes depois que a Claude já passou para a próxima) — sempre confira o histórico.
  - Se o Felipe trocar de conversa na aba (caixa com outro texto), pare de ler/navegar e espere ele dizer "continua".
- 2026-11-11 (agendada, 08h55) — 1 enviada (E S Eletricidade). Na 2ª (Siloto), depois de ~3 min com o texto na caixa, a aba caiu em "O WhatsApp está aberto em outra janela" (o Felipe abriu o WhatsApp em outro lugar): encerrei sem clicar, sem triagem. Lições:
  - `javascript_tool` estoura em 45 s (CDP): laço de espera de no máximo ~36 s (9 × 4 s) por chamada.
  - Pule também nomes que não são empresa privada (ex.: "Agencia Regional de Tubarao", órgão público) — avise no fim.
  - Siloto ficou sem marcar: na próxima execução a checagem de histórico (send?phone sem text) mostra se ele enviou pela outra janela.
- 2026-11-11 (continuação com o Felipe, ~09h15–10h05) — 15 enviadas (pulada: Agencia Regional de Tubarao, órgão público). Lições:
  - Mesmo com o limite de 4 min, ele às vezes envia depois (Averon, Tda): no fim, antes de puxar novas da fila, reabra as "não enviadas" sem `text` e confira o histórico — se a nossa mensagem estiver lá, marque contatado (conta nas 15).
  - Ao conferir o histórico, ignore também o aviso de "mensagens temporárias" (não é mensagem da empresa).
  - `triagem.py cnpjs` quebrava (faltava `--agora` no subcomando) — corrigido.
  - Varredura: a busca pelo nome não acha as empresas de 03–04/11 marcadas "BUSCAR PELO NOME" (a mensagem não citava o nome igual ou foi por outro canal): pule, sem aplicar sem_resposta.
- 2026-11-12 — 08h56 a extensão do Chrome não estava conectada (tools existiam, `list_connected_browsers` vazio): notifiquei e encerrei; o Felipe pediu para rodar de novo e às ~09h05 conectou. 15 enviadas, 1 sem WhatsApp (B&b). Lições:
  - O aviso de número sem WhatsApp agora é "O número … não está no WhatsApp." (não "inválido"): cheque os dois textos.
  - Pule telefone com cara de placeholder (ex.: final 990000000 — Vitorio Karan) e avise no fim.
  - Enquanto eu enviava, outra execução fez a triagem às 09h34 (documentos `triagem` com sufixo do dia) e a aba caiu em "aberto em outra janela" às ~09h36. Antes da varredura, liste a coleção `triagem`: se já houver triagem de hoje, confira só mensagens chegadas depois dela.
  - Para a varredura, ler o `#pane-side` rolando de 400 em 400 px e casar pelos 7 últimos dígitos (contatos aparecem como "+55 41 9975-0339", sem o 9) funciona; parar só depois de 4 rolagens sem linha nova.
- 2026-11-13 (agendada, 08h55–09h40) — 16 enviadas (Zarpelon saiu depois do limite, às 09h37), 1 sem WhatsApp (Ivo Gomes). Pulei: Agencia Regional de Tubarao (órgão público), Vitorio Karan (telefone placeholder) e "Rua Benjamin Constant, 510" (nome é endereço, não empresa). Lições:
  - O WhatsApp guarda o texto como rascunho na conversa: quando passo para a próxima, o Felipe às vezes envia depois clicando na conversa da lista (Monteiro, Christmann, Gerlach, Bonança, Zarpelon). Detectar o envio só pelo trecho próprio da empresa nas linhas do #main (sem exigir caixa vazia) e, no fim, reconferir o histórico de todas as "não enviadas" e a lista lateral (`#pane-side`) antes de dar o número final.
  - Durante a espera, o cabeçalho do #main pode mostrar outra conversa (o Felipe clicou numa da lista para enviar o rascunho): não navegue enquanto o cabeçalho não for o número da empresa atual por mais de alguns segundos.
  - Triagem já feita de manhã (08h51): bastou ler as ~25 primeiras linhas do `#pane-side` (ordem por recência) e abrir só quem respondeu depois disso — 3 respostas das enviadas de hoje (2 sem interesse, 1 "obrigado").
- 2026-11-16 (agendada 08h55 sem Chrome conectado; rodada às 10h37 a pedido do Felipe) — 15 enviadas e entregues + Wind (ficou com relógio/pendente desde 10:53), 4 sem WhatsApp (Instal-tec, Libra, Queiroz Telles, Mino Xavier). Pulei por telefone placeholder: Siaa e Arquipar (números de mentira, só 9s e 0s). Não enviadas (rascunho ficou no WhatsApp): Construtora Lf Morais, Eletro Evolution Br. Lições:
  - Uma mensagem presa no relógio (pendente) faz toda navegação cair em "Sair do site?". Com a mensagem salva no histórico (confirmei que continua na conversa depois do reload), use `navigate` com `force: true`.
  - Um só `browser_batch` por empresa: navigate sem text → JS que confere o histórico e, se limpo, faz `location.href = url com text` via setTimeout → `computer wait` de 3–4 s (sem isso o JS seguinte morre com "target navigated") → JS que espera o envio por 36 s.
  - Mensagens de perícia longas: monte a URL no JS com `encodeURIComponent(texto)` em vez de colar a URL codificada.
  - Variáveis `window.__*` somem a cada navigate: faça a varredura da lista lateral depois da última navegação, ou refaça.
- 2026-11-17 (agendada 08h56 sem Chrome conectado; rodada às 09h18 a pedido do Felipe) — 15 enviadas em ~25 min, 0 sem WhatsApp. Pulei por telefone placeholder: Siaa, Arquipar, Vitorio Karan, Mazini (só 9s/0s); por nome-endereço: "Rua Benjamin Constant, 510". Lições:
  - Abrir com texto via `location.href` dentro de `setTimeout` no JS não funcionou (caixa ficou vazia). Use 2 lotes por empresa: (1) navigate sem `text` + JS que confere o histórico; (2) se limpo, navigate com a `url` da fila (`force: true`) + espera 6 s + JS de espera.
  - O detector por `[role=row]` + caixa vazia falhou 2 vezes (Fajardo, Celso Saldanha: mensagem com relógio, o JS seguia lendo a caixa cheia). Mais confiável: `#main.innerText` sem o `footer` contendo o nome da empresa, e conferir a lista lateral antes de dar "não enviada".
  - A varredura do `#pane-side` a partir do topo perdeu as ~8 primeiras linhas (as conversas de hoje): leia as primeiras linhas antes de rolar.
- 2026-11-18 (agendada 08h55 sem Chrome conectado; rodada às 09h11 a pedido do Felipe) — 16 enviadas em ~15 min (a 16ª saiu antes de eu parar), 0 sem WhatsApp. Pulei por telefone placeholder: Siaa, Arquipar, Vitorio Karan, Mazini, Gandin (só 2s e 9s); por nome-endereço: "Rua Benjamin Constant, 510". Lições:
  - Depois de um `navigate`, o `#main` pode continuar mostrando a conversa anterior por alguns segundos (Sb Advogados): toda checagem de histórico e de envio só vale com o cabeçalho do `#main` contendo os 8 últimos dígitos do número (o cabeçalho mostra "+55 41 9956-9187", sem o 9).
  - Detector de envio confiável: algum `#main [data-pre-plain-text]` (bolha já no histórico) contendo o nome da empresa, com o cabeçalho conferido; `innerText` do `#main` menos o `footer` deu falso positivo.
  - Todo `navigate` deu "Sair do site?": use sempre `force: true`.
  - Na varredura do `#pane-side`, linhas lidas logo após a rolagem vêm vazias (só o título): para as que importam (padrão sem_resposta), role de volta devagar (0,5 tela, 400 ms) e releia até ter a prévia.
- 2026-11-19 (agendada 08h55 sem Chrome conectado; rodada às 08h57 a pedido do Felipe) — 15 enviadas em ~10 min, 1 sem WhatsApp (Cesar & Bertolin). Pulei por telefone fictício: Siaa, Arquipar, Vitorio Karan, Mazini, Gandin; por nome que não é empresa: "Rua Benjamin Constant, 510" e "Sociedade Individual de Advocacia" (sem nome próprio). Lições:
  - Um só `browser_batch` por empresa: navigate sem `text` (`force: true`) → espera 4 s → JS que confere cabeçalho/histórico e dá `throw` se já houver mensagem ou aviso de sem WhatsApp (o erro para o lote) → navigate com a `url` (`force: true`) → espera 6 s → JS de espera. Funcionou nas 16.
  - No `javascript_tool`, IIFE `async` devolve `{}`: use `await` no nível de cima (REPL), sem embrulhar em função.
  - Na varredura, a lista lateral até "12/11" coube em ~45 rolagens (3 chamadas); o resultado de JS corta em ~1500 caracteres: guarde em `window.__R` e devolva em fatias curtas.
  - (a pedido do Felipe) `envio.py fila` agora tira da fila sozinho telefone fictício (≤2 dígitos diferentes depois do DDD), nome que é endereço, nome só com termos genéricos e órgão público (`motivo_invalido`). Os 20 cadastros assim que estavam a_contatar foram marcados "pulada" no painel com o motivo.
- 2026-11-23 (agendada 08h35) — Chrome conectado; 1ª da fila (Demetrius Macei) aberta com o texto às ~08h38, e ~40 s depois a aba caiu em "O WhatsApp está aberto em outra janela" (o Felipe abriu o WhatsApp em outro lugar). Encerrei sem clicar, sem marcar e sem triagem. Na próxima execução, confira o histórico da Demetrius (send?phone sem text). Fila de hoje: 39 de perícia (escritórios de advocacia) antes das de projeto.
- 2026-11-23 (continuação a pedido do Felipe, 08h45–09h00) — 15 enviadas em ~15 min (Demetrius tinha saído às 08h37, antes da queda), 2 sem WhatsApp (Duarte, Cristo; Cochmanski & Mader). A queda "outra janela" das 08h38 coincidiu com a triagem agendada das 08h41 (documentos `triagem` com sufixo 202611230841): as duas tarefas disputam o WhatsApp Web — convém não agendar a triagem no mesmo horário dos envios. Varredura depois dos envios: só 2 linhas de hoje com resposta (Nunes & Guimaraes → futuro; Brasil Thomaz = resposta automática, ignorada) + padrão sem_resposta (Fabiano Lopes).
- 2026-11-24 (agendada 08h35) — Chrome caiu logo no início (~1 min sem extensão) e voltou. 4 enviadas (Rafaela Elizabeth Chaves, Gustavo Franco Gois, Paes Neto, Colaco Marquete & Zampier), 1 sem WhatsApp (Ericson M. Scorsim). Encerrei na 6ª (Barioni & Macedo, texto já na caixa) porque a aba caiu em "O WhatsApp está aberto em outra janela" e ficou assim por >3 min; sem triagem. Lições:
  - Logo após a 1ª empresa o meu grupo de abas sumiu (a aba foi fechada/tirada do grupo); abri aba nova e ela tomou a sessão do WhatsApp — provavelmente derrubando a aba antiga do Felipe, que depois clicou "Usar nesta janela". Se o grupo sumir, não abra outra aba do WhatsApp sem necessidade: confira primeiro se a aba antiga ainda existe.
  - Contato salvo/conta comercial: o cabeçalho do #main mostra o nome ("Barioni e Macedo"), não o número — a checagem só por dígitos dá TIMEOUT. Aceite também o cabeçalho com uma palavra do nome da empresa.
  - Na próxima execução, confira o histórico de Barioni & Macedo (send?phone sem text) antes de abrir com texto.
- 2026-11-24 (2ª execução, 08h56) — Barioni & Macedo já tinha saído às 08:50 (o Felipe enviou o rascunho; a empresa respondeu às 08:53 que vai salvar o contato): marquei contatado (5ª do dia). Ao abrir a próxima (Daniel Augusto do Amaral Carvalho), a aba caiu em "O WhatsApp está aberto em outra janela" e ficou assim por ~3 min: encerrei sem clicar, sem triagem (a das 08h53 já tinha rodado). Lição: quando a execução anterior do mesmo dia caiu em "outra janela" há poucos minutos, o Felipe está usando o WhatsApp na aba dele — abrir a minha aba toma a sessão dele e ele toma de volta. Nesse caso, faça só a conferência de histórico das pendentes e encerre cedo, avisando que ele pode seguir pela fila do painel.
- 2026-11-24 (continuação a pedido do Felipe, ~09h00–09h05) — completou 15 enviadas (Barioni, Daniel Augusto, Kasprzak, Karan, Bandini, Taila, Brizola, Oliveira, Deziderio, Pereira & Bienert, Borgo Reinert + as 4 de antes); mais 2 sem WhatsApp (Mitsuyo Stonoga, Kuhnen). Lições:
  - A queda "outra janela" coincidiu com a triagem que rodou às 08h46–08h53 (documentos `triagem`/`status` com 11:53Z). Com o Felipe presente pedindo para continuar, recarregar a URL (`navigate` com `force: true`) retoma a sessão sem clicar em nada.
  - O painel pode já ter marcado a empresa (Barioni apareceu `contatado` sozinha): no `set` recusado por já existir, leia o documento e só pule se já estiver contatado.
  - Varredura rápida pós-envio: ler as ~30 primeiras linhas do `#pane-side` e casar os 7 últimos dígitos dentro do JS achou as 2 respostas do dia (Karan e Barioni → futuro).
- 2026-11-26 (agendada 08h56 sem Chrome conectado; rodada às 08h59 a pedido do Felipe) — 15 enviadas em ~10 min, 1 sem WhatsApp (Gomes & Kloc). Mv Reis Advogados: `send?phone` duas vezes ficou na tela inicial, sem abrir conversa e sem aviso de "não está no WhatsApp" — não marquei (continua na fila). Lições:
  - Quando a conversa não abre nem aparece aviso (só a tela inicial do WhatsApp), tente 1 vez com espera de 8 s; se repetir, pule sem marcar e siga.
  - O `gen.py` local (fila_envio.json → browser_batch por empresa: navigate sem text `force:true` → wait 5 → JS que dá `throw` se houver mensagem/sem WhatsApp → navigate com url `force:true` → wait 6 → JS de espera) funcionou nas 16; o Felipe envia em <10 s.
  - Varredura logo depois: mapa últimos-8-dígitos→índice da lista em `window.__M` e `__scan(45)` (3 chamadas) leu ~730 linhas sem travar; só 2 respostas novas (de 24/11, depois da última triagem) — Daniel Augusto (sem interesse) e Deziderio (futuro).
- 2026-11-27 (agendada 08h55 sem Chrome e sem a pasta conectada; rodada às 09h33 a pedido do Felipe, tudo na nuvem com clone do GitHub) — 15 enviadas em ~12 min, 0 sem WhatsApp. Mv Reis Advogados de novo ficou na tela inicial (2º dia seguido): pulei sem marcar — convém marcar "pulada" à mão se repetir. Lições:
  - Aba nova do WhatsApp Web leva ~30 s ("Carregando suas conversas"): antes da 1ª empresa espere `#pane-side` existir; e mesmo depois o `#main` da conversa demora — o JS de conferência agora espera até 20 s pelo cabeçalho com os dígitos/nome antes de checar o histórico (sem isso deu NOMAIN falso).
  - Sem a pasta do computador, `envio.py`/`triagem.py` rodam direto do clone na nuvem (dados do painel baixados lá) — não precisa do shell do computador.
  - Varredura: na lista lateral, linha com não lidas tem "N mensagem(ns) não lida(s)" como 1ª linha do `innerText` — pule-a antes de pegar o nome (o número da empresa vem na linha seguinte).
  - Resposta "como conseguiu meu número particular?" (Marco Antonio Delattorre Toledo): classifiquei `contatado` com rascunho explicando a origem (cadastro público do CNPJ) e oferecendo parar.
- 2026-11-30 (agendada 08h55 sem Chrome e sem a pasta conectada; rodada às ~09h50 a pedido do Felipe, tudo na nuvem com clone do GitHub) — 15 enviadas em ~20 min, 1 sem WhatsApp (Mv Reis Advogados, 3º dia: desta vez o aviso "não está no WhatsApp" apareceu por instantes e sumiu — marquei "pulada"). Lições:
  - De Araujo & Miranda passou dos 4 min sem envio, mas o Felipe enviou o rascunho depois (09:58): a reconferência do histórico no fim (send?phone sem text) pegou e contou nas 15.
  - O aviso de número sem WhatsApp some sozinho em poucos segundos: o JS que checa `body.innerText` a cada 1 s pega; um `get_page_text` depois já não acha.
  - Varredura: conversas fixadas (ex.: "DOCS", terça-feira) ficam no topo do `#pane-side` com data antiga — não pare a rolagem na 1ª linha antiga; pare só depois de ~8 linhas antigas.
- 2026-12-01 (agendada 08h56; pasta do computador não conectada e o pedido de acesso não abriu — app desktop fechado; Chrome conectado) — tudo na nuvem com clone do GitHub. 15 enviadas em ~20 min (o Felipe chegou ~4 min depois da 1ª; depois enviou cada uma em <10 s), 0 sem WhatsApp. Pulei Alex Ribeiro, Fernando Jose Burgos e Advogados Associad (nome cortado no cadastro aparece truncado na mensagem). Lições:
  - Nome de empresa cortado no cadastro (ex.: termina em "Associad") deixa a mensagem estranha: pule e avise; convém o `envio.py` cortar só em palavra inteira.
  - Varredura: comparar só as conversas com horário hh:mm/"Ontem" depois da última triagem; 5 respostas de 30/11 chegaram depois da triagem das 10h10 (o Felipe já tinha agradecido — a prévia "boa semana" esconde a resposta). Colaco, Marquete & Zampier não apareceu na lista lateral até 19/11: ficou sem o padrão.
- 2026-12-02 (agendada 08h56; Chrome conectado; tudo na nuvem com clone do GitHub) — 12 enviadas, 1 sem WhatsApp (Marinho & Ferraz). Pulei Alex Ribeiro, Fernando Jose Burgos e Advogados Associad (nome truncado, 2º dia). O Felipe só começou a enviar ~15 min depois da 1ª (estava no celular); depois enviou cada uma em <10 s. Às ~09h18 a aba caiu em "outra janela" e voltou sozinha (ele recarregou); às ~09h23 caiu de novo e o meu grupo de abas sumiu (ele fechou a aba): parei sem abrir outra aba, na 13ª (Luciano Pereira Mewes, não aberta com texto). Lições:
  - Enquanto o Felipe não aparece, adiante a varredura (só lê o `#pane-side`, não mexe no `#main`) em vez de ficar só esperando.
  - Cada `navigate` com rascunho na caixa dá "Leave site? … unsaved changes lost": o rascunho some (não fica salvo na conversa). As 2 primeiras (Correia, Joanni) ele enviou mesmo assim antes da troca — a checagem de histórico (send?phone sem text) na volta é que pegou.
  - Lote único por empresa com o JS de checagem dando `throw` (HIST/SEMWA/OUTRA) seguiu funcionando; 2 JS de espera de 36 s num mesmo `browser_batch` (~75 s) não estourou.
- 2026-12-02 (continuação a pedido do Felipe, ~09h30–10h00) — **meta passou a 50/dia** (roteiro e `envio.py` atualizados). Completou 50 enviadas no dia em ~30 min (38 nesta continuação), mais 1 sem WhatsApp (Gastao Kost). O Felipe envia em <10 s; as poucas que passaram de 1 lote de espera saíram no 2º. Lições:
  - Para 50/dia, `fila --meta 80` dá folga para puladas; antes do meio-dia a saudação "Bom dia" vem certa — depois das 12h gere a fila de novo.
  - Depois do último envio, não navegue mais na aba sem necessidade: o "Leave site?" descarta também o que o Felipe estiver digitando numa resposta.
  - Bot de atendimento (ex.: Kovalhuk, "Direito de Saúde") responde na hora: é mensagem automática, não grava nada.
- 2026-12-02 (com o Felipe) — **perícia só para escritórios que atuam na área elétrica** (muitas respostas de escritórios de outras áreas). Fonte: DJEN (comunicaapi.pje.jus.br), publicações do TJPR (danos elétricos, oscilação, descarga, TOI, fotovoltaico, curto-circuito, choque, sobretensão) e TRT9 (eletricidade, choque, SEP, NR-10). Carga inicial: jun–dez/2026, ~4.400 publicações, 1.993 grupos de advogados → 39 escritórios do painel na coleção `pericia_alvo`. Lições:
  - O CNJ responde 403 para o GitHub Actions e a nuvem: só o Chrome do Felipe alcança. Limite de 20 consultas/minuto.
  - Nome do escritório × advogado: "Sociedade Individual" só casa pelo nome completo do advogado; sobrenomes de sócios ("Salata & Wippel") só se aparecem juntos na mesma publicação; nomes comuns ("Oliveira Lima", "Paula Souza", "Pinheiro") não casam. O `leads.py` agora guarda os sócios (pessoa física) dos escritórios de perícia — quando o painel tiver `socios`, o casamento pelo nome do sócio é o mais seguro.
  - Para carga grande, case no navegador (lista de candidatos no JS) e traga só os casados; `djen.py importar` aplica a mesma régua.
- 2026-12-03 (agendada ~08h56) — extensão do Chrome "não conectada" 2x (com 20 s de intervalo): notifiquei e encerrei antes de baixar dados.
- 2026-12-03 (continuação a pedido do Felipe, ~09h05–10h40, tudo na nuvem com clone do GitHub) — **50 enviadas**, 8 sem WhatsApp (Miguel e Miranda, Bellotto Correa, Vera Calil, Eletro Isocon, Max Digital, Sftrons, Need It Tech, Instal Flex). Puladas sem marcar: Escritorio de Advocacia Ivan Rogerio da Silva (a mensagem fica "o escritório Escritorio de Advocacia…") e Schossler & da Silva (conversa não abriu 2x, sem aviso). Triagem logo depois: 13 conversas com resposta. Lições:
  - Detector de envio: comparar o texto normalizado (`toLowerCase().normalize('NFD').replace(/[^a-z0-9]/g,'')`) com o nome da empresa normalizado; o `includes` cru falhou na 1ª (Leitner) mesmo com a mensagem na tela.
  - O aviso "não está no WhatsApp" some em ~5 s: rode o JS de checagem logo após o `navigate` (sem `wait`) e deixe o laço de 1 s esperar o cabeçalho (até 25 s); com `wait` 5 s antes, a Schossler deu NOMAIN.
  - Quando o Felipe troca para uma conversa pessoal na aba (cabeçalho ≠ empresa), parar e perguntar com AskUserQuestion funciona como pausa: a pergunta espera ele voltar. Não leia o conteúdo dessa conversa.
  - Nome que começa com "Escritorio de Advocacia" gera "o escritório Escritorio de…": convém o `envio.py` tirar esse prefixo do nome na mensagem.
  - Varredura: contas comerciais aparecem na lista lateral pelo nome (ex.: "Advocacia Renato Penteado"), não pelo número — confira os nomes das linhas recentes sem número; a maioria das respostas estava atrás da prévia "boa semana" do Felipe.
- 2026-12-04 (agendada) — extensão do Chrome "não conectada" 2x (com 20 s de intervalo): notifiquei e encerrei antes de baixar dados.
- 2026-12-04 (continuação a pedido do Felipe, ~09h10–09h45, tudo na nuvem com clone do GitHub) — DJEN de 03/12: 55 publicações, 1 escritório novo em `pericia_alvo` (Nunes da Silveira Advogados). **16 enviadas**, 0 sem WhatsApp. Pulei sem marcar: Escritorio de Advocacia Ivan Rogerio da Silva (prefixo no nome, 2º dia), Schossler & da Silva (conversa não abriu, 3º dia — convém marcar "pulada" à mão) e um MEI cujo nome no cadastro termina com o CPF (a mensagem levaria o número; 17º da fila). Na 17ª enviada (Meic, texto já na caixa) a aba foi para "Desconectando — Não feche esta janela"; não cliquei, perguntei e o Felipe mandou parar por hoje (sem varredura). Lições:
  - A 1ª ficou ~5 min esperando (o Felipe não estava na frente do Chrome): perguntar com AskUserQuestion ("me avise quando enviar") funcionou como pausa sem perder o rascunho; depois ele enviou cada uma em <10 s.
  - Nome curto (ex.: "Meic") casa por acaso dentro de outras palavras normalizadas: para o detector de envio use o trecho "a <nome> foi" normalizado.
  - Palavra do cabeçalho para conta comercial: evite termos genéricos (manutencao, instalacoes, eletrica…) — podem bater com o cabeçalho da conversa anterior.
  - `envio.py` deveria tirar da fila nome que termina com sequência longa de dígitos (CPF de MEI).

