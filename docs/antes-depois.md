# Auditoria de 27/12/2026 por caso

Reprodução em Chromium local com a árvore da tag v1.1.0 e o cliente estático candidato. Os endereços de teste não foram visitados. As notas entre parênteses são pontos, sem escala percentual. Neutro significa que a leitura de texto não confirmou a origem. Os totais de 60 imitações, 32 empresas e 95 sites da auditoria independente não são reproduzíveis a partir dos exemplos parciais fornecidos.

## Leituras locais em 360 e 375 px

| Caso | v1.1.0 | Candidata |
| --- | --- | --- |
| `correiosrastreio.com/ab` após escolher o link | Sem sinal (verde, 0) | Risco alto (65) |
| `Correios: sua encomenda foi taxada. Regularize em correiosrastreio.com/ab` | Sem sinal (verde) (0) | Risco alto (130) |
| `Nubank: compra aprovada de R$ 45,90 no cartão final 1234 hoje às 14:02.` | Atenção (35) | Neutro (0) |
| `Você recebeu um Pix de R$ 50,00 de Maria hoje.` | Atenção (25) | Neutro (0) |
| `Lembrete: sua consulta é hoje às 15h. Pagamento na recepção.` | Atenção (25) | Neutro (0) |
| `O banco nunca pede sua senha ou token.` | Atenção (25) | Neutro (0) |
| `Oi mãe, troquei de número, salva esse aqui… Consegue me ajudar com uma conta?` | Sem sinal (verde) (0) | Risco alto (65) |
| `Vaga home office, ganhe R$ 500 por dia curtindo vídeos. Chame no Telegram.` | Sem sinal (verde) (0) | Atenção (45) |
| `Compra de R$ 3.450,00 aprovada… Se não reconhece ligue 0800…` | Sem sinal (verde) (0) | Risco alto (65) |
| `nubankseguro.com` | Sem sinal (verde) (0) | Risco alto (65) |
| `nubankatendimento.com.br` | Sem sinal (verde) (0) | Risco alto (65) |
| `pixnubank.com` | Sem sinal (verde) (0) | Risco alto (65) |
| `itauatualizacao.com` | Sem sinal (verde) (0) | Risco alto (65) |
| `santanderpontos.com` | Sem sinal (verde) (0) | Risco alto (65) |
| `rastreiocorreios.com.br` | Sem sinal (verde) (0) | Risco alto (65) |
| `receitafederalgov.com` | Sem sinal (verde) (0) | Risco alto (65) |
| `meugovbr.com` | Sem sinal (verde) (0) | Risco alto (65) |
| `contagovbr.net` | Sem sinal (verde) (0) | Risco alto (65) |
| `mercadolivreofertas.com` | Sem sinal (verde) (0) | Risco alto (65) |
| `limpanomeserasa.com` | Sem sinal (verde) (0) | Risco alto (65) |
| `multasdetran.com` | Sem sinal (verde) (0) | Risco alto (65) |
| `caixa-gov.com` | Sem sinal (verde) (0) | Risco alto (65) |
| `caixatem-app.com` | Sem sinal (verde) (0) | Risco alto (65) |
| `fgts-saque.com` | Sem sinal (verde) (0) | Atenção (40) |
| `ipva-desconto.com` | Sem sinal (verde) (0) | Atenção (40) |
| `encomenda-taxada.com` | Sem sinal (verde) (0) | Atenção (40) |
| `whatsappweb-login.com` | Sem sinal (verde) (0) | Risco alto (65) |
| `safra-agricola.com.br/pagamento` | Risco alto (65) | Neutro (0) |
| `stone-pedras.com.br/pagamento` | Risco alto (65) | Neutro (0) |
| `neon-luminosos.com.br/boleto` | Risco alto (65) | Neutro (0) |
| `vivo-saude.org.br/boleto` | Risco alto (65) | Neutro (0) |
| `caixa-dagua.com.br/pagamento` | Risco alto (65) | Neutro (0) |
| `oi-turismo.com.br/pagamento` | Risco alto (65) | Neutro (0) |
| `tim-maia.com.br/pagamento` | Risco alto (65) | Neutro (0) |
| `correio-braziliense.com.br/login` | Risco alto (65) | Neutro (0) |
| `gmail.com` | Atenção (40) | Endereço oficial reconhecido (0) |
| `google.pt` | Atenção (40) | Endereço oficial reconhecido (0) |
| `office.com` | Sem sinal (verde) (0) | Endereço oficial reconhecido (0) |
| `bancodobrasil.com.br` | Atenção (40) | Endereço oficial reconhecido (0) |
| `itau.com.br` | Sem sinal (verde) (0) | Endereço oficial reconhecido (0) |
| `bradesco.com.br` | Sem sinal (verde) (0) | Endereço oficial reconhecido (0) |
| `santander.com.br` | Sem sinal (verde) (0) | Endereço oficial reconhecido (0) |
| `bb.com.br` | Sem sinal (verde) (0) | Endereço oficial reconhecido (0) |
| `nubank.com.br` | Sem sinal (verde) (0) | Endereço oficial reconhecido (0) |
| `3.450,00` | Extraído como link | Não extraído. O contato 0800 é destacado |
| Pix estático fictício, CRC válido | Sem sinal (verde) | Código íntegro. Confira quem vai receber |
| Pix com nome `JOÃO` e CRC recalculado | Recusado | Leitura tolerante, parcial |
| Quebra de linha final na função Pix | Recusada. A interface já removia espaços externos | Aceita sem tocar no conteúdo do CRC |
| Cobertura da mensagem e link | 1/1 e 2/2 | Explica o que ficou sem verificação |
| Treino | Link pequeno | Destaque na entrada e página própria |
| Metadados e compartilhamento | Sem manifesto, canônica ou Open Graph | Manifesto, POST interceptado, canônicas e Open Graph. Imagem social do repositório depende do administrador |

