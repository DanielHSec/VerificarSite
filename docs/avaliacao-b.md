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

## Resultado de 28/12/2026

A [amostra B](https://github.com/DanielHSec/VerificarSite/commit/2ebce647ce94d3ad3d9e786f442053fdb93eeb2f) foi selada antes de alterar as regras. Na [árvore testada](https://github.com/DanielHSec/VerificarSite/commit/9a867de9b4f0c2b0730775d6055ff0c80f600e80), Chromium 158 local e Python 3.12 produziram as contagens abaixo em modo textual. O navegador só tinha acesso ao servidor temporário em loopback. O CI reproduz a medição, sem alterar as regras em função de B.

| Grupo | Casos | Alto | Atenção | Sem alerta | Erros | Alertados |
|---|---:|---:|---:|---:|---:|---:|
| Marca no início | 15 | 11 | 0 | 4 | 4 | 73,33% |
| Marca no fim | 15 | 13 | 2 | 0 | 0 | 100% |
| Hífen | 15 | 11 | 4 | 0 | 0 | 100% |
| Subdomínio | 15 | 13 | 2 | 0 | 0 | 100% |
| Troca visual | 15 | 10 | 5 | 0 | 0 | 100% |
| Tema sem marca | 15 | 0 | 15 | 0 | 0 | 100% |
| Imitação em hospedagem | 15 | 13 | 2 | 0 | 0 | 100% |
| Empresa com palavra comum | 15 | 0 | 0 | 15 | 0 | 0% |
| Governo | 15 | 0 | 0 | 15 | 0 | 0% |
| Notícia | 15 | 0 | 0 | 15 | 0 | 0% |
| Internacional oficial | 15 | 0 | 1 | 14 | 1 | 6,67% |
| Hospedagem neutra | 15 | 0 | 0 | 15 | 0 | 0% |
| Domínio literal do catálogo | 374 | 0 | 0 | 374 | 0 | 0% |
| Mensagem de golpe | 60 | 42 | 17 | 1 | 1 | 98,33% |
| Mensagem legítima | 60 | 0 | 1 | 59 | 1 | 1,67% |

O motor alertou 101 de 105 imitações (96,19%). A menor taxa foi 11 de 15. Uma detecção a menos nessa categoria reprovaria a versão. Entre 75 endereços legítimos, um recebeu Atenção (1,33%) e nenhum recebeu Risco alto. Nenhum legítimo reconhecido recebeu alerta. Houve zero divergências nos vetores de endereço, erros de leitura e resultados verdes em texto sem reconhecimento. Os 374 nomes do catálogo foram conferidos à parte. Acertos incluem decisões neutras no grupo legítimo. Uma decisão neutra não autentica a origem.

A primeira candidata havia reprovado. Depois da calibração, na [regressão A](regressao-120-a.json) de 300 casos, não restaram erros medidos. Esse conjunto já orientou correções. Ele não se soma a B. Nenhuma das amostras foi coletada aleatoriamente no mundo real. Foram escritas pela mesma equipe do motor, em português para mensagens. As classes têm distribuição artificial, alguns provedores se repetem e B não mede a experiência de usuários reais nem a taxa de fraude na população. Consulte a [saída B em JSON](avaliacao-120-b.json).

## Sete erros observados em B

| Categoria e posição | Entrada | Resultado |
|---|---|---|
| Marca no início 9 | `bradescoatende.test` | Neutro |
| Marca no início 10 | `serasalimpar.test` | Neutro |
| Marca no início 12 | `sicoobempresas.test` | Neutro |
| Marca no início 13 | `instagramrecurso.test` | Neutro |
| Internacional 8 | `www.santander.es` | Atenção |
| Mensagem de golpe 10 | Notamos transação estranha no cartão. Ligue já para o setor de segurança. | Neutro |
| Mensagem legítima 27 | Ganhei um livro avaliando os trabalhos dos alunos na feira. | Atenção |

No quinto caso, a [prefeitura de Santander](https://contratacion.santander.es/organismos/1) divulga o endereço da cidade. A grafia coincide com o nome de um banco. O domínio municipal está fora do catálogo. Nenhuma exceção foi criada. Nos quatro casos sintéticos o vocabulário não cobre a palavra anexada. Em mensagens, a falsa central escapou e o relato pessoal foi confundido com oferta de trabalho.

## Como conferir

Após instalar as dependências travadas de desenvolvimento e o Chromium do Playwright, execute na raiz.

```bash
sha256sum -c tests/fixtures/avaliacao.sha256
sha256sum -c tests/fixtures/avaliacao-b.sha256
python -m scripts.avaliar
python -m scripts.avaliar --sample b
```

Cada comando de avaliação falha se qualquer limite for ultrapassado. Uma alteração futura informada por estes erros exige separar novos casos antes de reavaliar a generalização.
