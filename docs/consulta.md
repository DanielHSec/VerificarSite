# Consulta opcional de metadados

No Pages, escolha um endereço e selecione **Consultar idade do domínio**. Leia os dois destinos e confirme **Consultar agora**. A aplicação envia somente o domínio registrável segundo a seção ICANN da PSL. Ambos os serviços veem o IP da conexão. Mesmo sem o caminho, o domínio pode ser sensível. Nenhum POST de análise, cookie, cabeçalho Referer ou consulta de imagem é necessário. O navegador pode transmitir a origem do Pages para CORS.

A consulta pede o evento de registro RDAP e um registro A. A data usa o relógio do dispositivo e a data declarada pelo registro. A idade não mede há quanto tempo o atual operador controla o nome. O DNS não identifica o autor da página. Nem a página nem os redirecionamentos são visitados pelo Pages.

## Fontes e restrições consultadas em 27/12/2026

- [Bootstrap da IANA](https://data.iana.org/rdap/dns.json) para seleção manual de destinos. Nenhum servidor informado por uma resposta é seguido em tempo de execução.
- [Registro.br](https://www.registro.br/rdap/) para .br. Documentação de acesso consultada, sem cota numérica pública identificada.
- [Verisign](https://www1.verisign.com/legal-center/rdap-terms/) para .com e .net e [Google Registry](https://www.registry.google/policies/rdap-terms/) para .app e .dev. Uso individual, sem consultas em massa.
- [Public Interest Registry](https://whois.pir.org/) para .org. Restrições a automação de alto volume e bloqueios temporários. Os termos encontrados são do serviço de consulta de registro. Não foi possível confirmar uma cota própria do endpoint RDAP.
- [Google DNS](https://developers.google.com/speed/public-dns/docs/doh/json) com EDNS client subnet zerado, [política de dados](https://developers.google.com/speed/public-dns/privacy) e [limites para provedores](https://developers.google.com/speed/public-dns/docs/isp). O parâmetro reduz a exposição a servidores autoritativos. O Google ainda recebe o IP do cliente.

Os seguintes limites são do aplicativo e não representam cotas garantidas pelos serviços. Um par de GETs por confirmação, seis segundos entre consultas por aba, 60 segundos após 429, 5,5 segundos de prazo e 256 KiB por resposta depois de descompactar. Sem repetição automática, proxy ou redirecionamento. CORS, ausência de A, data ausente ou inválida e falhas técnicas ficam na cobertura. As evidências anteriores permanecem. O navegador não guarda o resultado no cache do aplicativo.
