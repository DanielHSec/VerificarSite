# Avaliação D da candidata v1.2.1

## Protocolo registrado em 29/12/2026

A [primeira candidata](avaliacao-c.md) falhou no teto de risco alto para legítimos. Preservar os dados e o resultado dessa execução. A, B e C serão regressões obrigatórias. Antes de alterar as regras, congelar em commit próprio os arquivos de D e os respectivos SHA-256.

Manter 15 casos por grupo. As 105 imitações cobrem marca no início, fim, hífen, subdomínio, troca visual, tema sem marca e hospedagem. Os 75 legítimos incluem nomes comerciais com palavras ambíguas, governo, notícias, instituições ou marcas internacionais e hospedagem compartilhada. Incluir 60 mensagens de golpe e 60 do cotidiano, com pagamentos, notificações, linguagem informal, instruções preventivas, relatos de ações já realizadas e pedidos. Avaliar o catálogo literal à parte.

Os novos hosts serão únicos frente a A, B e C, sem diferenciar caixa ou www. Mensagens não se repetem mesmo normalizadas sem pontuação e espaços. Não reutilizar as entradas de auditoria. É uma amostra intencional de cenários escritos no projeto, independente por entrada, sem avaliador externo. Marcas, provedores e situações podem se repetir. O teste não confirma titulares, não visita imitações e não estima prevalência real.

## Decisão

Medir D uma única vez após congelar o motor. Usar o mesmo avaliador, sem rede externa, em Chromium com comparação de domínio registrável, pontuação, sinais e reconhecimento com Python para endereços. Publicar contagens por categoria e todos os erros. O CI deve reproduzir a avaliação. Não ajustar regras com base em D nesta rodada.

- Zero alertas em domínios do catálogo ou legítimos reconhecidos. Nenhum verde indevido, erro de leitura ou divergência de paridade.
- No máximo 1% dos endereços legítimos em risco alto e 5% em atenção.
- Detectar ao menos 85% das imitações e 70% em cada grupo.
- Alertar ao menos 80% das mensagens de golpe e no máximo 10% das legítimas.

Comparar as frações exatas, sem arredondar. Em caso de reprovação, deixar o PR aberto. Publicar somente após revisão de segurança e aprovação de todos os testes, incluindo regressões de rede, análise estática, dependências, instalação limpa, Docker, navegador e PWA no commit de distribuição.

## Resultado de 29/12/2026

**Aprovada com seis erros em 300 casos.** O [protocolo](https://github.com/DanielHSec/VerificarSite/commit/833f31264570a54a1e0bc49c46e68bbbf4e1fc7d) e a [amostra](https://github.com/DanielHSec/VerificarSite/commit/ea75fc8c5ad5e488c0a6dc990fc4c4315b0ac535) precedem as correções. A primeira medição usou o [motor congelado](https://github.com/DanielHSec/VerificarSite/commit/714b26e4a447d122b5a89297c240d2a1ae046db5). O CI repete a verificação. Consulte os [dados completos](avaliacao-121-d.json).

| Grupo | Casos | Risco alto | Atenção | Erros |
|---|---:|---:|---:|---:|
| Marca no início | 15 | 13 | 0 | 2 |
| Marca no fim | 15 | 14 | 0 | 1 |
| Hífen | 15 | 14 | 1 | 0 |
| Subdomínio | 15 | 15 | 0 | 0 |
| Troca visual | 15 | 12 | 3 | 0 |
| Tema sem marca | 15 | 0 | 15 | 0 |
| Imitação em hospedagem gratuita | 15 | 12 | 3 | 0 |
| Empresa com palavra comum | 15 | 0 | 0 | 0 |
| Governo | 15 | 0 | 0 | 0 |
| Notícia | 15 | 0 | 0 | 0 |
| Instituição ou marca internacional | 15 | 0 | 0 | 0 |
| Hospedagem legítima compartilhada | 15 | 0 | 0 | 0 |
| Catálogo literal, fora dos 300 casos | 375 | 0 | 0 | 0 |
| Mensagem de golpe | 60 | 40 | 18 | 2 |
| Mensagem legítima | 60 | 1 | 0 | 1 |

Houve alerta em 102/105 imitações (97,14%). O menor resultado foi 13/15 (86,67%) entre marcas no início. Nenhum dos 75 endereços legítimos recebeu alerta. Nas mensagens, a taxa de detecção foi 58/60 (96,67%) e a de falso positivo foi 1/60 (1,67%). Não houve verde indevido, erro de leitura ou divergência nos campos comparados entre os motores.

### Todos os erros de D

A coluna de posição começa em 1 dentro de cada grupo. As imitações são entradas fictícias. Inconclusivo significa que o texto não bastou para alertar.

| Grupo e posição | Entrada | Resultado observado |
|---|---|---|
| Marca no início 14 | `spotifyreative.test` | Inconclusivo |
| Marca no início 15 | `govbrrevisao.test` | Inconclusivo |
| Marca no fim 5 | `protocolocorreios.test` | Inconclusivo |
| Mensagem de golpe 2 | `Pai mudou meu número, anota aí. Faz uma transferência p mim que amanhã acerto.` | Inconclusivo |
| Mensagem de golpe 14 | `Alerta de transação fora do padrão. Fale com nosso gerente por este telefone.` | Inconclusivo |
| Mensagem legítima 58 | `Seu chamado de suporte foi encerrado, obrigado pelo contato.` | Risco alto |

Não houve ajuste após a medição. Uma próxima revisão dessas falhas precisa de uma nova amostra. Um alerta isolado não comprova fraude. Os percentuais descrevem esta bateria pequena e artificial.

### Regressões e sites oficiais

As três amostras anteriores somaram 900 casos sem erro nesta execução. Elas já orientaram correções e não medem generalização. Os sete erros de B e os treze de C também entraram no teste da PWA instalada sem rede.

Na [observação separada no GitHub Actions](https://github.com/DanielHSec/VerificarSite/actions/runs/52560999972), os nove domínios foram reconhecidos, todos com zero ponto. Quatro leituras terminaram sem sinal relevante e cinco foram inconclusivas. O IP do executor pode receber mais bloqueios que uma conexão residencial.

| Leitura | Domínios | Limite observado |
|---|---|---|
| Sem sinal relevante | `gmail.com`, `bb.com.br` | Sem falha indicada |
| Sem sinal relevante | `office.com`, `nubank.com.br` | Falha em security.txt e corpo parcial, respectivamente |
| Inconclusiva | `itau.com.br`, `bradesco.com.br`, `santander.com.br` | HTTP 403 |
| Inconclusiva | `google.pt` | Registro indisponível na leitura |
| Inconclusiva | `bancodobrasil.com.br` | Sem endereço DNS utilizável |

### Reprodução local

Com as dependências de desenvolvimento e o Chromium do Playwright instalados, execute na raiz do projeto.

```sh
sha256sum -c tests/fixtures/avaliacao-d.sha256
python -m scripts.avaliar --sample d
```
