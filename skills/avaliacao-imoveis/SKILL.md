---
name: avaliacao-imoveis
description: Avaliação de preço de venda de imóveis no Brasil (apartamentos, casas, terrenos, salas comerciais) pelo Método Comparativo Direto da NBR 14653-2 — análise de fotos e ficha do imóvel, coleta e homogeneização de comparáveis, saneamento da amostra, faixa de valor, preço de anúncio sugerido e relatório de opinião de preço para o proprietário. Use esta skill sempre que o usuário pedir avaliação, "quanto vale", preço de venda, precificação de imóvel, estudo de mercado, ACM/CMA, PTAM, opinião de valor, captação de imóvel, ou mandar fotos/endereço/ficha de um imóvel perguntando preço — mesmo que não use a palavra "avaliação".
---

# Avaliação de imóveis — Método Comparativo Direto

Quem usa esta skill é corretor de imóveis. O objetivo é entregar uma **opinião de preço de mercado** defensável: um número que o corretor consiga explicar ao proprietário, item por item, e que sustente a captação e o preço de anúncio.

O valor sai dos **comparáveis**, não das fotos. As fotos e a ficha servem para classificar o imóvel avaliado (padrão, conservação, diferenciais) e assim ajustar os comparáveis a ele. Uma avaliação sem comparáveis de verdade é palpite, e é preciso dizer isso ao usuário em vez de inventar números.

## Fluxo de trabalho

### 1. Levantar os dados do imóvel avaliado

Monte a ficha com o que o usuário mandou e peça só o que faltar e for relevante para o preço:

- Tipo (apartamento, casa, sobrado, casa em condomínio, terreno, sala, loja)
- Endereço ou pelo menos bairro e rua; cidade
- Área privativa (área útil/construída) e, para casa e terreno, área do terreno, testada e topografia
- Quartos, suítes, banheiros, vagas (cobertas/descobertas, livres/presas), andar e posição solar
- Idade aproximada da construção e da última reforma
- Condomínio e IPTU; itens do condomínio (lazer, portaria)
- Situação documental conhecida (matrícula regular, averbação da construção, inventário, financiamento ativo)

Se o usuário só tiver a área total ou "útil", pergunte qual é; misturar áreas diferentes entre avaliado e comparáveis é o erro que mais distorce o resultado.

### 2. Analisar as fotos

Leia `references/analise-fotos.md` e classifique a partir das fotos:
- **Padrão construtivo** (baixo, normal, alto, luxo)
- **Estado de conservação** (escala Heidecke, de "a" novo a "h" sem valor)
- Diferenciais e defeitos visíveis que mudam preço (vista, reforma recente, infiltração, cozinha original de 30 anos…)

Registre o que viu e o que não dá para ver nas fotos. Foto não mostra problema elétrico, documentação ou barulho da rua; diga isso no relatório em vez de supor.

### 3. Coletar comparáveis

O ideal são **12 ou mais**; o mínimo aceitável são **5**, e com 3 ou 4 o resultado é só indicativo. Critérios, nesta ordem de importância:
1. Mesmo tipo de imóvel e mesma micro-região (mesmo bairro, de preferência a até ~1 km; em condomínio, o próprio condomínio primeiro)
2. Área parecida (idealmente entre metade e o dobro da área do avaliado)
3. Padrão e idade parecidos
4. Dados recentes (anúncios ativos ou vendas dos últimos 12 meses)

Fontes, em ordem de confiança: vendas reais que o corretor conheça (valor de fechamento) > anúncios em portais (ZAP, VivaReal, OLX, QuintoAndar, Imovelweb, sites de imobiliárias locais) > índices (FipeZap) só como referência de tendência, nunca como comparável.

Se tiver ferramenta de busca, tente pesquisar anúncios; muitos portais bloqueiam acesso automatizado, então peça ao usuário prints ou links quando a busca não trouxer dados suficientes. Descarte anúncios duplicados (o mesmo imóvel anunciado por imobiliárias diferentes conta uma vez só). **Nunca invente comparáveis**: se faltarem dados, entregue o resultado como preliminar e diga quantos dados faltam.

