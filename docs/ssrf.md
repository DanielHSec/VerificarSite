# Matriz de regressão da rede

Rode `python -m pytest tests/test_network.py tests/test_regressions.py tests/test_engine.py tests/test_app.py -q`. Os testes usam respostas sintéticas. Nenhuma consulta exige Internet ou chave.

| Controle | Evidência automatizada |
| --- | --- |
| HTTP e HTTPS, portas e credenciais | test_only_web_schemes, test_no_io, test_parity |
| Formas decimal, octal, hexadecimal, curta, Unicode, nomes inválidos e NAT64 | test_no_io, test_reject_ambiguous_or_internal, test_idn_is_visible |
| IP privado, local, reservado, multicast, CGNAT, metadados, mapeado, 6to4, Teredo | test_no_io |
| Mistura pública e privada, erro em uma família | test_mixed_dns_or_incomplete |
| Socket no IP, sem segunda resolução, SNI e validação do certificado | test_pin_and_sni, test_rejected_certificate |
| Mudança de DNS e salto para rede interna | test_redirect_and_rebinding |
| Limite de cinco saltos | test_redirect_cap |
| Prazo por operação, por requisição e global | test_operation_timer, test_deadline, test_slow_optional_check_keeps_completed_evidence |
| Tamanho, compressão inválida e streams concatenados | test_compression_limits |
| Host, proxy ignorado, sem cookies ou autenticação | test_http_fixture_only_in_test |
| Isolamento da chave do provedor | test_api_key_is_never_forwarded |
| HTML inerte e controles de terminal | test_content_and_hygiene, test_hostile_terminal_characters, test_no_markup_injection em tests/e2e.py |
| Origem, Host local, CSP, erros e limites | test_invalid_and_foreign, test_home, test_no_internal_detail, test_rate_limit_and_slots |

O único servidor HTTP que simula um destino é criado pelo próprio teste em loopback com porta efêmera. Um mock local troca o transporte apenas nessa função. Não existe variável de ambiente, endpoint ou configuração do produto capaz de habilitar essa troca. Os cenários de recusa verificam que a camada de conexão não foi chamada para o endereço proibido.
