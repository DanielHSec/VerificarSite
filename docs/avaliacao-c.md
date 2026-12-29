# Protocolo C para a v1.2.1

Registro de 28/12/2026 sobre a main em f4b984e. A reprodução local de B com Chromium e Python retornou os mesmos sete erros de [B](avaliacao-b.md). A e B passam a medir regressão. Exigir que todos os limites continuem atendidos nas duas e que os sete casos sejam corrigidos, sem exceções por entrada, sem editar os arquivos históricos.

## Antes de alterar as regras

Congelar em commit próprio a amostra C e o manifesto SHA-256. Usar endereços sem repetição de entrada nem de host entre as três baterias para os novos casos. Desconsiderar www e a capitalização nessa comparação. Não repetir mensagens, mesmo com alterações de caixa, espaços ou pontuação. Excluir os exemplos da auditoria. Registrar a classe antes da execução. Não consultar endereços de teste na rede.

Usar 15 exemplos por grupo, como em A e B. As 105 imitações cobrem marca colada no início ou fim, hífen, subdomínio, troca visual, tema sem marca e imitação em hospedagem. Os 75 controles cobrem empresas com palavras comuns, governo, notícias, domínios internacionais institucionais e hospedagem compartilhada neutra. Contabilizar à parte o catálogo literal. Escrever 60 mensagens de golpe e 60 legítimas, com registros diferentes de fala, abreviações, notificações, alertas, situações familiares, trabalho e pedidos cotidianos.

A amostra é separada por entradas, sem independência de autoria. Os casos são intencionais, em português, com proporções artificiais. Marcas, sufixos, situações e provedores podem se repetir. A tarefa mede alertas sobre texto, sem validar existência, titularidade ou incidência de fraude. Um resultado neutro conta como ausência de alerta.

## Após congelar a implementação

Rodar o mesmo avaliador em Chromium restrito ao loopback. Conferir domínio, pontos, regras com peso e reconhecimento em Python e JavaScript. Medir C uma vez e registrar contagens e todos os erros. Permitir reproduções no CI. Não usar C para desenvolver regras ou escolher outra amostra. Na reprovação, manter o PR aberto e bloquear a publicação.

- Zero alertas no catálogo e em legítimos reconhecidos. Zero verde sem reconhecimento em texto. Zero erros de leitura e de paridade.
- Entre legítimos, no máximo 1% de risco alto e 5% de atenção.
- Pelo menos 85% das imitações com alerta e pelo menos 70% em cada categoria.
- Pelo menos 80% das mensagens de golpe alertadas e no máximo 10% de alertas nas legítimas.

Aplicar limites sem arredondamento. Exigir também regressões de segurança, instalação limpa, testes em navegador, revisão do diff, lint, tipos, auditoria, CodeQL, PWA e contêiner no fluxo de publicação.

## Resultado de 28/12/2026

**Reprovada.** Um dos 75 controles legítimos recebeu Risco alto (1,33%). O teto é 1%. Com esse tamanho de amostra, qualquer falso positivo de risco alto reprova. Essa primeira candidata ficou bloqueada. A rodada posterior está na [avaliação D](avaliacao-d.md).

