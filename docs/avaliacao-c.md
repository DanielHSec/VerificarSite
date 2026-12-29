# Protocolo C para a v1.2.1

Registro de 28/12/2026 sobre a main em f4b984e. A reprodução local de B com Chromium e Python retornou os mesmos sete erros de [B](avaliacao-b.md). A e B passam a medir regressão. Exigir que todos os limites continuem atendidos nas duas e que os sete casos sejam corrigidos, sem exceções por entrada, sem editar os arquivos históricos.

## Antes de alterar as regras

Congelar em commit próprio a amostra C e o manifesto SHA-256. Usar endereços sem repetição de entrada nem de host entre as três baterias para os novos casos. Desconsiderar www e a capitalização nessa comparação. Não repetir mensagens, mesmo com alterações de caixa, espaços ou pontuação. Excluir os exemplos da auditoria. Registrar a classe antes da execução. Não consultar endereços de teste na rede.

Usar 15 exemplos por grupo, como em A e B. As 105 imitações cobrem marca colada no início ou fim, hífen, subdomínio, troca visual, tema sem marca e imitação em hospedagem. Os 75 controles cobrem empresas com palavras comuns, governo, notícias, domínios internacionais institucionais e hospedagem compartilhada neutra. Contabilizar à parte o catálogo literal. Escrever 60 mensagens de golpe e 60 legítimas, com registros diferentes de fala, abreviações, notificações, alertas, situações familiares, trabalho e pedidos cotidianos.

A amostra é separada por entradas, sem independência de autoria. Os casos são intencionais, em português, com proporções artificiais. Marcas, sufixos, situações e provedores podem se repetir. A tarefa mede alertas sobre texto, sem validar existência, titularidade ou incidência de fraude. Um resultado neutro conta como ausência de alerta.

## Após congelar a implementação

Rodar o mesmo avaliador em Chromium restrito ao loopback. Conferir domínio, pontos, regras com peso e reconhecimento em Python e JavaScript. Medir C uma vez e registrar contagens e todos os erros. Permitir reproduções no CI. Não usar C para desenvolver regras ou escolher outra amostra. Na reprovação, manter o PR aberto e bloquear a publicação.

- Zero alertas no catálogo e em legítimos reconhecidos. Zero verde sem reconhecimento em texto. Zero erros de leitura e de paridade.
- Entre legítimos, no máximo 1% de risco alto e 5% de atenção.
- Pelo menos 85% das imitações com alerta e pelo menos 70% em cada categoria.
- Pelo menos 80% das mensagens de golpe alertadas e no máximo 10% de alertas nas legítimas.

Aplicar limites sem arredondamento. Exigir também regressões de segurança, instalação limpa, testes em navegador, revisão do diff, lint, tipos, auditoria, CodeQL, PWA e contêiner no fluxo de publicação.
