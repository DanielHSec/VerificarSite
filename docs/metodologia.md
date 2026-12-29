# Como interpretar uma análise

## Classificação

Os pesos são escolhas de projeto. As referências explicam formatos e mecanismos técnicos. Nenhuma delas certifica os pontos ou uma probabilidade de golpe. A política é determinística e fica em [rules.py](../verificarsite/rules.py).

| Condição | Resultado |
| --- | --- |
| Soma de 60 ou mais | Risco alto |
| Soma de 1 a 59 | Atenção |
| Soma zero e falha essencial | Inconclusivo |
| Soma zero sem falha essencial | Nenhum sinal relevante encontrado |

Só `sinal` soma pontos. `ok`, `informativo` e `falhou` valem zero. A configuração técnica nunca subtrai pontos. Uma falha não anula os sinais já observados. É possível perder um sinal desconhecido quando uma fonte fica indisponível. Por isso o relatório exibe a cobertura e os motivos. O denominador conta os achados emitidos naquela análise, incluindo falhas. Regras condicionais que não dispararam, consultas sem aplicação e reputação desativada não têm linhas próprias. Compare as evidências, não os denominadores.

A severidade de cada achado é informativa para peso zero, baixa de 1 a 19, média de 20 a 49 e alta a partir de 50. A soma pode ultrapassar 100. Os IDs de sinais de URL não se repetem na pontuação quando há novos saltos.

São essenciais A, AAAA, resposta HTTP, TLS quando aplicável, resposta do serviço de registro e análise de formulário sensível. A falta apenas da data em um registro recebido ou a leitura limitada a 1 MiB ficam como cobertura parcial. Os demais dados DNS, security.txt e a reputação são complementares. O relatório preserva indícios conhecidos mesmo quando há falhas. Na recusa de TLS, expiração segundo o relógio local, nome incorreto e certificado autoassinado recebem um alerta de conexão. Problemas de cadeia ou início de validade ficam informativos.

Mudança de domínio, título com marca, codificação, meta refresh e iframe oculto só pesam na presença de outro sinal de 25 pontos ou mais fora desse grupo e diferente de certificado. Grafia, homógrafo, mistura e marca compartilham o maior peso. O título não soma novamente quando a identidade já contou. A combinação de marca, domínio recente e formulário sensível acumula evidências distintas. Os pesos da tabela são máximos por regra.

## Como ler o endereço

