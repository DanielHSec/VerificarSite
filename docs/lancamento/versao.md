# VerificarSite v1.0.0

Um link pode exibir a marca do banco à esquerda e conduzir a outro domínio. O VerificarSite destaca a parte registrável e explica cada indício, com peso, recomendação e fonte.

## Principais mudanças

- Motor local em Python com interface em português e inglês, CLI e API JSON versionada.
- Análise de URL, DNS, idade por RDAP, TLS, HTTP e formulários em HTML estático.
- Separação entre sinais de fraude e configuração técnica. Falhas reduzem a cobertura e ficam visíveis.
- Três demonstrações sintéticas, relatório para impressão e exportação em JSON.
- Transporte com verificação por salto e conexão ao IP autorizado. Implantação local opcional em Docker.

## Migração

O fluxo antigo com Selenium e siteconfiavel.com.br foi removido. Não são necessários Chrome, driver ou chaves para a análise padrão. O POST de formulário na raiz foi substituído por POST /api/v1/analises com JSON. Instale em ambiente virtual novo seguindo o [README](../../README.md).

## Limitações

A análise não comprova legitimidade e não processa JavaScript do site. Sites legítimos podem acionar alertas. Uma consulta real expõe o IP de saída e os dados da requisição ao destino. Antes de usar, leia a [metodologia](../metodologia.md) e o [modelo de ameaças](../threat-model.md).
