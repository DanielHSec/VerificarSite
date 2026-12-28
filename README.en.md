# VerificarSite

Paste a suspicious link to see evidence of potential scams in English or Brazilian Portuguese.

[Use in browser](https://danielhsec.github.io/VerificarSite/) · [Português](README.md) · [Scoring methodology](docs/metodologia.md) · [API contract](docs/openapi.yaml)

![Fictional message, selecting a link and inspecting risk evidence](docs/images/fluxo.gif)

**This branch is under evaluation.** The browser link and image below refer to v1.1.0. This GIF shows the candidate. Publication is blocked by [five false warnings among 75 legitimate URLs](docs/avaliacao.md). Text alone cannot confirm a sender or authorize a payment.

## Run the published image

```sh
docker run --rm --read-only --tmpfs /tmp -p 127.0.0.1:5000:5000 ghcr.io/danielhsec/verificarsite:v1.1.0
```

Open [127.0.0.1:5000](http://127.0.0.1:5000).

## Install from this checkout

From the project root, use Python 3.12 through 3.14 with PyPI access. On Linux or macOS with Bash, run the following command.

```bash
python -m venv .venv && .venv/bin/python -m pip install --require-hashes -r requirements.lock && .venv/bin/python -m pip install --no-deps . && .venv/bin/verificarsite-web
```

On Windows with PowerShell 7, use the executables in Scripts.

```powershell
python -m venv .venv && .\.venv\Scripts\python.exe -m pip install --require-hashes -r requirements.lock && .\.venv\Scripts\python.exe -m pip install --no-deps . && .\.venv\Scripts\verificarsite-web.exe
```

Alternatively, use Docker with port 5000 available.

```bash
docker build -t verificarsite . && docker run --rm --read-only --tmpfs /tmp -p 127.0.0.1:5000:5000 verificarsite
```

Open [127.0.0.1:5000](http://127.0.0.1:5000), select **EN**, then **Bank message** for a fictional report without external lookups. Stop with Ctrl+C. Avoid private or account recovery links.

## Example result

![Actual VerificarSite home screen with a URL field and three examples](docs/images/interface.png)

In a second terminal with the virtual environment activated, try an imitation on a reserved domain.

```bash
verificarsite --lang en https://nubank.pix-confirmacao.test
verificarsite --json https://nubank.pix-confirmacao.test
curl -H 'Content-Type: application/json' -d '{"url":"https://nubank.pix-confirmacao.test"}' http://127.0.0.1:5000/api/v1/analises
```

**High risk**. The registrable domain is `pix-confirmacao.test`. A brand appears in a subdomain (+40) with a Pix payment term (+25). Do not submit data or pay. Coverage is partial because reserved suffixes block network access. The recorded demo adds a simulated redirect and form.

| CLI exit | Meaning |
| --- | --- |
| 0 | No relevant signs found |
| 1 | Caution |
| 2 | Invalid URL or arguments |
| 3 | High risk |
| 4 | Inconclusive |
| 5 | Internal error |

For full URL analysis the CLI, API and exported JSON share a bilingual [2.0 schema](docs/report-v2.schema.json). Browser tools use a separate [tools-2.0 schema](docs/tools-v2.schema.json). DNS, time and content can change across requests.

An address may match the catalogue even with exit code 4. JSON retains the coverage failure, source and catalogue review date.

## What it checks

- [In your browser](docs/ferramentas.md), paste messages, Pix codes or payment slips, open QR images or .eml files, or practice with 20 scenarios. This candidate checks text and files locally. The optional [age and DNS lookup](docs/consulta.md) requires consent. Choose each link separately before a full local lookup.
- Review an editable report after a warning. Nothing is sent automatically. Local checks show the abuse contact when declared by RDAP.
- Run `verificarsite --batch list.txt --csv` or `--json` for up to 20 authorized URLs. For your own domain, `verificarsite --marca-propria minhaloja.test` illustrates the DNS check of up to three variants. Reserved .test names are never queried.

- Registrable domains using the Public Suffix List, punycode, selected homographs, brand spelling, Brazilian payment and parcel lures, IPs, ports, shorteners and credentials.
- DNS, RDAP age, TLS, redirects, headers, cookie attributes and security.txt contacts.
- Static HTML for password and card forms, meta refresh, hidden frames and brands in page titles.

Each finding includes evidence, applied weight, explanation, advice and a reference. The UI supports printing, JSON downloads and light and dark themes.

## Limitations

No verdict establishes legitimacy. The tool does not run target JavaScript, submit forms, test vulnerabilities, scan downloads or verify payment recipients. New sites may be legitimate. Scams can use valid HTTPS. See the [category results](docs/avaliacao.md) and [case comparison](docs/antes-depois.md).

## Architecture

Flask with Waitress and the CLI share the [engine](verificarsite/engine.py). [Validation](verificarsite/validation.py) separates parsing from connection approval. The [network client](verificarsite/network.py) centralizes DNS and GET. [Checks](verificarsite/checks) supply findings to [pure scoring rules](verificarsite/rules.py). The browser uses local HTML, CSS and JavaScript with no build step or database.

## Security and privacy

Review the detected type. The optional metadata action shares the registered domain and your IP with the registry and Google DNS. In the local app, review links before a full lookup. Exports can include payment data, links and names. Keep them private.

DNS resolvers receive names. RDAP registries receive the domain. Outside .br the engine downloads the IANA directory. Each destination and redirect sees the outbound IP and its own path and query. The user's browser never opens the target. No telemetry or persistent server history. Shell history can retain commands and exports contain domains.

Keep the local binding. Each hop validates public addresses and connects to a checked IP. Credentials and ports outside 80 and 443 prevent lookups. See the [threat model](docs/threat-model.md) and [security contact](SECURITY.md).

[Optional reputation](docs/metodologia.md#reputação-opcional) is off by default. Everything else works without keys.

## Contributing

Read [CONTRIBUTING](CONTRIBUTING.md), the [new check guide](docs/nova-verificacao.md), [code of conduct](CODE_OF_CONDUCT.md) and [roadmap](ROADMAP.md). To build the static client, see [Pages](docs/pages.md).

Daniel Abreu · [GitHub](https://github.com/DanielHSec) · [Contact](mailto:contato@danielhabreu.dev) · [MIT](LICENSE) · [Manrope (OFL)](verificarsite/static/Manrope-LICENSE.txt)
