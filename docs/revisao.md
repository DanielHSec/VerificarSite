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
