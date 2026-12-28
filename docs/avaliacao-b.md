# Segunda avaliação da v1.2.0

Registro de 28/12/2026, antes de corrigir a primeira candidata.

A [avaliação A](avaliacao.md) falhou com cinco alertas em 75 endereços legítimos. Seus dados e resultados permanecem registrados. Toda a amostra A passa a ser calibração. O CI continuará exigindo os mesmos limites em A, além de testar cada erro conhecido. Um resultado posterior em A mede regressão, não generalização.

## Protocolo B

Congelar outra bateria em commit separado e conferir os hashes antes de medir. Manter os mesmos grupos, denominadores e limites de A, com 15 endereços por grupo, 60 mensagens positivas e 60 negativas. Não reutilizar entradas de A nem os exemplos de auditoria. Variar os serviços, a posição das marcas, os formatos de isca, os sufixos, os órgãos públicos e os provedores. Incluir aviso preventivo, gírias, erros de digitação, números, conversas familiares, solicitações e notificações. Não navegar para endereços sintéticos ou compartilhados. A amostra é intencional e criada no projeto, sem avaliador externo.

- Zero alerta no catálogo literal e em endereços legítimos reconhecidos como oficiais.
- No máximo 1% alto e 5% atenção entre os 75 legítimos.
- Ao menos 85% das 105 imitações e 70% em cada grupo.
- Ao menos 80% das mensagens fraudulentas e no máximo 10% das legítimas alertadas.
- Nenhum verde em texto sem reconhecimento, erro de leitura ou divergência de paridade nos campos medidos.

Usar o mesmo cálculo sem arredondar, Chromium isolado, comparação com Python e catálogo à parte. Medir B uma única vez ao final do desenvolvimento. Publicar contagens e erros, reproduzir a medição no CI sem ajustar as regras. Se houver falha, manter os PRs abertos e bloquear a publicação. Nenhuma troca de amostra dentro da rodada. As consultas remotas em domínios oficiais são observações complementares.
