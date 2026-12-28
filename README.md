# VerificarSite

Cole um link suspeito para entender, com evidências em português ou inglês, por que ele pode ser um golpe.

[Usar no navegador](https://danielhsec.github.io/VerificarSite/) · [English](README.en.md) · [Como o risco é calculado](docs/metodologia.md) · [Contrato da API](docs/openapi.yaml)

![Mensagem fictícia, escolha de um link e evidências de risco](docs/images/fluxo.gif)

**Esta branch está em avaliação.** O link público e a imagem Docker abaixo correspondem à v1.1.0. O GIF mostra a candidata. A publicação está bloqueada por [cinco alertas em 75 endereços legítimos](docs/avaliacao.md). Uma leitura de texto não confirma o remetente nem autoriza um pagamento.

## Usar a imagem publicada

```sh
docker run --rm --read-only --tmpfs /tmp -p 127.0.0.1:5000:5000 ghcr.io/danielhsec/verificarsite:v1.1.0
```

Abra [127.0.0.1:5000](http://127.0.0.1:5000).

## Instalar pelo código desta branch

Na raiz do projeto, com Python 3.12 a 3.14 e acesso ao PyPI, execute em Linux ou macOS com Bash.

```bash
python -m venv .venv && .venv/bin/python -m pip install --require-hashes -r requirements.lock && .venv/bin/python -m pip install --no-deps . && .venv/bin/verificarsite-web
```

Em Windows com PowerShell 7, use a mesma sequência com os executáveis da pasta Scripts.

```powershell
python -m venv .venv && .\.venv\Scripts\python.exe -m pip install --require-hashes -r requirements.lock && .\.venv\Scripts\python.exe -m pip install --no-deps . && .\.venv\Scripts\verificarsite-web.exe
```

Ou use Docker a partir da raiz, com a porta 5000 livre.

```bash
docker build -t verificarsite . && docker run --rm --read-only --tmpfs /tmp -p 127.0.0.1:5000:5000 verificarsite
```

Abra [127.0.0.1:5000](http://127.0.0.1:5000) e escolha **Mensagem de banco** para explorar um relatório fictício sem consultar sites externos. Encerre com Ctrl+C. Não use links privados ou de recuperação de conta.

## Exemplo de resultado

![Tela inicial real do VerificarSite com campo de endereço e três exemplos](docs/images/interface.png)

Em outro terminal, com o ambiente virtual ativado, teste uma imitação em domínio reservado.

```bash
verificarsite https://nubank.pix-confirmacao.test
verificarsite --json https://nubank.pix-confirmacao.test
curl -H 'Content-Type: application/json' -d '{"url":"https://nubank.pix-confirmacao.test"}' http://127.0.0.1:5000/api/v1/analises
```

**Risco alto**. A parte registrável é `pix-confirmacao.test`. A marca aparece em um subdomínio (+40) ao lado de um pedido ligado ao Pix (+25). Não envie dados nem faça pagamentos. A cobertura é parcial porque o sufixo reservado bloqueia a rede. A demonstração gravada acrescenta um redirecionamento e um formulário simulados.

| Saída da CLI | Significado |
| --- | --- |
| 0 | Nenhum sinal relevante encontrado |
| 1 | Atenção |
| 2 | URL ou argumentos inválidos |
| 3 | Risco alto |
| 4 | Inconclusivo |
| 5 | Falha interna |

Use `--lang en` para ler em inglês. O relatório JSON de análise completa é bilíngue e segue o [esquema 2.0](docs/report-v2.schema.json) na CLI, API e exportação. As ferramentas sem rede usam o [esquema tools-2.0](docs/tools-v2.schema.json). Mudanças de DNS, data e conteúdo podem alterar consultas distintas.

Um endereço de catálogo pode ser reconhecido mesmo com saída 4. O JSON mantém a falha de cobertura, a fonte e a data da revisão da lista.

## O que verifica

- [No navegador](docs/ferramentas.md), cole mensagem, Pix ou boleto, abra QR ou arquivo .eml ou pratique com 20 situações. Nesta candidata, a leitura é local e a [consulta de idade e DNS](docs/consulta.md) exige confirmação. Escolha cada link antes da consulta completa na instalação local.
- Em alertas, revise um rascunho de denúncia sem envio automático. A análise local mostra o contato de abuso quando declarado pelo RDAP.
- Na CLI, use `verificarsite --lote lista.txt --csv` ou `--json` para até 20 URLs autorizadas. Para um domínio administrado por você, `verificarsite --marca-propria minhaloja.test` demonstra a consulta de até três variações por DNS. O sufixo .test não faz consultas externas.

- Domínio registrável pela Public Suffix List, punycode, alguns homógrafos, grafia de marcas, Pix, boleto, fatura, rastreio, IP, porta, encurtador e credenciais.
- DNS, idade pelo RDAP, TLS, redirecionamentos, cabeçalhos, atributos de cookies e contato em security.txt.
- HTML estático com formulários de senha ou cartão, redirecionamento por meta, iframes ocultos e marcas no título.

Cada achado inclui evidência, peso aplicado, explicação, recomendação e referência. A interface oferece impressão, JSON, temas claro e escuro.

## Limites

Nenhum resultado comprova legitimidade. A ferramenta não executa JavaScript do destino, envia formulários, testa vulnerabilidades, examina downloads nem verifica o beneficiário de um Pix. Sites novos podem ser legítimos. Uma página fraudulenta pode usar HTTPS válido. Veja os [erros por categoria](docs/avaliacao.md) e a [comparação por caso](docs/antes-depois.md).

## Arquitetura

Flask com Waitress e a CLI chamam [o motor](verificarsite/engine.py). A [validação](verificarsite/validation.py) separa a leitura da autorização de acesso. O [cliente de rede](verificarsite/network.py) centraliza DNS e GET. Os [módulos](verificarsite/checks) produzem achados e as [regras puras](verificarsite/rules.py) somam os pesos. O navegador usa HTML, CSS e JavaScript locais. Não há banco nem etapa de compilação da interface.

## Segurança e privacidade

Examine o tipo detectado. No Pages candidato, a confirmação de metadados compartilha o domínio registrável e seu IP com o serviço RDAP e o Google DNS. Na instalação local, confirme a análise do link ou de Minha marca. Os relatórios exportados podem conter dados de pagamento, links e nomes. Mantenha-os privados.

O resolvedor recebe nomes DNS. O registro RDAP recebe o domínio. Fora de .br, o motor busca o catálogo da IANA. Cada destino e redirecionamento vê o IP de saída e o respectivo caminho e parâmetros. O navegador do usuário não abre o site analisado. Não há telemetria ou histórico persistente no servidor. O shell pode guardar comandos e os arquivos exportados contêm domínios.

Mantenha o acesso em loopback. Cada conexão usa um IP público validado e verifica novamente o destino em cada salto. Credenciais e portas fora de 80 e 443 impedem a consulta. Leia o [modelo de ameaças](docs/threat-model.md) e o [canal de segurança](SECURITY.md).

A [reputação opcional](docs/metodologia.md#reputação-opcional) fica desligada por padrão. Não requer chave para as demais verificações.

## Como contribuir

Consulte [CONTRIBUTING](CONTRIBUTING.md), [como adicionar uma verificação](docs/nova-verificacao.md), [o código de conduta](CODE_OF_CONDUCT.md) e [o roteiro](ROADMAP.md). Para gerar o cliente estático, siga o [guia do Pages](docs/pages.md).

Daniel Abreu · [GitHub](https://github.com/DanielHSec) · [Contato](mailto:contato@danielhabreu.dev) · [MIT](LICENSE) · [Manrope (OFL)](verificarsite/static/Manrope-LICENSE.txt)
