# Demonstração estática

Com as dependências instaladas, rode na raiz em uma pasta de distribuição limpa.

```bash
python -m scripts.demos
python -m scripts.pages
python -m http.server --bind 127.0.0.1 --directory dist/pages 8000
```

Acesse [127.0.0.1:8000](http://127.0.0.1:8000). O gerador remove o formulário. A página carrega somente recursos locais e os três relatórios gravados. Em hospedagem estática, o provedor ainda recebe as requisições dos visitantes aos arquivos. Não há backend de análise.

Para uma publicação futura, revise o conteúdo de `dist/pages` e use somente esse diretório como artefato do GitHub Pages após aprovação do responsável. O script não limpa arquivos antigos nem executa deploy. Não envie o diretório raiz.

Uma instância pública de análise teria acesso de saída e poderia ser abusada como intermediária. Exigiria isolamento de rede, controles de abuso, orçamento de tráfego, gestão de chaves, rotina de incidentes e revisão de privacidade. O custo depende do volume e do provedor. Não há previsão de gasto ou hospedagem nesta versão.