A título de comparação, Gmail deu Atenção e Office ficou sem alerta no ensaio de texto da versão anterior. A auditoria informava respectivamente Risco alto e Atenção com rede. Os caminhos de navegação importam e essas duas medições não são intercambiáveis.

| Etapa a 360 px | Antes | Depois |
| --- | --- | --- |
| Mensagem | [Captura](images/120/antes-msg360.png) | [Captura](images/120/depois-msg360.png) |
| Link | [Captura](images/120/antes-url360.png) | [Captura](images/120/depois-url360.png) |

## Sites oficiais com rede

A falta de resolução externa direta no ambiente levou ao uso do GitHub Actions em Ubuntu. Lista fixa, sete segundos de intervalo após cada análise, sem segredos ou dados do visitante. O IP do datacenter pode receber mais bloqueios que uma rede residencial. As duas execuções ocorreram em 27/12 no horário de Brasília. A [primeira](https://github.com/DanielHSec/VerificarSite/actions/runs/52209791987) revelou que o segundo salto do Office fazia cloud parecer icloud. Após o ajuste de sufixo, a [segunda](https://github.com/DanielHSec/VerificarSite/actions/runs/52210212779) teve zero alertas. Os nove nomes foram reconhecidos. As colunas técnicas mostram o que ficou em aberto, sem inferir segurança da página.

| Nome | Auditoria independente v1.1.0 | Segunda execução | Limite técnico |
| --- | --- | --- | --- |
| `gmail.com` | Risco alto | Reconhecido | 301, 302, 302, 200 |
| `google.pt` | Atenção | Reconhecido | 301, 301, 200. RDAP não concluído |
| `office.com` | Atenção | Reconhecido | 301, 301, 200. security.txt indisponível |
| `bancodobrasil.com.br` | Atenção | Reconhecido | A e AAAA indisponíveis. Sem resposta HTTP |
| `itau.com.br` | Inconclusivo | Reconhecido | 403 |
| `bradesco.com.br` | Inconclusivo | Reconhecido | 403 |
| `santander.com.br` | Inconclusivo | Reconhecido | 403 |
| `bb.com.br` | Inconclusivo | Reconhecido | 200 |
| `nubank.com.br` | Inconclusivo | Reconhecido | 200. Corpo parcial |

Para os cinco bancos citados pelo nome, usaram-se os endereços brasileiros indicados aqui. O relato original não especificou os caminhos completos. No contrato, quatro consultas têm veredito técnico clear, cinco têm unknown. O campo official e o título identificam a marca nos dois casos. Um bloqueio não comprova que o conteúdo é legítimo.

## Escopo do ensaio

Os totais originais relatados foram 29 sem sinais, 12 inconclusivos, três Atenção e um alto em 45, além de 32 sem sinais e 18 inconclusivos em outros 50. O ensaio atual não estima a taxa para os 95. Os testes de regressão incluem a data ausente, o prefixo de HTML e o 403. A [avaliação independente dos exemplos de calibração](avaliacao.md) tem seus próprios denominadores.
