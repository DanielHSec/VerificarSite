# Histórico

## 1.2.1

- Corrigidos sete casos da avaliação B nas regras de segmentação, homônimos geográficos, falsa central e oferta de trabalho.
- Testes dos sete casos na PWA offline. A [avaliação C](docs/avaliacao-c.md) reprovou o limite de risco alto nos controles legítimos. A primeira candidata ficou bloqueada.
- Corrigidos os 13 erros de C. Termos comerciais genéricos deixam de acusar palavras comuns. A análise distingue relatos de pagamentos, pedidos de acesso e cobranças com prazo.
- A [avaliação D](docs/avaliacao-d.md) passou com seis erros em 300 novos casos. O CI verifica as quatro amostras e a PWA instalada repete os 20 casos de B e C sem rede.

## 1.2.0

- Catálogo com fonte e data, escopo explícito e resultado neutro para texto sem confirmação.
- Segmentação de marcas, temas, situações de mensagem e leitura dos links sem rede.
- Idade e DNS opcionais no navegador. PWA, treino, guias e rotas em português e inglês.
- Contratos incompatíveis 2.0 e tools-2.0 com escopo e identificação.
- Após a [primeira reprovação](docs/avaliacao.md), correções para hospedagens, órgãos públicos e linguagem de cobrança. A [segunda avaliação](docs/avaliacao-b.md) registrou sete erros em 300 casos.

## 1.1.0

- Mensagens, Pix e QR, boleto, EML, denúncia manual, treino, variações de marca e CLI em lote.
- Cliente estático com análise lexical e esquema tools-1.0 independente.

## 1.0.0

- Calibração com 96 marcas, contexto separado, falhas essenciais e leitura parcial limitada.

- Removidos Selenium, ChromeDriver e o envio de URLs ao siteconfiavel.com.br.
- Análise local com transporte restrito, consulta DNS e RDAP, evidências de TLS, HTTP e HTML.
- CLI, interface Flask e contrato JSON comum.
