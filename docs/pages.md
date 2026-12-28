# Ferramentas estáticas

[Abra o Pages](https://danielhsec.github.io/VerificarSite/). O endereço é lido como texto, sem DNS, RDAP, TLS ou acesso à página. Para consultar o destino, rode a instalação local. Mensagem, Pix e QR, boleto, e-mail e treino também funcionam no navegador. A ferramenta de domínio próprio e a CLI não fazem parte do serviço estático.

Em uma pasta de distribuição limpa, depois de instalar as dependências, execute na raiz.

```bash
python -m scripts.demos
python -m scripts.pages
python -m http.server --bind 127.0.0.1 --directory dist/pages 8000
```

Abra [127.0.0.1:8000](http://127.0.0.1:8000). O workflow publica somente dist/pages. O provedor recebe requisições dos arquivos estáticos. A interface não inclui dados colados nessas requisições. Ao clicar em uma fonte externa, o navegador visita o site escolhido.

## Decisão de arquitetura

Com os arquivos em disco, uma inicialização local do Pyodide 314.0.8 em Node levou cerca de 1,75 s. O runtime (WASM, asm.mjs, biblioteca padrão, carregador MJS e lock) ocupou 13.530.536 bytes antes de dependências do motor. Usá-lo sob demanda evitaria a segunda implementação lexical, mas exigiria manter wheels e uma fronteira entre código com rede e código sem rede.

Escolhemos JS. Na medição inicial desta versão, o catálogo, o decodificador IDN e a regra lexical ocuparam 204.624 bytes antes de compressão. Com fontes em memória, inicializar em um contexto novo de Node e analisar nubank-pix.test levou cerca de 21 ms. São observações únicas de operações diferentes, sem transferência, não uma estimativa de desempenho em celulares.

O gerador importa pesos, textos, marcas, variantes, alfabetos e Public Suffix List do Python. O CI compara domínio, IDs pontuados e soma nos 252 vetores de endereço. Navegadores usam o parser WHATWG e podem divergir na normalização de entradas fora dessa amostra. Somente o Python autoriza conexões. A cópia de punycode.js 2.3.1 foi reduzida à decodificação com Terser e conserva a licença MIT ao lado do arquivo. A lista de sufixos procede de [publicsuffix.org](https://publicsuffix.org/list/), sob [MPL 2.0](https://mozilla.org/MPL/2.0/).

Hospedar o motor de rede exigiria isolamento de saída, limites contra abuso, gestão de chaves, resposta a incidentes e orçamento de tráfego. Não há backend público.
