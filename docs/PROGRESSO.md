# v1.2.0

Base 6f88588. Auditoria estática reproduzida, protocolo e amostra selados antes da detecção. O contrato 2.0 separa catálogo, escopo e evidência. As ferramentas de texto ficam neutras na ausência de sinal. Pagamento íntegro exige conferência pelo banco.

Próxima ação: regressões de detecção de endereços e situações em mensagens. Pendentes consulta opcional, fluxo móvel, revisão, validação única e portão de publicação. Não ajustar com a validação.

Detecção implementada e validada nas regressões de 27/12. A amostra de rede de nove domínios é manual e separada do CI. Próxima ação: consulta opcional no navegador.

Consulta opcional com consentimento, CSP restrita e falhas parciais verificada em Chromium com respostas simuladas. Próxima ação: interface móvel, páginas, instalação e compartilhamento.

Interface móvel, manifesto, POST interceptado sem persistência, cache versionado por conteúdo, páginas por ferramenta e cinco guias em PT e EN. Os ensaios em Chromium cobriram zoom, teclado e compartilhamento simulado. Em duas medições no Actions, a segunda confirmou o ajuste para cloud.microsoft. Nenhuma regra será ajustada a partir da amostra congelada. Próxima ação: executar medição final, registrar os erros e verificar o portão.

## Bloqueio de 28/12/2026

A medição única falhou em Atenção nos legítimos, com 5/75 (6,67%) para máximo de 5%. Foram 99/105 imitações alertadas, 49/60 mensagens de golpe detectadas e 1/60 mensagem legítima alertada. Nenhum nome literal do catálogo alertado em 374. O Detran de PE recebeu alerta apesar do sufixo gov.br reconhecido. Veja [todas as falhas](avaliacao.md) e [regressões](antes-depois.md).

Não publicar nem integrar a pilha de produto. Versão, tag e release.txt não alterados. Os PRs #29, #30 e #31 antecedem o de interface. Nenhuma regra foi ajustada depois da medição. Em rodada posterior, antes de qualquer nova calibração, registre a transição desse conjunto para regressão e defina uma validação independente. Preserve o resultado histórico e os limites. Investigue a fronteira entre nome da plataforma e rótulo do usuário e a identificação de órgãos estaduais. Remova este arquivo apenas antes da integração final.
