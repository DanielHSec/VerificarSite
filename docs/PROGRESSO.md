# Continuidade

Base f9d3b5e. Os 12 testes existentes passaram. Em seguida, os seis casos de
normalização indevida e a ausência de IDNA visível falharam no teste de regressão.
A licença MIT e a identidade preto/violeta serão preservadas.

Próximo passo é separar a normalização da autorização de acesso antes de
adicionar a rede. Depois vêm motor, três interfaces, cobertura, CI e lançamento.
Sem publicação. Usar apenas dados sintéticos nos testes.

Validação corrigida. 19 testes passaram. Próxima etapa é o transporte.

Transporte assíncrono com IP fixado, h11 e dnspython. 68 testes passaram.
Próximo passo é integrar o motor às interfaces.

Motor comum, API, CLI e primeira tela testados em Chromium local.
Continuar com regras e demonstrações.

88 testes passaram. Casos sintéticos e gerador de demos prontos.
Continuar com interface, CI, documentação e revisão.

Interface PT/EN, teclado, exportação e Pages testados em Chromium (6 testes).
Prosseguir com CI, Docker, documentação e revisão.

Revisão do motor preserva evidências em timeout. A primeira execução do CI
teve falha de prontidão no contêiner. Revalidar workflow e documentar em PR dependente.

CI do PR de código concluído com sucesso. README testado em ambiente limpo.
Finalizar material de contribuição, lançamento e revisão final.
