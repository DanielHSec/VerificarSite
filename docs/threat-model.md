# Modelo de ameaças

## Ativos e adversários

Proteger a rede local, o serviço de metadados da nuvem, recursos da máquina, dados dos links, chave opcional e integridade do relatório. Um remetente pode controlar a URL, o DNS, certificados, cabeçalhos, redirecionamentos e HTML. Outra página no navegador pode tentar acionar o serviço local.

## Fronteiras e controles

- A entrada aceita até 2.048 caracteres. O analisador usa IDNA com UTS-46, restringe esquemas e portas, rejeita hosts ambíguos e não envia credenciais do endereço.
- O resolvedor configurado no sistema é parte da base de confiança. Consultas A e AAAA usam nomes absolutos. A falta de uma família por erro ou um único IP não público impede o socket. Ausência confirmada de registros em uma família é diferente de erro.
- Cada salto passa novamente pela autorização. O socket recebe o IP numérico. Host e verificação TLS usam o nome original. Máximo de cinco redirecionamentos. As consultas auxiliares não seguem redirecionamentos. Não há cookies persistidos, proxies herdados ou reenvio de cabeçalhos.
- Prazo de 3 s por operação de rede e 10 s de espera conjunta. A resposta tem limite de 1 MiB antes e depois de gzip ou deflate. Outros formatos falham. HTML é dado para o parser local. O navegador recebe texto e links de referência definidos no código.
- Waitress local, hosts autorizados, origem verificada, JSON, CSP, sem CORS aberto, sem cache, até 16 KiB de entrada, 20 pedidos à API por minuto e três análises por processo. Erros não expõem pilha. Os registros da aplicação não incluem o link.
- A chave opcional fica no processo e só acompanha o GET HTTPS do provedor configurado. O arquivo de ambiente é ignorado pelo Git.

## Risco residual

Um GET pode registrar a visita, consumir um link de uso único ou ter efeito no serviço de destino. Há exposição do IP de saída. URLs podem incluir dados no próprio subdomínio. A máquina, os serviços DNS e a rede de saída precisam ser confiáveis. Endereços globalmente roteáveis podem apontar para serviços internos de uma organização. Uma política de saída independente continua recomendada.

O limite de espera assíncrono não interrompe código síncrono em execução. Documentos complexos ainda consomem CPU. O limite de requisições é local ao processo. Não exponha esta versão diretamente à Internet. Tecnologia de assistência, outros navegadores, Windows e redes de produção exigem validações próprias.

## Arquivos e mensagens

Todo conteúdo colado ou selecionado é hostil. Leitores locais usam nós de texto, sem renderização de MIME ou navegação de QR. PNG e JPEG passam por limites de tamanho e dimensões antes da decodificação. O navegador ainda precisa de atualizações de segurança. Declarações de anexos podem estar incompletas. O remetente pode forjar cabeçalhos e dados do pagamento. Confirme em canal independente.

Ao escolher um link, a aplicação o devolve ao campo para revisão. O rascunho nunca dispara uma denúncia. A análise de marca exige confirmação do responsável e restringe o DNS a três nomes. O lote usa até duas análises concorrentes e não exporta URLs brutas em CSV. Extensões, capturas, área de transferência e arquivos locais estão fora do controle do serviço. Não compartilhe exportações sem revisar. O Pages entrega arquivos a partir do GitHub, não aceita submissões nem oferece API.

## Cliente estático instalável

O nome compartilhado pode ser confidencial. A consulta de idade pede confirmação após mostrar o domínio e os destinatários. O cliente permite GET somente para os provedores definidos no gerador, sem credenciais ou redirecionamentos. Há limite de bytes, prazo conjunto e espera após 429. Respostas são dados não confiáveis.

O worker usa cache próprio por escopo e versão. Somente o conjunto fixo de ativos públicos com integridade SHA-256 entra no cache. A atualização aguarda o encerramento dos clientes antigos. Uma implantação corrompida ou incompleta pode impedir uma instalação nova. A integridade depende do primeiro carregamento confiável do worker e da segurança das demais páginas sob a mesma origem.

O receptor do compartilhamento usa POST multipart, limite antes do parser e resposta no-store. Insere somente Base64 em metadado transitório. O script retira o metadado e coloca o texto no campo. Não persiste mensagens, não consulta links automaticamente e não cria parâmetros de URL. A garantia depende de um worker ativo que intercepte o POST. Sem o aplicativo corretamente instalado, não compartilhe conteúdo sensível. Se o navegador não executar o worker, o servidor estático não é um receptor privado. Histórico de navegação, extensões, arquivos baixados e o compartilhamento escolhido pela pessoa permanecem fora desse controle.

O resumo evita caminhos, subdomínios comuns, números longos e corpo de mensagem. Um domínio pode conter um nome próprio. Revise antes de compartilhar.
