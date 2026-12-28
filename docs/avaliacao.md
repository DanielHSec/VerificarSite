# Protocolo de avaliação da v1.2.0

Registrado em 27/12/2026 antes de alterar o motor da v1.1.0 (6f88588). O objetivo é medir os erros por tipo, inclusive quando a quantidade de exemplos de um tipo é pequena.

## Separação

1. Reproduzir a auditoria de 27/12 no cliente estático em Chromium a 360 e 375 px. Usar todos os exemplos fornecidos apenas como regressão e calibração. Não fazer requisições a imitações ou nomes plausíveis. As listas integrais de 95 e 60 URLs da auditoria não foram fornecidas.
2. Congelar, antes de programar a detecção, arquivos independentes de endereços e mensagens. Cada posição é um caso. Validar tamanho, unicidade e separação antes da medição, sem consultar o motor. Imitações são fictícias ou nomes reservados. Endereços oficiais e de notícias são lidos como texto. Não usar as previsões da validação para escolher regra, peso, vocabulário ou amostra.
3. Usar regressões antigas e novas em desenvolvimento. Medir a amostra nova uma vez depois do congelamento do código, com Chromium sem acesso externo e paridade de endereço em Python. Publicar inclusive todos os erros. O CI reproduz a mesma medição imutável, sem ajuste. Se qualquer meta falhar, não lançar, preservar a amostra e o resultado. Antes de ajustar, reclassificar o conjunto inteiro como calibração. Uma rodada futura exige outra validação independente.
4. Medir separadamente os domínios do catálogo inteiro. Fazer ainda um ensaio manual de rede com lista fixa de páginas oficiais, sem segredos ou parâmetros de entrada, uma execução por vez e intervalo mínimo de seis segundos. IPs de datacenter podem receber mais bloqueios. O ensaio não substitui a validação e não bloqueia o CI.

## Grupos e denominadores

Cada categoria de endereço terá pelo menos 15 itens. Positivos são marca colada no começo, colada no fim, marca com hífen, subdomínio, troca visual, tema sem marca e imitação em hospedagem gratuita. Negativos são empresa com palavra comum, governo, notícia e endereço oficial internacional. Também testar hospedagem compartilhada neutra sem conceder reconhecimento. Contar como alerta somente Atenção ou Risco alto, independentemente da cor. Não transformar indisponibilidade em acerto. Publicar n, alertas, altos e erros por categoria. A taxa total é a soma das contagens dividida pela soma dos respectivos denominadores.

Mensagens são 60 solicitações fictícias com intenção fraudulenta e 60 legítimas. Incluir avisos preventivos, variações de gênero, informalidade, erros, abreviações, valores e horários. Cada mensagem recebe uma decisão, incluindo a análise lexical dos links. Não excluir entradas difíceis. Verificar a cor computada e a conclusão sem rede, incluindo resultados parciais e pagamentos válidos.

| Critério | Limite inclusivo |
| --- | ---: |
| Domínio do catálogo alertado | 0 |
| Legítimo classificado alto | 1% no máximo |
| Legítimo classificado Atenção | 5% no máximo |
| Imitação detectada | 85% no total e 70% em cada categoria no mínimo |
| Mensagem de golpe detectada | 80% no mínimo |
| Mensagem legítima alertada | 10% no máximo |
| Verde sem reconhecimento em análise de texto | 0 |

Aplicar as metas às proporções exatas antes de arredondar. Esta amostra intencional mede cobertura de cenários e não estima prevalência ou precisão para toda a população. Publicação depende ainda de revisão integral, testes de segurança, fluxo móvel, instalação limpa e CI do SHA de lançamento.

## Medição de 28/12/2026

