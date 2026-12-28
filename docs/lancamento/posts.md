# Rascunhos para publicação após revisão

## LinkedIn

Em `nubank.pix-confirmacao.test`, qual parte do endereço identifica o domínio?

É `pix-confirmacao.test`. Quem controla esse domínio pode escrever “nubank” à esquerda. O exemplo é fictício, mas a dúvida é comum quando chega uma mensagem pedindo para confirmar um Pix.

Essa é uma das situações que motivaram a nova versão do VerificarSite. Antes, o projeto enviava o link a outro serviço e devolvia o texto da resposta. Agora a análise roda localmente e mostra o que observou, quanto cada sinal pesou e o que não conseguiu verificar.

Uma decisão importante foi separar a configuração técnica do risco de golpe. Um certificado válido não apaga o alerta de um formulário que manda a senha para outro domínio.

O código está no GitHub. Para conhecer a ferramenta sem consultar links reais, abra um dos três exemplos na tela inicial.

https://github.com/DanielHSec/VerificarSite

Qual parte de um endereço você acha mais difícil de explicar para quem recebeu a mensagem?

## English technical community

### VerificarSite — an explainable, local-first link checker for Brazilian phishing scenarios

I maintain VerificarSite, a Python and Flask project for understanding suspicious links. Its rules cover Brazilian payment and delivery lures, brand lookalikes, redirects and static forms. Each finding includes evidence, a weight and a source. The report shows incomplete checks separately.

One design choice worth reviewing is the connection boundary. The client checks both DNS address families and connects to a validated numeric IP while preserving the hostname for TLS verification. Redirects go through the same checks. The repository includes offline regression tests and synthetic demonstrations.

The small labeled dataset covers URL rules only. I'd welcome review of false positives on legitimate payment or login flows. Please use made-up .test domains and never post private URLs or tokens.

https://github.com/DanielHSec/VerificarSite

## Complemento para o lançamento seguinte

A primeira amostra de 32 exemplos deixou passar falsos positivos em sites oficiais. Em uma validação separada e offline, dois dos 60 legítimos ainda despertaram atenção, nenhum ficou em risco alto e 54 de 60 imitações geraram alerta. Os oito erros continuam no conjunto. [Veja a análise](calibracao.md).

The original 32 examples missed false positives on official domains. On a separate offline validation set, two of 60 legitimate cases triggered caution, none triggered high risk, and 54 of 60 synthetic imitations were flagged. All eight errors remain in the dataset. This is a test of lexical rules, not a field accuracy estimate.
