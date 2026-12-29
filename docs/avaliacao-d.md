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