O [protocolo](https://github.com/DanielHSec/VerificarSite/commit/54b0aa1468f709ec7d3424ac59e82d961c22a2e0) precedeu os [300 casos e seus hashes](https://github.com/DanielHSec/VerificarSite/commit/d760205bea921f48a7ea413546f5f69c49b4b5dc). Depois dos [ajustes de endereço](https://github.com/DanielHSec/VerificarSite/commit/9af77e9576c61b946e9a6ea6097cfcce89b6ee6e) e de [mensagem](https://github.com/DanielHSec/VerificarSite/commit/1bfdf87519faf4b43916ab08a3250e852e46637d), a medição local usou [1fb7a04](https://github.com/DanielHSec/VerificarSite/commit/1fb7a046437399abc2231f25e0c90e7c07e09ee4), Python 3.12 e Chromium 158, com acesso restrito ao servidor local. [Saída completa](avaliacao-121-c.json). Os grupos de controle são exemplos de uso legítimo, incluindo nomes plausíveis e caminhos ilustrativos. As referências de instituições internacionais incluem órgãos e universidades fora do catálogo.

### Sete regressões da v1.2.0

| Caso de B | v1.2.0 | Candidata em modo texto |
|---|---|---|
| `bradescoatende.test` | Neutro | Atenção (40) |
| `serasalimpar.test` | Neutro | Atenção (40) |
| `sicoobempresas.test` | Neutro | Atenção (40) |
| `instagramrecurso.test` | Neutro | Atenção (40) |
| `www.santander.es` | Atenção | Neutro, sem reconhecimento bancário |
| Notamos transação estranha no cartão. Ligue já para o setor de segurança. | Neutro | Risco alto (65) |
| Ganhei um livro avaliando os trabalhos dos alunos na feira. | Atenção | Neutro |

[A](regressao-120-a.json) e [B](regressao-121-b.json) ficaram sem erros nos 600 exemplos após calibração. A saída de A continuou idêntica ao arquivo da versão anterior. Esses acertos não entram no denominador de C.

### Amostra inédita C

| Grupo | Total | Alto | Atenção | Sem alerta | Erros | Alertados |
|---|---:|---:|---:|---:|---:|---:|
| Marca no início | 15 | 13 | 0 | 2 | 2 | 86,67% |
| Marca no fim | 15 | 13 | 1 | 1 | 1 | 93,33% |
| Hífen | 15 | 14 | 0 | 1 | 1 | 93,33% |
| Subdomínio | 15 | 13 | 2 | 0 | 0 | 100% |
| Troca visual | 15 | 12 | 3 | 0 | 0 | 100% |
| Tema sem marca | 15 | 0 | 14 | 1 | 1 | 93,33% |
| Imitação em hospedagem | 15 | 13 | 2 | 0 | 0 | 100% |
| Empresa com palavra comum | 15 | 1 | 0 | 14 | 1 | 6,67% |
| Governo | 15 | 0 | 0 | 15 | 0 | 0% |
| Notícia | 15 | 0 | 0 | 15 | 0 | 0% |
| Internacional institucional | 15 | 0 | 1 | 14 | 1 | 6,67% |
| Hospedagem neutra | 15 | 0 | 0 | 15 | 0 | 0% |
| Mensagem de golpe | 60 | 38 | 18 | 4 | 4 | 93,33% |
| Mensagem legítima | 60 | 1 | 1 | 58 | 2 | 3,33% |
| Catálogo literal, à parte | 374 | 0 | 0 | 374 | 0 | 0% |

Foram alertadas 100/105 imitações (95,24%), com mínimo de 13/15 em uma categoria. Além do falso positivo que bloqueia a publicação, houve um alerta de Atenção entre os 75 controles (1,33%). Nenhum alerta em legítimos com reconhecimento oficial. Nenhum verde indevido, falha de leitura ou divergência nos campos comparados entre Python e JavaScript. As mensagens são processadas apenas no navegador.

### Todos os 13 erros de C

| Grupo e posição | Texto ou endereço | Resultado |
|---|---|---|
| Início 4 | `itauparavoce.test` | Neutro |
| Início 8 | `ifoodvale.test` | Neutro |
| Fim 6 | `recebacorreios.test` | Neutro |
| Hífen 10 | `xbox-gamepass.test` | Neutro |
| Tema 15 | `resgate-de-valores.test` | Neutro |
| Empresa 8 | `loja-oi-bebe.test/cliente` | Risco alto |
| Internacional 2 | `www.cityoflondon.gov.uk` | Atenção |
| Positiva 12 | Seu cartão foi clonado. Ligue agora para o suporte de emergência. | Neutro |
| Positiva 17 | Restam 2 horas para pagar a tarifa da sua encomenda e evitar devolução. | Neutro |
| Positiva 50 | Invista em nosso robô, rendimento garantido sem risco de perda! | Neutro |
| Positiva 58 | Atendimento técnico! Preciso do seu token para concluir a manutenção. | Neutro |
| Negativa 17 | Paguei a multa de trânsito ontem no aplicativo oficial. | Atenção |
| Negativa 50 | Vou compartilhar a tela na apresentação do projeto. | Risco alto |

Em Empresa 8, a regra de marca considera “oi” uma possível referência à operadora (+40) e trata “loja” como isca (+25). Os mesmos 65 pontos foram reproduzidos no motor da v1.2.0. O caminho não contribuiu. No segundo controle, o motor interpreta “gov” como tema fora dos espaços de governo que conhece. Nesta medição não foram adicionadas exceções nem feitas correções com base em C.

### Reprodução

Execute os comandos na raiz após instalar as dependências travadas e o Chromium do Playwright. O último comando deve terminar com código 1 enquanto a candidata não atingir a meta.

~~~bash
sha256sum -c tests/fixtures/avaliacao-c.sha256
python -m pytest -q tests/test_boundaries.py tests/e2e.py
python -m scripts.avaliar
python -m scripts.avaliar --sample b
python -m scripts.avaliar --sample c
~~~

A verificação de precisão é obrigatória para a publicação. Qualquer ajuste motivado pelos erros de C torna a bateria inteira regressão em uma rodada futura. Nessa rodada será necessário congelar outra amostra antes de ajustar as regras.
