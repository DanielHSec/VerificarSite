# Revisão de distribuição

Em 27/12/2026, o fluxo de mensagem fictícia, escolha de link, análise em .test e relatório foi aberto em Chromium nas larguras 360 e 1440, em português e inglês. Conferimos cinco estados por combinação. Não houve largura excedente nem apontamentos automáticos do axe-core nas regras WCAG A e AA selecionadas. Isso não certifica conformidade nem testa todas as tecnologias assistivas. O [GIF](images/fluxo.gif) mostra o fluxo em português.

A revisão de código abrangeu o diff desde a v1.0.0, inclusive análise de entrada, caminhos de rede, DOM, formatos de arquivo, permissões de distribuição e licenças. O transporte de destinos permaneceu em network.py. As novas consultas usam apenas o resolvedor preexistente e o canal de abuso reutiliza os dados recebidos. O leitor EML descarta o corpo antes de preencher o campo, conservando declarações de anexo. Não identificamos pendência de severidade alta ou média na revisão. Veja os [riscos residuais](threat-model.md).

Para repetir o conjunto de testes a partir de um ambiente virtual limpo, instale o lock de desenvolvimento e Chromium. Os testes usam respostas controladas, sem consultas a imitações.

~~~bash
python -m pip install --require-hashes -r requirements-dev.lock
python -m playwright install chromium
ruff check . && ruff format --check . && mypy verificarsite
python -m pytest -q
python -m pytest -q tests/e2e.py
python -m scripts.calibrate holdout
~~~

O [workflow](../.github/workflows/python-checks.yml) também instala pelo primeiro comando do README, audita dependências, executa CodeQL e testa a imagem. Antes de criar uma tag, os jobs precisam passar no próprio merge. A verificação posterior usa um clone da tag, uma nova transferência do GHCR e comparação de arquivos do Pages.

## v1.2.0

O fluxo de Correios foi repetido no Chromium a 360 e 1440 px em PT e EN, com Enter e servidor local sob /VerificarSite/. As duas etapas exibiram risco alto e a próxima ação na primeira tela. Os controles de teclado, leitura em 200% e auditoria automática não substituem uma avaliação humana de acessibilidade. A instalação em Chrome para Linux no CI usa perfil temporário. Não há teste físico de recebimento de compartilhamento pelo Android.

Revisão do escopo do worker, origem de carregamento, limite do corpo, resposta sem cache do POST, lista de ativos, CSP e consultas explícitas. A versão do cache depende do conteúdo e o identificador da PWA inclui o caminho do projeto. O teste de instalação exige janela própria e as duas decisões offline. A aplicação depende da integridade da origem compartilhada no Pages. O funcionamento em um dispositivo sem worker ativo não é garantido.

Os dois conjuntos de avaliação são conferidos por hash. A amostra anterior continua na regressão e está separada dos novos denominadores. O transporte HTTP local não mudou nesta revisão. O CI no commit de distribuição deve concluir os testes antes de criar a tag. Após a publicação, o fluxo verifica o clone, a imagem baixada e os arquivos públicos, e repete o teste de instalação sobre o Pages.

Um ensaio adicional com axe-core 4.14.1 detectou que o nome acessível da troca de idioma não continha a sigla visível. Após a correção, o ensaio não encontrou violações nas regras A e AA selecionadas. Foram 36 combinações no Chromium, com início, mensagem e link, PT e EN, claro e escuro, 360 px e 1440 px, incluindo ampliação CSS de 200% a 1440 px. Não houve rolagem horizontal nesses estados. A verificação automática de contraste foi inconclusiva para glifos decorativos marcados com aria-hidden. É necessário testar com tecnologia assistiva real antes de qualquer declaração de conformidade.

## Candidata à v1.2.1

Em 28/12/2026, revisão do diff sobre f4b984e. As alterações de produto se limitam ao vocabulário, ao catálogo gerado e às regras lexicais e de mensagem. O texto continua limitado a 32 mil caracteres. As novas expressões usam alternativas delimitadas. O endereço do teste de homônimo é lido como texto. A regra não adiciona origem de rede nem concede reconhecimento. A interpretação de um nome geográfico sem contexto permanece uma limitação.

Sem mudança no transporte, no manifesto, no POST de compartilhamento, na CSP, nas dependências ou nas permissões de publicação. O teste da PWA repete as sete entradas com o navegador offline. A observação de sites reais mantém a lista fixa e é separada da avaliação. Não identifiquei falha de segurança alta ou média no diff. O bloqueio de precisão está documentado na [avaliação C](avaliacao-c.md).

No ambiente local passaram 256 testes Python, incluindo 59 em test_network.py, e 30 de navegador. O fluxo dos Correios em 360 e 1440 px, PT e EN, manteve os alertas de 130 e 65 pontos. As capturas de 360 px em português coincidiram byte por byte com [a mensagem](images/120/depois-msg360.png) e [o link](images/120/depois-url360.png) anteriores. Em 36 estados de interface, incluindo ampliação CSS de 200%, não houve rolagem horizontal ou violações nas regras automáticas selecionadas. O axe não determinou o contraste de glifos decorativos. O contraste mínimo calculado para eles foi 7,30 para 1. Não houve certificação de acessibilidade nem teste em celular físico.

## v1.2.1 após o bloqueio em C

Revisão de 29/12/2026. Conferidos o vocabulário compartilhado, o tratamento de nomes ambíguos, a correspondência de sufixos por rótulo, as novas expressões de mensagens e o fluxo offline. Os dados das amostras são analisados como texto. A medição bloqueia navegações externas. O teste instalado examina os 20 erros históricos de B e C após desligar a rede.

O fluxo de rede, o service worker, o manifesto, o compartilhamento por POST, a CSP, as dependências e as permissões permanecem iguais. A publicação passa a exigir também os hashes e a aprovação de D. A lista de versões permitidas inclui v1.2.1. Não identifiquei falha alta ou média no diff. Permanecem as limitações de classificação da [avaliação D](avaliacao-d.md).
