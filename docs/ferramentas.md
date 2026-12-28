# Ferramentas locais / Local tools

## Mensagem / Message

Cole até 32.000 caracteres. O leitor combina nove situações, lê o texto de até 80 links distintos e mostra os dez primeiros para revisão. Acima desse limite, divida a mensagem. A detecção de avisos preventivos e contatos é aproximada. Escolha um link, confira o endereço e confirme a análise separadamente. Exemplo fictício em português e inglês.

Paste up to 32,000 characters. The reader matches nine situations and checks the text of up to 80 distinct links. Longer lists must be split. Advice and negation can still be misread. Review up to ten links and confirm a separate analysis before any lookup.

- Urgente! Informe o CPF agora em https://conta.test.
- Urgent! Send your password now at https://account.test.

## Pix e QR / Pix and QR

Exemplo [estático fictício](../tests/fixtures/tools/static.txt). Cole um BR Code de até 1.024 caracteres ou leia um QR de Pix ou URL em PNG/JPEG de até 4 MiB, 4 megapixels e 4.096 px por lado. Confira o resultado antes de continuar. A página lê campos e CRC conforme o [manual do BCB](https://www.bcb.gov.br/content/estabilidadefinanceira/pix/Regulamento_Pix/II_ManualdePadroesparaIniciacaodoPix.pdf). Não consulta DICT nem abre a cobrança. Imagens são processadas com [jsQR 1.4.0](https://github.com/cozmo/jsQR) local, pacote npm minificado com Terser. Licença Apache 2.0 incluída. Não há câmera ou upload.

Use the linked fictional sample, paste up to 1,024 characters or select a PNG/JPEG containing a URL or Pix QR. Limits are 4 MiB, four megapixels and 4,096 px per side. Data and CRC are checked locally. No upload, DICT or dynamic lookup. Check the actual name and amount in your bank.

O leitor remove espaços e quebras externas e calcula o CRC sobre o conteúdo restante em UTF-8. O manual consultado não bastou para confirmar suporte universal a acentos. Nome e cidade com acentos latinos simples são lidos com aviso de compatibilidade. A confirmação do pagamento cabe ao banco.

## Boleto / Payment slip

Cole uma [linha fictícia](../tests/fixtures/tools/boletos.txt) de cada vez, até 100 caracteres. Com 47 dígitos, os três blocos usam módulo 10 e o conjunto usa módulo 11. O banco aparece pelo código, com nome quando disponível. O fator 1000 corresponde a 03/07/2000 e voltou em 22/02/2025. Mostramos os dois ciclos. Com 48 dígitos há quatro blocos e um dígito geral, com módulo 10 em 6/7 e 11 em 8/9. Valores de referência não são dinheiro. A arrecadação não permite inferir banco ou data universalmente. Confira no banco antes de pagar.

Paste one fictional line at a time, up to 100 characters. Bank slips (47 digits) have two possible date cycles. Collection slips (48 digits) can carry a reference instead of money and lack a universal bank or due date. Check recipient, amount and date with your bank before paying.

[BCB](https://www.bcb.gov.br/meubc/faqs/p/como-funciona-a-operacao-com-boleto) · [FEBRABAN, layout 8](https://portal.febraban.org.br/pagina/3425/33/pt-br/layout-febraban) · [Banco do Brasil](https://www.bb.com.br/docs/pub/emp/empl/dwn/Doc5175Bloqueto.pdf)

## E-mail / Email

Use o [EML fictício](../tests/fixtures/tools/test.eml) ou cole os cabeçalhos. Limites de 64 KiB por arquivo, 65.536 caracteres no campo, 32.768 nos cabeçalhos e 20 nomes de anexos. Compara domínios exatos de caixas simples, lê um único Authentication-Results e lista declarações Content-Disposition sem decodificar arquivos. Não é um parser MIME completo. Cabeçalhos duplicados ou complexos podem resultar em erro ou informação parcial. Confie somente no resultado do servidor do destinatário, conforme [RFC 8601](https://www.rfc-editor.org/rfc/rfc8601.html).

Use the sample or paste headers. Limits are 64 KiB per file, 65,536 characters, 32,768 header characters and 20 attachment names. Simple mailbox domains and one Authentication-Results field are compared. Only trust the recipient server. Attachment declarations can be spoofed or missed. Files are never decoded or opened.

## Denúncia / Reporting

Em um alerta como o de nubank-pix.test, abra Preparar denúncia. Revise até dez sinais e o contato de abuso quando declarado no RDAP. Verifique se o contato corresponde ao domínio relevante da cadeia. Remova dados pessoais do rascunho de até 4.096 caracteres. Copie somente depois de revisar. Sem envio automático.

On alerts such as nubank-pix.test, open Prepare a report. Verify the reported abuse contact for the relevant domain, remove personal details and copy manually. Up to ten signals and 4,096 characters. No automatic delivery. [CERT.br](https://cert.br/docs/notificacoes/)

## Golpe ou legítimo? / Scam or legitimate?

Vinte situações inteiramente fictícias. Decida, leia a justificativa e avance. Por exemplo, alguém pede o código de acesso por telefone. Interrompa a ligação. Cada acerto vale um ponto. Não há campo de entrada livre nem envio. Sair antes do fim descarta o progresso.

Decide on 20 fictional cases, such as a caller requesting your login code. Hang up. Feedback follows each choice. Each correct answer earns one point. Copy the final score manually. Exiting discards progress.

## Minha marca / My brand

Somente para domínio próprio registrável ASCII, até 253 caracteres, primeiro rótulo de 4 a 60 caracteres. Na instalação local escolha Minha marca ou use `verificarsite --marca-propria minhaloja.test`. O exemplo reservado não consulta DNS. Até três consultas NS em série separadas por um segundo. Não há conexão com os sites. Veja os registros nas evidências técnicas. Inconclusivo por definição.

For your own registrable domain only, up to 253 ASCII characters with a 4–60 character first label. Local only. Three NS checks at most, one second apart. Reserved samples are never queried. DNS alone cannot establish registration, availability or fraud.

## Lote / Batch

`verificarsite --lote lista.txt --csv` ou `verificarsite --batch lista.txt --json`. Use um arquivo UTF-8 com uma URL autorizada por linha, por exemplo loja.test e biblioteca.test. Até 20 linhas úteis, 2.048 caracteres por endereço e 45.000 bytes por arquivo. Duas análises simultâneas, na ordem original. Sem mensagens ou códigos de pagamento. JSON é o padrão. CSV omite caminhos, parâmetros e valores de formulários. Saídas 0 completo, 4 parcial, 2 entrada inválida.

Supply one authorized URL per line. UTF-8, 20 entries, 2,048 characters per URL, 45,000 bytes per file. Two concurrent analyses in input order. JSON by default or CSV without raw URLs. Exit 0 for complete processing, 4 for partial and 2 for invalid input.
