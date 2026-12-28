# Dez propostas de contribuição

Cada item é um rascunho independente. Os exemplos devem usar dados fictícios e a suíte deve continuar sem acesso à Internet.

## 1. Distinguir tipos de ausência no RDAP

Uma resposta válida sem data e uma data no futuro recebem a mesma explicação. Separar os motivos nas duas línguas ajuda a entender a cobertura.

- Arquivos envolvidos em verificarsite/checks/registry.py, verificarsite/rules.py e tests/test_engine.py.
- Aceite quando duas respostas gravadas gerarem motivos distintos, estado falhou e peso zero.

## 2. Aumentar a amostra de lojas legítimas

A amostra lexical ainda é pequena. Acrescentar dez endereços reservados que representem lojas regionais, acentos e subdomínios de atendimento. Justificar cada rótulo antes de medir.

- Arquivos envolvidos em tests/fixtures/cases.json, scripts/measure.py e docs/metodologia.md.
- Aceite quando as duas matrizes puderem ser reproduzidas e as divergências estiverem descritas sem excluir erros anteriores.

## 3. Identificar mais variações de campos de cartão

Alguns formulários usam nomes locais como numero_cartao. Documentar os padrões reconhecidos e acrescentar dois nomes portugueses com testes negativos.

- Arquivos envolvidos em verificarsite/checks/content.py e tests/test_engine.py.
- Aceite quando um envio externo sintético for indicado e um campo de busca de produtos não for classificado como cartão.

## 4. Tornar mais clara a ausência de DS

Explique a diferença entre DS publicado e validação DNSSEC a quem não conhece os termos.

- Arquivos envolvidos em verificarsite/rules.py, verificarsite/checks/dns.py e tests/test_engine.py.
- Aceite com três testes para presença, ausência e falha de consulta, sem mudança de pontuação e com textos bilíngues.

## 5. Testar impressão longa

Produzir uma verificação de impressão que use apenas demonstrações e inclua vários detalhes inicialmente fechados.

- Arquivos envolvidos em tests/e2e.py e verificarsite/static/style.css.
- Aceite quando a impressão exibir todos os achados, ocultar botões e restaurar o estado anterior após imprimir.

## 6. Revisar nomes acessíveis dos controles

Avaliar os textos dos botões de idioma e tema usando leitor de tela e teclado. Registrar navegador e tecnologia usados.

- Arquivos envolvidos em verificarsite/templates/index.html, verificarsite/static/app.js e tests/e2e.py.
- Aceite quando o nome anunciado descrever a próxima ação nos dois idiomas, inclusive depois de alternar várias vezes.

## 7. Mostrar o motivo de um redirecionamento interrompido

Diferenciar limite de saltos de Location ausente na explicação, sem retornar o valor bruto do cabeçalho.

- Arquivos envolvidos em verificarsite/network.py, verificarsite/rules.py e tests/test_network.py.
- Aceite com cenários para 302 sem destino e sequência longa. Nenhum cenário inicia um sétimo GET.

## 8. Documentar a atualização da lista de marcas

Criar um guia para avaliar uma fonte primária e registrar domínios alternativos legítimos. Não aceitar agregadores como única evidência.

- Arquivos envolvidos em verificarsite/brands.json, CONTRIBUTING.md e tests/test_engine.py.
- Aceite quando um teste validar o formato das fontes e distinguir domínio legítimo de subdomínio enganoso.

## 9. Diferenciar políticas de cookies

Adicionar uma contagem de SameSite por modo, sem guardar o conteúdo dos cookies.

- Arquivos envolvidos em verificarsite/checks/http.py e tests/test_engine.py.
- Aceite com Strict, Lax, None e ausência sintetizados em uma resposta. Nenhum nome ou valor deve aparecer no relatório.

## 10. Checar consistência da documentação no CI

Transformar a geração da tabela de regras em uma verificação automática de divergências.

- Arquivos envolvidos em scripts/methodology.py, docs/metodologia.md e tests/test_engine.py.
- Aceite quando um peso modificado no teste detectar a tabela desatualizada e o teste não escrever na cópia de trabalho.
