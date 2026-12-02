---
name: prospeccao-pericia
description: Trilha de perícia da prospecção do Felipe — escritórios de advocacia (assistente técnico, laudo e parecer técnico em engenharia elétrica) e cadastro como perito nos tribunais. Use quando ele falar de perícia, laudo pericial, advogados, tribunal, quesitos ou responder a um escritório de advocacia.
---

# Perícia e assistência técnica (engenharia elétrica)

Contexto geral, painel e ciclo de aprendizado: skill `prospeccao-funil`.

## O que o Felipe oferece (só dentro da engenharia elétrica)

- Assistente técnico da parte (contratado pelo advogado): quesitos, acompanhamento da perícia, parecer técnico divergente, impugnação de laudo.
- Parecer/laudo técnico para instruir petição inicial ou contestação.
- Temas: dano elétrico em equipamentos (oscilação, queda, retorno de energia), incêndio de origem elétrica, acidente com instalação, instalação fora de norma (NBR 5410, NBR 14039, NBR 5419/SPDA, NR-10), usina solar que não gera o contratado ou com defeito, divergência de consumo, medição e TOI (Termo de Ocorrência e Inspeção) da concessionária, vício construtivo na parte elétrica.
- **Não oferecer** perícia de periculosidade ou insalubridade: pela CLT (art. 195) é exclusiva de engenheiro de segurança do trabalho ou médico do trabalho.

## Escritórios de advocacia (WhatsApp, trilha `pericia` no painel)

- Segmento `advocacia` (CNAE 6911-7/01) no `prospeccao.toml`, com os mesmos filtros (Simples, ME+, 10+ anos). Textos próprios em `[[mensagem]]` com `trilha = "pericia"`.
- Escritórios mais prováveis: consumidor, cível/securitário, imobiliário e empresarial. Trabalhista só para acidente/instalação, nunca periculosidade.
- **Desde 02/12/2026 a fila de perícia só vai para escritórios com processo na área elétrica** (coleção `pericia_alvo`, montada pelo `prospeccao/djen.py` a partir do Diário de Justiça Eletrônico): consumidor x Copel (danos elétricos, oscilação, TOI, solar), cível/incêndio (curto-circuito, choque), seguros (regresso) e trabalhista com eletricidade (NR-10, SEP, choque) — áreas escolhidas pelo Felipe. A mensagem continua sem citar periculosidade.
- Tom: formal-cordial, termos do meio jurídico (assistente técnico, quesitos, laudo pericial, perito do juízo, instruir a inicial). Nunca prometer resultado do processo.
- Na resposta: perguntar área de atuação do escritório e se há caso em andamento; propor uma conversa curta. Honorários de assistente técnico: por etapa (análise inicial, quesitos, acompanhamento da diligência, parecer), definidos com o Felipe antes de qualquer valor.

## Tribunais (cadastro de perito — não é por WhatsApp)

Juiz nomeia peritos a partir do cadastro eletrônico do tribunal (CPTEC, Resolução CNJ 233/2016). Contato comercial com vara ou tribunal não funciona e não é adequado. Passo a passo:

1. Reunir: currículo, diploma, certidão de registro e quitação do CREA-PR, comprovante de endereço, certidões negativas (cível e criminal), dados bancários, áreas de atuação (engenharia elétrica: instalações, SPDA, energia solar, danos elétricos).
2. Justiça Estadual: cadastro no CPTEC/cadastro de auxiliares da justiça do TJPR e do TJSC (portal de cada tribunal, área "Peritos" / "Auxiliares da Justiça").
3. Justiça do Trabalho: sistema AJ/JT (Resolução CSJT 247/2019) do TRT-9 (PR) e TRT-12 (SC). Lá só cabe perícia elétrica de acidente/instalação; periculosidade é de engenheiro do trabalho.
4. Justiça Federal: sistema AJG da Justiça Federal (TRF-4 para PR/SC/RS).
5. Atuar fora do PR: conferir se o CREA local exige visto antes de aceitar nomeação.
6. Cadastrado, manter certidões em dia; a nomeação chega pelo sistema/e-mail do tribunal.

## Lições aprendidas

<!-- Formato: - AAAA-MM-DD — lição. Evidência: ... [hipótese | confirmada] -->
- 2026-11-05 — Felipe decidiu oferecer laudo/perícia para escritórios de advocacia e tribunais, sempre dentro da área elétrica. Evidência: decisão do Felipe. [confirmada]
- 2026-12-02 — Felipe pediu para mandar perícia só a escritórios da área técnica dele (muitas respostas de escritórios de outras áreas). Filtro pelo DJEN (TJPR + TRT9). Evidência: pedido do Felipe. [confirmada]
