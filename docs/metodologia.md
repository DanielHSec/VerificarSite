# Como interpretar uma análise

## Classificação

Os pesos são escolhas de projeto. As referências explicam formatos e mecanismos técnicos. Nenhuma delas certifica os pontos ou uma probabilidade de golpe. A política é determinística e fica em [rules.py](../verificarsite/rules.py).

| Condição | Resultado |
| --- | --- |
| Soma de 60 ou mais | Risco alto |
| Soma de 1 a 59 | Atenção |
| Soma zero e alguma falha | Inconclusivo |
| Soma zero sem falhas | Nenhum sinal relevante encontrado |

Só `sinal` soma pontos. `ok`, `informativo` e `falhou` valem zero. A configuração técnica nunca subtrai pontos. Uma falha não anula os sinais já observados. É possível perder um sinal desconhecido quando uma fonte fica indisponível. Por isso o relatório exibe a cobertura e os motivos. O denominador conta os achados emitidos naquela análise, incluindo falhas. Regras condicionais que não dispararam, consultas sem aplicação e reputação desativada não têm linhas próprias. Compare as evidências, não os denominadores.

A severidade de cada achado é informativa para peso zero, baixa de 1 a 19, média de 20 a 49 e alta a partir de 50. A soma pode ultrapassar 100. Os IDs de sinais de URL não se repetem na pontuação quando há novos saltos.

## Como ler o endereço

