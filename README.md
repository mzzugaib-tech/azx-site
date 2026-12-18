# Site AZX Construtora

## Estrutura
- Raiz do repositório — site pronto (HTML estático). O Netlify publica direto daqui.
- `_fonte/` — gerador do site.
- `site_src/content.json` — **todo o conteúdo**: textos, obras, status, legendas, segmentos, contatos. Edite aqui.
- `site_src/build.py` — gera as páginas a partir do content.json: `python3 build.py ..   (a partir da pasta _fonte)`
- `site_src/house.py` — desenho vetorial da casa conceitual (abertura e explorador).
- `site_src/static/` — CSS e JS (animações, filtros, formulário). Não é preciso mexer ao trocar textos ou fotos.
- `site/assets/manifesto-ativos.json` — cada imagem com tipo, página de origem no PDF, obra, texto alternativo e autorização.

## Como atualizar
- **Status de uma obra:** altere `"status"` da obra em content.json e rode o build.
- **Nova foto:** gere os arquivos `assets/img/<nome>-640.webp` e `-1280.webp` (e `-1200.jpg` se for capa), registre o tamanho em `dims.json`, use o `<nome>` na galeria da obra.
- **Foto das sapatas do TXAI:** troque `"img"` em `camadas → fundacao → prova` pelo novo arquivo.
- **Envio automático do formulário:** preencha `"form_endpoint"` (URL que aceite POST JSON). Vazio = o formulário monta a mensagem para WhatsApp/e-mail.

## Pendências de conteúdo e autorização
1. **Domínio do site:** configurado como https://www.azxconstrutora.com.br (canonical, sitemap e dados estruturados). Se mudar, ajuste `base_url` no content.json e rode o build.
2. **Foto das sapatas do TXAI:** o PDF não traz esse registro; hoje a camada Fundação usa a vista aérea do Lote 16.
3. **Marcas da página 18:** confirmar a autorização de uso no site e quais são clientes da AZX e quais são da trajetória da equipe.
4. **Uso das fotos e renders:** confirmar com o cliente do TXAI e com o escritório de arquitetura a publicação dos renders; confirmar a publicação das fotos de indústria (a fachada da p. 17 mostra a marca da empresa).
5. **Status das obras:** só TXAI (em andamento), Economart e Aeroporto (obra recente) têm status no PDF. Informar se as demais estão concluídas.
6. **Arquivos originais:** as fotos vieram do PDF (máx. 1.448–2.000 px). Para capas em tela cheia, enviar os originais em alta.
7. **Integração do formulário:** sem endpoint configurado. O pedido segue por WhatsApp ou e-mail.
8. **Fasano e Porto Sul:** aparecem como “Trajetória técnica”. Confirmar a redação sobre a atuação de Augusto e da equipe.
