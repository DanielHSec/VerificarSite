# Ferramentas locais / Local tools

## Mensagem / Message

Cole até 32.000 caracteres. A página destaca vocabulário de pressão, urgência, dados e pagamentos e lista até dez links. A regra não interpreta negações. Escolha um link, confira o endereço e confirme a análise separadamente. Exemplo fictício em português e inglês.

Paste up to 32,000 characters. The page checks for pressure, urgency, data and payment terms. It cannot understand negation. Review up to ten links and confirm a separate analysis before any lookup.

- Urgente! Informe o CPF agora em https://conta.test.
- Urgent! Send your password now at https://account.test.

## Pix e QR / Pix and QR

Exemplo [estático fictício](../tests/fixtures/tools/static.txt). Cole um BR Code ASCII de até 1.024 caracteres ou leia um QR de Pix ou URL em PNG/JPEG de até 4 MiB, 4 megapixels e 4.096 px por lado. Confira o resultado antes de continuar. A página lê campos e CRC conforme o [manual do BCB](https://www.bcb.gov.br/content/estabilidadefinanceira/pix/Regulamento_Pix/II_ManualdePadroesparaIniciacaodoPix.pdf). Não consulta DICT nem abre a cobrança. Imagens são processadas com [jsQR 1.4.0](https://github.com/cozmo/jsQR) local, pacote npm minificado com Terser. Licença Apache 2.0 incluída. Não há câmera ou upload.

Use the linked fictional sample, paste up to 1,024 ASCII characters or select a PNG/JPEG containing a URL or Pix QR. Limits are 4 MiB, four megapixels and 4,096 px per side. Data and CRC are checked locally. No upload, DICT or dynamic lookup. Check the actual name and amount in your bank.