Em `nubank.pix-confirmacao.test`, a parte registrável é `pix-confirmacao.test`. Quem controla esse nome pode criar o prefixo `nubank`. A [Public Suffix List](https://publicsuffix.org/) vem no pacote travado, incluindo sufixos privados. O domínio registrável por si só não identifica uma pessoa jurídica.

A [lista de marcas](../verificarsite/brands.json) usa os próprios endereços oficiais como fontes. Compara o host com a raiz ou subdomínios exatos. Fora deles, testa por ordem da lista a primeira correspondência de marca, homógrafo ou grafia próxima. Considera uma inserção, remoção, substituição ou transposição adjacente para marcas com ao menos cinco caracteres. O conjunto de caracteres semelhantes é parcial. Avalia mistura latina, grega e cirílica em cada rótulo. Punycode isolado é informativo.

Termos associados a marcas incluem Pix, boleto, fatura, rastreio e senha. O caminho participa da busca, mas não é incluído no relatório. Oito sequências percentuais ou uma codificação dupla acionam a regra de codificação. IP, portas diferentes de 80 e 443, encurtadores conhecidos e texto antes de @ têm regras próprias.

## Rede e conteúdo

A e AAAA vêm da resolução efetivamente usada para autorizar a primeira conexão. NS, MX, CAA, SPF, DMARC e DS são consultados a partir do domínio registrável. DS é uma observação de delegação, sem validação criptográfica local. O RDAP usa [Registro.br](https://www.registro.br/rdap/) para .br e o [catálogo da IANA](https://www.iana.org/assignments/rdap-dns/) para outros sufixos. Consulta o evento registration do objeto correspondente, em dias UTC completos. Uma data ausente, futura ou inválida gera falha.

Os saltos mostram apenas origem e status. O certificado e os cabeçalhos descrevem a última resposta. Cookies são contados por atributos. A presença de uma diretiva não garante que seja eficaz. O contato de segurança usa exclusivamente o caminho padronizado em HTTPS. Um 404 nesse caminho é ausência observada. Em HTTP, a verificação fica incompleta.

O parser lê HTML estático como UTF-8 com substituição. Considera base, action, formaction, associação por form e alguns nomes de campos de cartão. Não reproduz o DOM de todos os navegadores. Provedores de pagamento legítimos, logins federados, títulos jornalísticos e encurtadores podem disparar alertas.

## Catálogo de regras

Atualize com `python -m scripts.methodology`.

<!-- rules -->
| ID | Grupo | Peso | Interpretação | Referência |
| --- | --- | ---: | --- | --- |
| `credentials` | url | 45 | O destino vem depois de @. O prefixo pode disfarçá-lo. | [Fonte](https://url.spec.whatwg.org/) |
| `port` | url | 15 | Apenas 80 e 443 podem ser acessadas. | [Fonte](https://url.spec.whatwg.org/) |
| `idn` | url | 0 | A forma ASCII revela o punycode. Acentos também o utilizam. | [Fonte](https://www.unicode.org/reports/tr39/) |
| `registration` | registry | 20 | Menos de 30 dias sugere pouco histórico. Empresas novas também se enquadram. | [Fonte](https://www.registro.br/rdap/) |
| `tls` | hygiene | 0 | Quando disponível, veja protocolo, emissor, nomes e intervalo de validade em GMT. | [Fonte](https://www.rfc-editor.org/rfc/rfc9525) |
| `route` | http | 0 | Cada redirecionamento pode levar a outro operador. | [Fonte](https://www.rfc-editor.org/rfc/rfc9110) |
| `hsts` | hygiene | 0 | Uma política ativa pede ao navegador que prefira HTTPS. | [Fonte](https://owasp.org/www-project-secure-headers/) |
| `refresh` | content | 10 | A página pode mudar de destino depois de abrir. | [Fonte](https://html.spec.whatwg.org/multipage/forms.html) |
| `A` | dns | 0 | Endereços publicados no DNS. | [Fonte](https://www.rfc-editor.org/rfc/rfc1035) |
| `AAAA` | dns | 0 | Endereços publicados no DNS. | [Fonte](https://www.rfc-editor.org/rfc/rfc1035) |
| `ip` | url | 15 | Sem um nome, fica mais difícil conferir a organização. | [Fonte](https://url.spec.whatwg.org/) |
| `short` | url | 15 | Um encurtador esconde o destino na mensagem. | [Fonte](https://www.rfc-editor.org/rfc/rfc9110) |
| `encoded` | url | 10 | Sequências repetidas podem dificultar a leitura do caminho. | [Fonte](https://url.spec.whatwg.org/) |
| `mixed` | url | 25 | Letras de alfabetos diferentes podem ter a mesma aparência. | [Fonte](https://www.unicode.org/reports/tr39/) |
| `homograph` | url | 65 | O nome imita uma marca com caracteres visualmente semelhantes. | [Fonte](https://www.unicode.org/reports/tr39/) |
| `typo` | url | 40 | O nome difere de uma marca por uma edição ou troca de posição. | [Fonte](https://publicsuffix.org/list/) |
| `brand` | url | 40 | Qualquer pessoa pode incluir uma marca no próprio endereço. A lista de domínios oficiais é limitada. | [Fonte](https://publicsuffix.org/list/) |
| `lure` | url | 25 | O endereço usa uma marca não confirmada junto a um termo de pagamento, acesso ou entrega. | [Fonte](https://publicsuffix.org/list/) |
| `changed` | http | 10 | O domínio registrável mudou. Isso também ocorre em logins legítimos. | [Fonte](https://www.rfc-editor.org/rfc/rfc9110) |
| `downgrade` | http | 25 | A conexão seguinte perdeu a proteção do HTTPS. | [Fonte](https://www.rfc-editor.org/rfc/rfc9110) |
| `sensitive` | content | 65 | Senha ou cartão pode ser enviado por HTTP ou para outro domínio. Provedores de pagamento também podem ser externos. | [Fonte](https://html.spec.whatwg.org/multipage/forms.html) |
| `hidden` | content | 10 | Uma página invisível pode carregar conteúdo adicional, inclusive serviços legítimos. | [Fonte](https://html.spec.whatwg.org/multipage/forms.html) |
| `title` | content | 20 | O título cita uma marca fora da lista de endereços reconhecidos. Pode ser uma notícia. | [Fonte](https://publicsuffix.org/list/) |
| `security` | hygiene | 0 | O arquivo security.txt pode indicar onde comunicar falhas. | [Fonte](https://www.rfc-editor.org/rfc/rfc9116) |
| `reputation` | reputation | 45 | As detecções vêm de terceiros. A ausência delas não garante legitimidade. | [Fonte](https://docs.virustotal.com/reference/domain-info) |
| `csp` | hygiene | 0 | Restringe recursos da página. | [Fonte](https://owasp.org/www-project-secure-headers/) |
| `framing` | hygiene | 0 | Pode limitar a inclusão em outras páginas. | [Fonte](https://owasp.org/www-project-secure-headers/) |
| `nosniff` | hygiene | 0 | nosniff restringe a interpretação de tipos. | [Fonte](https://owasp.org/www-project-secure-headers/) |
| `referrer` | hygiene | 0 | Controla o envio da origem ao navegar. | [Fonte](https://owasp.org/www-project-secure-headers/) |
| `cookies` | hygiene | 0 | Contagem de atributos, sem nomes ou valores. | [Fonte](https://owasp.org/www-project-secure-headers/) |
| `NS` | dns | 0 | Servidores de nomes. | [Fonte](https://www.rfc-editor.org/rfc/rfc1035) |
| `MX` | dns | 0 | Servidores de e-mail. | [Fonte](https://www.rfc-editor.org/rfc/rfc1035) |
| `CAA` | dns | 0 | Autoridades certificadoras indicadas. | [Fonte](https://www.rfc-editor.org/rfc/rfc8659) |
| `SPF` | dns | 0 | Política de envio de e-mail. | [Fonte](https://www.rfc-editor.org/rfc/rfc7208) |
| `DMARC` | dns | 0 | Política de autenticação de mensagens. | [Fonte](https://www.rfc-editor.org/rfc/rfc7489) |
| `DNSSEC` | dns | 0 | Registro DS observado. Não valida a cadeia. | [Fonte](https://www.rfc-editor.org/rfc/rfc4034) |
<!-- rules -->

## Amostra sintética

Execute `python -m scripts.measure` na raiz. A [amostra](../tests/fixtures/cases.json) contém 16 casos rotulados como legítimos e 16 maliciosos, todos em .test. O rótulo descreve uma situação fictícia.

| Limiar lexical | VP | FP | VN | FN |
| --- | ---: | ---: | ---: | ---: |
| Qualquer alerta, 1 ponto | 14 | 1 | 15 | 2 |
| Risco alto, 60 pontos | 13 | 0 | 16 | 3 |

No primeiro limiar, `blog.apple.test` é um alerta indevido e `minha-entrega.test` e `conta-bloqueada.test` passam sem alerta. No segundo, a grafia `nuubank.test` também fica abaixo do corte. Os casos foram escritos para exercitar regras conhecidas. Não são independentes, aleatórios ou representativos de mensagens reais. Não medem a qualidade de RDAP, TLS, HTML ou reputação.

## Reputação opcional

Desligada por padrão. Somente para uso pessoal não comercial, com chave própria no ambiente do processo em `VT_API_KEY` e opção `VERIFICARSITE_VT=personal`. Não coloque a chave na URL, em um comando compartilhado ou no repositório. A consulta GET envia o domínio registrável ao VirusTotal, que pode incluí-lo em sua base comunitária. Não use com dados pessoais ou confidenciais. Não use a API pública em produtos comerciais ou rotinas empresariais.

Leia as [restrições da API](https://docs.virustotal.com/reference/public-vs-premium-api), os [termos](https://docs.virustotal.com/reference/getting-started) e o [aviso sobre indicadores](https://docs.virustotal.com/reference/domain-info). A cota pública consultada é de quatro pedidos por minuto e 500 por dia. Acompanhe a cota da conta. Não há repetição automática. HTTP 429 reduz a cobertura. A chave nunca acompanha a navegação até o site. O projeto não inclui credenciais.
