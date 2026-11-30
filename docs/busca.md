# Busca do site (lupa do cabeçalho) — terrenoscuritibaeregiao.com.br

Botão de lupa no cabeçalho de **todas as páginas** (desktop e celular). Abre uma janela de busca que
alcança **todos os imóveis** (38 páginas de empreendimento), as 9 cidades, os perfis de `/terrenos/`,
as ferramentas (comparar, financiamento, comparativos) e os conteúdos do blog.

## Como funciona
- **Índice:** `terreno-curitiba-e-regiao/assets/data/busca.json` (~35 KB), carregado só quando a lupa
  é usada (ou pré-carregado ao passar o mouse). Cada item tem tipo, título, URL, cidade, descrição
  curta, texto normalizado para busca e, nos empreendimentos, preço/entrada/parcela numéricos.
- **Gerador:** `python3 scripts/busca/gerar-indice.py` (da raiz do repositório). Lê o array `PROD` da
  home (`index.html`) e o `<title>`, `<h1>`, `description` e breadcrumb de cada `index.html` do site.
  **Rode sempre que criar/renomear páginas ou alterar o `PROD`.** Idempotente.
- **Cache:** `_headers` serve `/assets/data/*` com `max-age=300`, então o índice novo entra no ar em
  até 5 minutos sem precisar trocar versão (`?v=`). CSS/JS continuam imutáveis, versionados nas páginas.
- **Interface:** `site.js` (bloco "Busca do site") monta a janela em JS, então as 80 páginas só carregam
  o botão `.search-toggle` no cabeçalho. Estilos em `site.css` (bloco "Busca").

## O que a busca entende
| Digitou | Resultado |
|---|---|
| `tamandare`, `sjp`, `cwb`, `frg` | acento/maiúscula ignorados; apelidos de cidade |
| `lamenha`, `parque da fonte` | bairro (campo do PROD) |
| `bela vista`, `ecoville` | nome do empreendimento (prefixo basta) |
| `até 200 mil`, `200.000` | empreendimentos com preço "a partir de" ≤ valor, do mais barato ao mais caro |
| `entrada 10 mil` | compara a **entrada** publicada |
| `parcela 1500`, `2 mil por mês` | compara a **parcela** publicada |
| `140 m²`, `180 metros` | metragem citada na ficha ou no perfil |
| `alto padrão`, `zoneamento`, `financiamento direto` | texto das descrições e artigos |

Ordem: empreendimentos primeiro quando a palavra bate no nome; a **página da cidade** vem antes de tudo
quando se digita só o nome da cidade. Sem resultado: botões "Receber opções" (abre o modal de lead) e
WhatsApp com a mensagem já contando o que a pessoa procurou.

Atalhos: `/` ou `Ctrl/Cmd+K` abrem a busca; setas + Enter navegam; `Esc` fecha. Um link com
`?q=termo` (ex.: `/?q=lamenha`) abre o site já com a busca preenchida.

## Medição (GA4 via `trackEvent`)
| Evento | Parâmetros |
|---|---|
| `search_open` | — |
| `search_query` | `search_term`, `result_count` (dispara ~1 s após parar de digitar) |
| `search_result_click` | `search_term`, `link_url`, `result_type` (Empreendimento, Cidade, Perfil…) |

`search_term` com `result_count: 0` mostra o que as pessoas procuram e não encontram — bom insumo para
novos perfis em `/terrenos/` e para o `PROD`.
