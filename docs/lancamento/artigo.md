# O que acontece entre conferir um domínio e abrir a conexão

Uma ferramenta que recebe um link suspeito enfrenta dois problemas diferentes. O primeiro é explicar o que há de estranho no endereço. O segundo começa quando a ferramenta decide consultar o destino usando a rede de quem a instalou.

Um link enviado por mensagem pode apontar para um serviço que só existe na rede local. Se o analisador aceitar esse destino, passa a fazer uma requisição em nome de outra pessoa. Essa classe de risco é conhecida como SSRF. No VerificarSite, ela mudou o desenho do cliente HTTP antes de qualquer regra sobre marcas ou pagamentos.

## A pergunta que o DNS não resolve sozinho

Imagine que o programa consulte o DNS, confira se o IP é público e entregue o nome original a uma biblioteca HTTP. Se essa biblioteca resolver o mesmo nome novamente, a segunda resposta pode ser diferente. O endereço aprovado na primeira etapa já não descreve necessariamente a conexão real. Esse intervalo é relevante para DNS rebinding.

A decisão foi separar o nome usado para identificar o serviço do endereço usado para abrir o socket. O cliente consulta A e AAAA e recusa todo o conjunto se encontrar um endereço proibido. Uma família sem registro é uma resposta válida. Uma consulta que expirou deixa uma parte desconhecida e impede a conexão.

Com o conjunto aprovado, o cliente passa um IP numérico ao socket. O nome original ainda é necessário no Host e na negociação TLS, inclusive para verificar se o certificado corresponde ao serviço. Desativar essa verificação por causa do uso do IP perderia uma proteção importante.

## Cada salto é uma nova decisão

Um servidor público pode devolver um redirecionamento. A autorização anterior vale apenas para a conexão que acabou de ocorrer. O cliente resolve o novo endereço relativo à URL anterior, repete a validação e impõe um limite de cinco saltos. Não transporta cookies entre eles.

A interface exibe a origem de cada resposta, sem reproduzir caminhos e parâmetros que possam conter identificadores. Se um salto for bloqueado, o relatório mantém as observações disponíveis e marca a parte restante como incompleta.

## O teste que importa

O teste de regressão simula um nome cuja resposta muda. A primeira conexão recebe um endereço autorizado. Na etapa seguinte, a resolução passa a indicar um destino interno. O teste verifica quantas vezes o transporte foi chamado e qual IP recebeu. Conferir somente o texto final da mensagem de erro seria insuficiente, porque uma conexão indevida poderia ter acontecido antes do erro.

Outro teste usa um servidor HTTP controlado. Só dentro desse teste o transporte é substituído por uma conexão ao servidor local. O produto não tem uma opção para liberar redes internas.

## Limites

Uma requisição GET pode registrar uma visita ou consumir um link temporário. Além disso, endereços públicos podem ser roteados internamente em redes específicas. Por isso a distribuição prioriza o uso local e a demonstração pública proposta contém apenas resultados gravados. Hospedar um analisador para terceiros exigiria isolamento de saída e controles operacionais próprios.

Para revisar a implementação, comece pelo [cliente](../../verificarsite/network.py), pela [matriz de testes](../ssrf.md) e pelo [guia de prevenção de SSRF da OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html).
