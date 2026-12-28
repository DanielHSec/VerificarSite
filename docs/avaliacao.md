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