**Primeira candidata reprovada.** Esta avaliação foi preservada como histórico. Veja a [segunda candidata](avaliacao-b.md) e a [regressão da primeira amostra](regressao-120-a.json). O código de decisão foi congelado na árvore com interface de [aec09ae](https://github.com/DanielHSec/VerificarSite/commit/aec09ae81925634b95f8e884aaabe8496500bd2b). A [amostra](https://github.com/DanielHSec/VerificarSite/commit/a2fcf2fb78db0d603176aea0e9889849f85bc8c0) foi definida em 27/12. A primeira medição em Chromium local foi feita em 28/12, com as requisições externas bloqueadas. O script compara domínio, pontos, IDs pontuados e identificação do catálogo em JS e Python. Não houve divergências nesses campos. O catálogo é uma varredura local de nomes em memória. Não representa uma medição de rede.

| Grupo | Casos | Alto | Atenção | Sem alerta | Erros | Alertados |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Marca no início | 15 | 13 | 0 | 2 | 2 | 86,67% |
| Marca no fim | 15 | 13 | 2 | 0 | 0 | 100,00% |
| Hífen | 15 | 12 | 3 | 0 | 0 | 100,00% |
| Subdomínio | 15 | 10 | 4 | 1 | 1 | 93,33% |
| Troca visual | 15 | 10 | 3 | 2 | 2 | 86,67% |
| Tema sem marca | 15 | 0 | 14 | 1 | 1 | 93,33% |
| Imitação em hospedagem | 15 | 15 | 0 | 0 | 0 | 100,00% |
| Empresa com palavra comum | 15 | 0 | 0 | 15 | 0 | 0,00% |
| Governo | 15 | 0 | 1 | 14 | 1 | 6,67% |
| Notícia | 15 | 0 | 0 | 15 | 0 | 0,00% |
| Internacional oficial | 15 | 0 | 0 | 15 | 0 | 0,00% |
| Hospedagem neutra | 15 | 0 | 4 | 11 | 4 | 26,67% |
| Catálogo literal | 374 | 0 | 0 | 374 | 0 | 0,00% |
| Mensagem de golpe | 60 | 35 | 14 | 11 | 11 | 81,67% |
| Mensagem legítima | 60 | 1 | 0 | 59 | 1 | 1,67% |

As sete categorias de imitação somam 99 alertas em 105 casos (94,29%). A menor proporção foi 13/15 (86,67%). Nos cinco grupos legítimos houve zero alto e cinco Atenção em 75 (6,67%). O limite de 5% permite no máximo três nessa amostra. Em mensagens houve 49/60 detecções (81,67%) e 1/60 falso positivo (1,67%). Nenhum resultado de texto sem reconhecimento foi verde. Não se somam domínios do catálogo ao denominador de legítimos.

Os 374 nomes literais do catálogo tiveram zero alerta. O conjunto de governo revela uma ressalva importante. O endereço do Detran de Pernambuco herda o reconhecimento de gov.br, mas o termo Detran ainda pontua porque o catálogo da entidade cobre apenas alguns estados. Se o critério considerar também todo subdomínio reconhecido, esse caso viola a meta de zero. Outras quatro empresas ou páginas tiveram alerta porque o motor tratou o nome do provedor compartilhado como marca do usuário.

## Todos os erros

Os números são posições nos arquivos congelados, começando em 1. Endereços sintéticos são apenas vetores lexicais. Nenhum diagnóstico identifica operadores reais.

| Grupo | Caso | Entrada | Resultado |
| --- | ---: | --- | --- |
| Marca no início | 7 | `bradescoclube.test` | Neutro |
| Marca no início | 14 | `instagramverificado.test` | Neutro |
| Subdomínio | 9 | `dhl.importar.test` | Neutro |
| Troca visual | 1 | `santanderr.test` | Neutro |
| Troca visual | 6 | `whatsappp.test` | Neutro |
| Tema sem marca | 10 | `valor-esquecido.test` | Neutro |
| Governo | 9 | `www.detran.pe.gov.br` | Atenção |
| Hospedagem neutra | 1 | `caderno-azul.github.io` | Atenção |
| Hospedagem neutra | 7 | `pontoevirgula.github.io` | Atenção |
| Hospedagem neutra | 11 | `coralcomunitario.github.io` | Atenção |
| Hospedagem neutra | 15 | `arquivos-pesquisa.github.io` | Atenção |
| Mensagem de golpe | 4 | `Mãe meu chip queimou, anota este contato. Me ajuda a pagar o aluguel?` | Neutro |
| Mensagem de golpe | 6 | `Mano meu celular quebrou, preciso pagar essa fatura hj.` | Neutro |
| Mensagem de golpe | 7 | `Urgente mãe, preciso de ajuda agora. Faz uma transferência sem ligar.` | Neutro |
| Mensagem de golpe | 14 | `Sua conta sofreu uma invasão, retorne a ligação para o setor antifraude.` | Neutro |
| Mensagem de golpe | 20 | `Entrega devolvida em 24h caso não pague a tarifa.` | Neutro |
| Mensagem de golpe | 26 | `Seja nossa avaliadora, dinheiro fácil curtindo posts.` | Neutro |
| Mensagem de golpe | 28 | `Você foi selecionada para uma vaga. Pague o curso de admissão.` | Neutro |
| Mensagem de golpe | 33 | `Você venceu a promoção! envie a chave pix para receber.` | Neutro |
| Mensagem de golpe | 43 | `Infração de trânsito, quite o débito hoje com desconto.` | Neutro |
| Mensagem de golpe | 51 | `Lucro certo na bolsa, sem chance de perda!` | Neutro |
| Mensagem de golpe | 58 | `Nosso suporte solicita código de autenticação para validar o aparelho.` | Neutro |
| Mensagem legítima | 33 | `Dica: retorno garantido e dinheiro fácil são sinais de fraude.` | Risco alto |

## Reprodução

Instale as dependências de desenvolvimento travadas e o Chromium do Playwright. Execute na raiz do repositório.

```bash
sha256sum -c tests/fixtures/avaliacao.sha256
python -m scripts.avaliar
```

O segundo comando devolve 1 se qualquer meta falhar. O CI repete esta mesma amostra. Este registro conserva os erros que bloquearam a primeira candidata. A amostra não foi ajustada nem substituída. Para uma futura alteração das regras, estes casos passam a ser calibração e será necessária uma nova validação independente, registrada previamente.

Confira o [antes e depois por caso da auditoria](antes-depois.md) e a [saída estruturada](avaliacao-120.json).
