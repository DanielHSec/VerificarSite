# VerificarSite

Paste a suspicious link to see evidence of potential scams in English or Brazilian Portuguese.

![Actual VerificarSite home screen with a URL field and three examples](docs/images/interface.png)

[Português](README.md) · [Scoring methodology](docs/metodologia.md) · [API contract](docs/openapi.yaml)

## Quick start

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

The CLI, API and exported JSON share a bilingual [1.0 schema](docs/report-v1.schema.json). DNS, time and content can change across requests.

## What it checks

- Registrable domains using the Public Suffix List, punycode, selected homographs, brand spelling, Brazilian payment and parcel lures, IPs, ports, shorteners and credentials.
- DNS, RDAP age, TLS, redirects, headers, cookie attributes and security.txt contacts.
- Static HTML for password and card forms, meta refresh, hidden frames and brands in page titles.

Each finding includes evidence, applied weight, explanation, advice and a reference. The UI supports printing, JSON downloads and light and dark themes.

## Limitations

No verdict establishes legitimacy. The tool does not run target JavaScript, submit forms, test vulnerabilities, scan downloads or verify payment recipients. New sites may be legitimate. Scams can use valid HTTPS. The [synthetic sample](docs/metodologia.md#validação-reservada-em-27122026) mainly evaluates URL rules under controlled conditions.

## Architecture

Flask with Waitress and the CLI share the [engine](verificarsite/engine.py). [Validation](verificarsite/validation.py) separates parsing from connection approval. The [network client](verificarsite/network.py) centralizes DNS and GET. [Checks](verificarsite/checks) supply findings to [pure scoring rules](verificarsite/rules.py). The browser uses local HTML, CSS and JavaScript with no build step or database.

## Security and privacy

DNS resolvers receive names. RDAP registries receive the domain. Outside .br the engine downloads the IANA directory. Each destination and redirect sees the outbound IP and its own path and query. The user's browser never opens the target. No telemetry or persistent server history. Shell history can retain commands and exports contain domains.

Keep the local binding. Each hop validates public addresses and connects to a checked IP. Credentials and ports outside 80 and 443 prevent lookups. See the [threat model](docs/threat-model.md) and [security contact](SECURITY.md).

[Optional reputation](docs/metodologia.md#reputação-opcional) is off by default. Everything else works without keys.

## Contributing

Read [CONTRIBUTING](CONTRIBUTING.md), the [new check guide](docs/nova-verificacao.md), [code of conduct](CODE_OF_CONDUCT.md) and [roadmap](ROADMAP.md). To build the static examples, see [Pages](docs/pages.md).

Daniel Abreu · [GitHub](https://github.com/DanielHSec) · [Contact](mailto:contato@danielhabreu.dev) · [MIT](LICENSE) · [Manrope (OFL)](verificarsite/static/Manrope-LICENSE.txt)
