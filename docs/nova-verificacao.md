# Como criar uma nova verificação

Vamos observar o idioma declarado no HTML. É uma informação técnica, sem peso de golpe. O exercício usa a página já coletada. Não é preciso abrir nenhuma conexão.

## 1. Escreva o teste

Acrescente em tests/test_engine.py e rode `python -m pytest -q tests/test_engine.py -k language`. A primeira execução deve falhar porque a regra ainda não existe.

```python
def test_html_language():
    page = Page(
        parse("escola.test"),
        200,
        {"content-type": ["text/html"]},
        b'<html lang="pt-BR"><title>Escola</title></html>',
    )
    item = next(f for f in content.inspect(page) if f.id == "language")
    assert item.evidence["pt"] == "pt-BR"
    assert item.weight == 0
```

## 2. Cadastre a regra

Em verificarsite/rules.py, após a definição de RULES, adicione uma entrada. A referência deve ser pública e fixa.

```python
RULES["language"] = Rule(
    "content",
    0,
    bi("Idioma declarado", "Declared language"),
    bi("O atributo lang indica o idioma.", "The lang attribute indicates language."),
    TECH,
    "https://html.spec.whatwg.org/multipage/dom.html#attr-lang",
)
```

## 3. Extraia só o necessário

Em verificarsite/checks/content.py, inclua `"language"` em CODES para que uma página indisponível diminua a cobertura. Em Parser.__init__, defina `self.language = ""`. Em handle_starttag, logo após a criação de `a`, capture um valor curto.

```python
if tag == "html" and not self.language:
    self.language = a.get("lang", "")[:32]
```

Inclua `finding("language", parser.language or NO),` na lista final de inspect. Uma página analisada sem atributo é diferente de uma página que não pôde ser consultada. O caminho de falha já usa CODES.

## 4. Confira o resultado

Acrescente testes para HTML sem idioma e para resposta não HTML. Gere os exemplos e a tabela com `python -m scripts.demos` e `python -m scripts.methodology`. Rode a suíte de [contribuição](../CONTRIBUTING.md). Verifique o mesmo item na tela, no JSON e na impressão. Antes de propor uma regra com peso, descreva o mecanismo de fraude, possíveis falsos positivos e o impacto na amostra.
