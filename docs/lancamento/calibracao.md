# O que os 32 exemplos do VerificarSite não mostraram

Nos testes sintéticos, o projeto conseguia reconhecer imitações óbvias. Uma auditoria externa em 45 endereços legítimos relatou seis resultados de risco alto. A cobertura de marcas era pequena e o título podia somar pontos pela mesma suspeita que o endereço já havia levantado.

Com os dados disponíveis, reproduzimos cinco desses seis alertas usando o domínio e um título mínimo. Em office.com, o título Microsoft produziu apenas Atenção. Não recebemos os 45 registros de navegação. Essa diferença importa para quem pretende repetir o teste.

A regra antiga encontrava uma marca até dentro de outra palavra. O resultado de pineapple.com/login era alto. Agora o motor compara palavras e rótulos, reduz o peso de observações isoladas e mantém a falha de leitura visível mesmo quando ela é opcional.

Na calibração controlada de 50 legítimos, sete riscos altos e nove atenções passaram a zero. Em uma amostra diferente de 60 legítimos ainda ocorreram duas atenções. De 60 imitações reservadas, seis não foram detectadas. Os resultados estão na [metodologia](../metodologia.md). A medição cobre principalmente a grafia, com conteúdo controlado. Ainda é necessário comparar amostras ao vivo, com autorização e baixa frequência, sem usar o conjunto reservado para ajustar a pontuação.
