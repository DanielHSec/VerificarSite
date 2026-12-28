# Ferramentas estáticas

[Abra o Pages](https://danielhsec.github.io/VerificarSite/). A versão publicada é 1.1.0. Na candidata, o endereço é lido inicialmente como texto. A [consulta opcional de metadados](consulta.md) fica separada. Para consultar o destino, rode a instalação local. Mensagem, Pix e QR, boleto, e-mail e treino também funcionam no navegador. A ferramenta de domínio próprio e a CLI não fazem parte do serviço estático.

Em uma pasta de distribuição limpa, depois de instalar as dependências, execute na raiz.

```bash
python -m scripts.demos
python -m scripts.pages
python -m http.server --bind 127.0.0.1 --directory dist/pages 8000
```

Abra [127.0.0.1:8000](http://127.0.0.1:8000). O workflow publica somente dist/pages. O provedor recebe requisições dos arquivos estáticos. A interface não inclui dados colados nessas requisições. Ao clicar em uma fonte externa, o navegador visita o site escolhido.

## Decisão de arquitetura

Com os arquivos em disco, uma inicialização local do Pyodide 314.0.8 em Node levou cerca de 1,75 s. O runtime (WASM, asm.mjs, biblioteca padrão, carregador MJS e lock) ocupou 13.530.536 bytes antes de dependências do motor. Usá-lo sob demanda evitaria a segunda implementação lexical, mas exigiria manter wheels e uma fronteira entre código com rede e código sem rede.

Escolhemos JS. Na medição inicial da v1.1.0, o catálogo, o decodificador IDN e a regra lexical ocuparam 204.624 bytes antes de compressão. Com fontes em memória, inicializar em um contexto novo de Node e analisar nubank-pix.test levou cerca de 21 ms. São observações únicas de operações diferentes, sem transferência, não uma estimativa de desempenho em celulares.

O gerador importa pesos, textos, marcas, variantes, alfabetos e Public Suffix List do Python. O CI compara domínio, IDs pontuados e soma nos 252 vetores de endereço. Navegadores usam o parser WHATWG e podem divergir na normalização de entradas fora dessa amostra. Somente o Python autoriza conexões. A cópia de punycode.js 2.3.1 foi reduzida à decodificação com Terser e conserva a licença MIT ao lado do arquivo. A lista de sufixos procede de [publicsuffix.org](https://publicsuffix.org/list/), sob [MPL 2.0](https://mozilla.org/MPL/2.0/).

Hospedar o motor de rede exigiria isolamento de saída, limites contra abuso, gestão de chaves, resposta a incidentes e orçamento de tráfego. Não há backend público.

## Instalação da candidata e limites

A hospedagem deve servir o manifesto e sw.js na raiz do projeto em HTTPS ou loopback. No Chrome para Android, instale o aplicativo e selecione VerificarSite ao compartilhar texto. O destinatário mostra o que recebeu, aguardando o comando de análise. No iPhone, use Safari, Compartilhar, Adicionar à Tela de Início e depois cole o texto. Os navegadores diferem no suporte ao compartilhamento de entrada.

O primeiro acesso prepara as páginas e os recursos essenciais. Para usar todas as leituras sem rede, selecione **Instalar e compartilhar** e **Preparar uso offline** antes de desconectar. O catálogo e o leitor QR entram no cache quando necessários ou ao preparar a instalação. Sem esses arquivos, ainda é possível abrir as páginas já preparadas e treinar. Após uma atualização, feche as abas antigas e prepare novamente. Um navegador pode remover dados locais.

A soma de decodedBodySize dos subrecursos de abertura do documento em Chromium a 360 px passou de 415.874 para 111.058 bytes no ensaio em loopback. A métrica exclui HTML, compressão de transporte e transferências do worker em segundo plano. O catálogo gerado passou para 327.564 bytes e o leitor QR ocupa 130.320 bytes, ambos sob demanda. A conta não mede o tráfego total de instalação da PWA nem a velocidade de rede de um celular.

Há 22 rotas localizadas. As cinco ferramentas e os cinco guias têm links próprios por idioma. Os guias são cenários de prevenção, sem inferência de ranking de prevalência. O robots.txt de uma página de projeto reside sob /VerificarSite/ e não controla rastreadores na raiz do domínio do GitHub Pages.