Em `nubank.pix-confirmacao.test`, a parte registrável é `pix-confirmacao.test`. Quem controla esse nome pode criar o prefixo `nubank`. A [Public Suffix List](https://publicsuffix.org/) vem no pacote travado, incluindo sufixos privados. O domínio registrável por si só não identifica uma pessoa jurídica.

O [catálogo](../verificarsite/brands.json) tem 96 marcas. Cada URL em sources indica a própria página institucional ou de serviço. references acrescenta evidências de outros endereços da organização. A lista não é exaustiva. Verifique o titular antes de incluir novos domínios. Usamos até quatro palavras adjacentes e segmentação por programação dinâmica. Para uma marca interna, o prefixo e o sufixo devem ser inteiramente cobertos por palavras do vocabulário versionado. Marcas comuns exigem um termo no próprio domínio ou uma substituição visual qualificada. O caminho não reforça a marca. Tema sem marca pesa 40. Um domínio com menos de 30 dias acrescenta 20. Não há bônus por domínio oficial. Um formulário que envia dados para fora ainda merece atenção.

## Rede e conteúdo

A e AAAA vêm da resolução efetivamente usada para autorizar a primeira conexão. NS, MX, CAA, SPF, DMARC e DS são consultados a partir do domínio registrável. DS é uma observação de delegação, sem validação criptográfica local. O RDAP usa [Registro.br](https://www.registro.br/rdap/) para .br e o [catálogo da IANA](https://www.iana.org/assignments/rdap-dns/) para outros sufixos. Consulta o evento registration do objeto correspondente, em dias UTC completos. Uma data ausente, futura ou inválida gera falha.

Os saltos mostram apenas origem e status. O certificado e os cabeçalhos descrevem a última resposta. Cookies são contados por atributos. A presença de uma diretiva não garante que seja eficaz. O contato de segurança usa exclusivamente o caminho padronizado em HTTPS. Um 404 nesse caminho é ausência observada. Em HTTP, a verificação fica incompleta.

Respostas acima do limite preservam TLS, cabeçalhos e até 1 MiB de corpo descomprimido. O restante não entra na análise. HTTP 403 é tratado como bloqueio da leitura automática, sem tentativa de contorno. O parser lê HTML estático como UTF-8 com substituição. Considera base, action, formaction, associação por form e alguns nomes de campos de cartão. Não reproduz o DOM de todos os navegadores. Provedores de pagamento legítimos, logins federados, títulos jornalísticos e encurtadores podem disparar alertas.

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
| `registration_date` | registry | 0 | Menos de 30 dias sugere pouco histórico. Empresas novas também se enquadram. | [Fonte](https://www.registro.br/rdap/) |
| `theme` | url | 40 | O nome usa termos de benefícios, governo, taxas ou entregas fora de gov.br. Um serviço particular pode usar os mesmos termos. | [Fonte](https://publicsuffix.org/list/) |
| `similar` | dns | 0 | Somente a presença de servidores de nomes é observada. | [Fonte](https://www.rfc-editor.org/rfc/rfc1035) |
| `abuse` | registry | 0 | Endereço declarado para denúncias. Confirme no registro antes de enviar. | [Fonte](https://www.rfc-editor.org/rfc/rfc9083.html) |
| `certificate` | http | 25 | O TLS não confirmou a identidade do destino. Confira o relógio e a rede antes de atribuir a causa ao site. | [Fonte](https://www.rfc-editor.org/rfc/rfc9525) |
| `body` | http | 0 | O trecho recebido pode omitir formulários ou outros sinais. | [Fonte](https://www.rfc-editor.org/rfc/rfc9110) |
<!-- rules -->

## Validação reservada em 27/12/2026

Registro histórico da v1.1.0. Consulte a [primeira avaliação](avaliacao.md) e a [segunda avaliação](avaliacao-b.md).

Os arquivos em [tests/fixtures/calibration](../tests/fixtures/calibration) foram congelados antes das mudanças. A calibração tem 50 endereços legítimos e 50 imitações. O conjunto separado de validação contém outros 60 endereços legítimos e 60 imitações. Nenhuma URL exata se repete entre os conjuntos. Os nomes das marcas podem se repetir.

| Grupo | Risco alto | Atenção | Inconclusivo | Nenhum sinal relevante |
| --- | ---: | ---: | ---: | ---: |
| Calibração legítimos antes | 7 | 9 | 3 | 31 |
| Calibração legítimos depois | 0 | 0 | 0 | 50 |
| Calibração imitações antes | 18 | 4 | 0 | 28 |
| Calibração imitações depois | 42 | 3 | 0 | 5 |
| Validação legítimos | 0 | 2 | 0 | 58 |
| Validação imitações | 46 | 8 | 0 | 6 |

A taxa de Atenção nos legítimos foi 2/60 (3,33%). A sensibilidade para qualquer alerta nas imitações foi 54/60 (90%). Os falsos positivos foram santander.es e github.blog. As seis imitações perdidas não continham uma marca óbvia. Mantivemos os casos e os critérios após medir.

Use `python -m scripts.calibrate fit` e `python -m scripts.calibrate holdout`. As imitações são nomes fictícios em .test. As evidências da calibração representam em HTML mínimo os sinais relatados na auditoria. A validação usa um título neutro e não simula falhas de rede. Mede principalmente regras de endereço com conteúdo controlado. Não representa desempenho em tráfego real. O comando manual `python -m scripts.live` usa somente os legítimos, em série, com pausa de seis segundos, fora do CI. Revise a lista primeiro. Os servidores recebem as respectivas requisições.

A auditoria externa relatou 6 altos, 17 atenções, 16 inconclusivos e 6 sem sinais em 45 legítimos. A lista completa e as respostas originais não estavam disponíveis. Com apenas Office e o título Microsoft, reproduzimos Atenção em vez do risco alto relatado. Não extrapolamos o resultado dos 21 legítimos nomeados para o grupo de 45.

## Amostra sintética

A amostra lexical original de 32 endereços continua em [cases.json](../tests/fixtures/cases.json). Execute `python -m scripts.measure`. Após a mudança, houve 14 VP, zero FP, 16 VN e dois FN no limiar de um ponto. Com 60 pontos houve 13 VP, zero FP, 16 VN e três FN.

## Reputação opcional

Desligada por padrão. Somente para uso pessoal não comercial, com chave própria no ambiente do processo em `VT_API_KEY` e opção `VERIFICARSITE_VT=personal`. Não coloque a chave na URL, em um comando compartilhado ou no repositório. A consulta GET envia o domínio registrável ao VirusTotal, que pode incluí-lo em sua base comunitária. Não use com dados pessoais ou confidenciais. Não use a API pública em produtos comerciais ou rotinas empresariais.

Leia as [restrições da API](https://docs.virustotal.com/reference/public-vs-premium-api), os [termos](https://docs.virustotal.com/reference/getting-started) e o [aviso sobre indicadores](https://docs.virustotal.com/reference/domain-info). A cota pública consultada é de quatro pedidos por minuto e 500 por dia. Acompanhe a cota da conta. Não há repetição automática. HTTP 429 reduz a cobertura. A chave nunca acompanha a navegação até o site. O projeto não inclui credenciais.

## Contrato 2.0 e decisão no navegador

O [relatório](report-v2.schema.json) e as [ferramentas](tools-v2.schema.json) têm novos campos obrigatórios de escopo e reconhecimento. Os esquemas 1.0 ficam como referência histórica. O título mostra a identificação do catálogo antes da conclusão genérica quando não há pontos, mesmo com falhas. O campo verified registra a data de revisão da lista, sem atestar a titularidade presente de cada domínio. Cada salto precisa permanecer com a mesma marca. Uma cadeia incompleta, URL com credenciais ou espaço compartilhado listado impede esse reconhecimento. A lista de hospedagens é finita.

Sem rede, pontuação zero conserva unknown. O título muda conforme o que foi possível verificar. Um código que confere recebe instrução para verificar o recebedor. A consulta de metadados do Pages pode acrescentar idade e DNS, sem verificar o site. O serviço local continua responsável pela consulta completa. A identificação de um domínio não substitui a conferência do pedido.

| ID | Peso | Combinação ou evidência |
| --- | ---: | --- |
| relative | 65 | Mudança de número ou aparelho com pedido de ajuda ou dinheiro e contexto familiar ou equivalente |
| center | 65 | Transação, contestação e contato |
| parcel | 65 | Entrega, pendência ou taxa e solicitação |
| jobs | 45 | Vaga ou tarefa com pagamento fácil e mecanismo de recrutamento |
| prize | 45 | Suposto prêmio e solicitação de resgate |
| lock | 65 | Ameaça a uma conta com ação solicitada |
| traffic | 45 | Pendência de trânsito com ação ou ameaça |
| returns | 65 | Investimento com promessa de ganho certo ou rápido |
| support | 65 | Pedido de código, credencial ou acesso ao aparelho |
| phone, links, unread | 0 | Contatos declarados, quantidade e falha de leitura. [Orientação do CERT.br](https://cartilha.cert.br/fasciculos/golpes-evite-fraudes/) |
| link | variável | Maior pontuação lexical entre os links, uma única vez, além das situações de mensagem |
| pix.charset | 0 | Leitura tolerante de nome ou cidade com acento, cobertura parcial |
| pix.crc | 35 | Divergência CRC no código. [BCB](https://www.bcb.gov.br/content/estabilidadefinanceira/pix/Regulamento_Pix/II_ManualdePadroesparaIniciacaodoPix.pdf) |
| pix.dynamic | 0 | Sem consulta externa à cobrança, leitura parcial |
| boleto.dv | 40 | Uma ou mais divergências em dígitos. [FEBRABAN](https://portal.febraban.org.br/pagina/3425/33/pt-br/layout-febraban) e [BB](https://www.bb.com.br/docs/pub/emp/empl/dwn/Doc5175Bloqueto.pdf) |
| mail.reply | 25 | Domínio de resposta diferente do remetente |
| mail.path, mail.spf, mail.dkim, mail.dmarc, mail.limit | 0 | Retorno, resultados declarados e limite de anexos. [RFC 8601](https://www.rfc-editor.org/rfc/rfc8601.html) |

Cada regra de mensagem pontua uma vez. O vocabulário aparece em [readers.js](../verificarsite/static/readers.js). Linguagem preventiva e negações podem causar falsos positivos. Validade estrutural não confirma a origem. A pontuação do treino contabiliza acertos, sem relação com risco. Denúncia e lote reaproveitam os resultados.

## Avaliação atual

A [medição de 28/12/2026](avaliacao.md) usou 180 endereços e 120 mensagens, além de 374 endereços literais do catálogo. Foram 99/105 imitações alertadas e 5/75 legítimos com Atenção. A meta de até 5% falhou. Foram detectadas 49/60 mensagens de golpe e 1/60 mensagem legítima gerou alerta. Essas medidas não descrevem o desempenho na população. Consulte [todos os erros](avaliacao.md) e o [ensaio manual em nove endereços](antes-depois.md).

### Segunda avaliação em 28/12/2026

A primeira avaliação passou a ser regressão após a falha. O vocabulário 5 distingue conectores neutros de iscas. Os rótulos da hospedagem são excluídos antes de procurar a imitação, mantendo a análise do nome escolhido por quem publica. Nomes de órgãos públicos não competem com o namespace de governo brasileiro. A identificação do domínio não suprime evidências de TLS, de formulários ou de tentativas de imitar outros serviços. Mensagens distinguem conselhos de ameaças condicionais e pedidos de transferência de notificações de pagamento concluído.

A [segunda amostra e seus sete erros](avaliacao-b.md) mostram 101/105 imitações detectadas, com mínimo de 11/15 em uma categoria. Um dos 75 legítimos recebeu Atenção. Nenhum deles recebeu Risco alto. Houve alerta em 59/60 mensagens de golpe e 1/60 legítima. São cenários controlados. Não representam a probabilidade de um endereço ser legítimo.

### Primeira candidata à v1.2.1

O vocabulário 6 admite termos de atendimento, contestação, empresa e limpeza como conectores. Eles podem completar a segmentação de uma marca distintiva. Por si sós não somam o peso de isca nem bastam para acusar uma palavra comum.

Um nome geográfico do vocabulário, escrito exatamente na raiz sob sufixo de duas letras, com ou sem www e sem isca, deixa de pontuar só pela coincidência. A [prefeitura de Santander](https://contratacion.santander.es/organismos/1) exemplifica a ambiguidade. A regra não confere titularidade, não se estende a hospedagens listadas, grafias aproximadas ou outros subdomínios e pode deixar passar uma imitação sem outro indício. Certificado, formulários e demais sinais continuam independentes.

A falsa central inclui descrições de movimentação atípica associadas a um contato. Uma frase no passado com “ganhei” não basta para apontar remuneração por tarefa. Outros sinais da mesma mensagem continuam ativos.

Os sete casos de B passaram nos testes offline. A [avaliação C](avaliacao-c.md) mediu uma bateria separada. Houve 100/105 imitações alertadas e um falso positivo de risco alto em 75 controles. O resultado bloqueou o lançamento.

### v1.2.1 após a avaliação C

O vocabulário 7 separa a isca que aponta uma ação de palavras como “loja” e “cliente”. Um termo comercial genérico junto de uma marca que também é palavra comum já não basta para pontuar. Um pedido de senha, Pix ou desbloqueio no domínio ainda pode pesar. Novos conectores permitem segmentar construções como “para você”. O resgate de valores também pode ser um tema sem marca.

O sufixo britânico [gov.uk](https://www.gov.uk/guidance/check-if-your-organisation-can-get-a-govuk-domain-name) deixa de pontuar por conter “gov”. Isso não adiciona seus domínios ao catálogo. [Xbox](https://www.xbox.com/pt-BR/xbox-game-pass) entra como marca da Microsoft. Por precaução, o espaço compartilhado não recebe reconhecimento oficial automático.

A leitura de mensagens distingue pagamento já realizado de cobrança com prazo, reconhece pedidos de credenciais, combina cartão clonado com convite para ligar e identifica ofertas de investimento com garantia. Uma apresentação de trabalho por si só não indica suporte remoto.

Na [avaliação D](avaliacao-d.md), 102/105 imitações e 58/60 mensagens de golpe geraram alertas. Uma mensagem legítima gerou Risco alto. Nenhum dos 75 endereços legítimos ou 375 endereços literais do catálogo recebeu alerta.