Para cada comparável, registre: fonte/link, preço, área (do mesmo tipo da do avaliado), quartos, vagas, andar, idade/conservação, padrão, se é oferta ou venda, e a data.

### 4. Homogeneizar e calcular

Leia `references/homogeneizacao.md` para entender os fatores. Depois monte um JSON no formato de `assets/exemplo-entrada.json` e rode:

```bash
python scripts/avaliar.py dados.json            # tabela e resultado em Markdown
python scripts/avaliar.py dados.json --json     # mesma coisa em JSON
```

O script aplica fator oferta, área, padrão, conservação (Ross-Heidecke), vagas, andar e localização; saneia a amostra (descarta quem fica a mais de 30% da média, iterativamente); calcula média, intervalo de confiança de 80% (t de Student) e campo de arbítrio de ±15%; e aponta o grau de fundamentação aproximado.

Antes de aceitar o resultado, olhe os avisos que ele imprime:
- **Ajuste total fora de 0,80–1,25** num comparável significa que ele é diferente demais do avaliado. Prefira trocá-lo a confiar no ajuste.
- **Coeficiente de variação acima de ~25%** depois do saneamento indica amostra heterogênea: reveja se os imóveis são mesmo comparáveis (localização costuma ser a causa).
- **Muitos descartes** indicam erro de dado (área errada, preço com vaga/mobília inclusa) — confira antes de descartar.

O fator localização é o único que exige julgamento sem fórmula. Use-o com moderação (normalmente entre 0,90 e 1,10) e justifique cada valor diferente de 1,00 no relatório.

### 5. Definir os valores

Do resultado, tire três números para o corretor:
- **Valor de mercado estimado** (valor central): o mais provável de fechamento
- **Faixa de negociação**: limite inferior do intervalo de confiança até o valor central, arredondada
- **Preço de anúncio sugerido**: valor central + margem de negociação (padrão 5–8%, menos em mercado aquecido ou imóvel muito disputado)

Arredonde valores finais para milhares (ou dezenas de milhares acima de R$ 1 milhão). Precisão de centavos passa falsa exatidão.

Se o proprietário tem uma expectativa de preço, compare com o resultado e diga quanto acima ou abaixo está, e o que isso costuma significar em tempo de venda. Ser franco aqui protege o corretor de uma captação que não vende.

### 6. Entregar o relatório

Use o modelo de `assets/modelo-relatorio.md`. Duas versões costumam ser úteis:
- **Para o corretor**: completa, com tabela de comparáveis, fatores e avisos.
- **Para o proprietário**: linguagem simples, foco em "por que esse preço", comparáveis principais, faixa e recomendação de anúncio.

Se houver ferramenta de documento ou publicação disponível, ofereça gerar o relatório do proprietário em PDF ou página.

## Limites que precisam aparecer na entrega

- Esta é uma **opinião de preço de mercado** para fins de comercialização. Não é laudo de avaliação. Laudo para banco, justiça, inventário, partilha ou garantia exige profissional habilitado: corretor com CNAI emitindo PTAM (Resolução COFECI 1.066/2007), ou engenheiro/arquiteto com ART/RRT.
- Não houve vistoria presencial; a classificação veio das fotos e da ficha.
- Anúncios são preços pedidos, não de fechamento; o fator oferta corrige isso só em média.
- A documentação do imóvel não foi verificada.

## Terrenos e imóveis comerciais

Para terrenos, a unidade de comparação é R$/m² de terreno e os fatores relevantes mudam (testada, profundidade, topografia, esquina, zoneamento). Veja a seção de terrenos em `references/homogeneizacao.md` e use os campos `fatores_manuais` do script para esses ajustes. Para salas e lojas, localização e testada para a rua dominam o preço; peça comparáveis do mesmo prédio ou da mesma quadra sempre que possível.
