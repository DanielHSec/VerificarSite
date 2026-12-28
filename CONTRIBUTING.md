# Como contribuir

Use Python 3.12, 3.13 ou 3.14. Crie um ambiente virtual, ative-o e execute na raiz.

```bash
python -m pip install --require-hashes -r requirements-dev.lock
python -m pip install --no-deps .
python -m pip check
ruff check .
ruff format --check .
mypy verificarsite
python -m pytest -q
python -m scripts.measure
```

Para testar o navegador, instale o Chromium uma vez com `python -m playwright install chromium`. Em Linux, as bibliotecas do sistema também precisam estar presentes. Rode `python -m pytest -q tests/e2e.py`. Para usar um Chromium já instalado, defina `CHROMIUM_PATH` com o caminho do executável. A instalação de dependências e a auditoria consultam serviços externos. Os testes usam apenas dados simulados, arquivos locais e loopback.

## Antes de abrir uma revisão

1. Descreva o caso com um domínio .test fictício. Remova chaves, identificadores, cookies e dados pessoais.
2. Crie uma branch e um teste que reproduza a situação. Procure regressões em sites legítimos e falhas de rede.
3. Preserve o limite de acesso em network.py e as mensagens em português e inglês. Evite bibliotecas novas sem justificativa.
4. Rode a suíte. Mudou regras ou exemplos? Rode `python -m scripts.methodology`, `python -m scripts.demos` e confira o diff da amostra. Não altere rótulos para obter números melhores.
5. Faça commits pequenos com prefixos como fix, feat, test ou docs. No PR, explique o impacto, as evidências e as limitações. Para falhas sensíveis use [SECURITY](SECURITY.md).

## Dependências

requirements.txt contém dependências diretas do produto. requirements-dev.in acrescenta ferramentas. Os arquivos lock incluem dependências transitivas e hashes. Após revisar uma atualização, regenere os dois com uv e confira o diff, inclusive a data da Public Suffix List.

```bash
uv pip compile --universal requirements.txt --generate-hashes -o requirements.lock
uv pip compile --universal requirements-dev.in --generate-hashes -o requirements-dev.lock
pip-audit --disable-pip --no-deps -r requirements.lock
```

[Guia para criar uma verificação](docs/nova-verificacao.md)
