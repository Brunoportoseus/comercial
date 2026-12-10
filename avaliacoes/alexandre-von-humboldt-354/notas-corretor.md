# Notas técnicas — Alexandre Von Humboldt, 354 (uso interno)

Data: 10/12/2026. Cálculo completo em `resultado.md` e entrada em `dados.json`. O script está em `skills/avaliacao-imoveis/scripts/avaliar.py`.

## Avaliado: unidade 1 (ponta)
- Informado pelo corretor: área externa maior que a da casa anunciada por R$ 1.050.000, garagem para 2 carros, venda com todos os móveis e eletrodomésticos.
- Fotos do Drive: 71 arquivos, cerca de 25 cenas diferentes, **nenhuma do interior**. A pasta "Documentos" estava vazia.
- Classificação adotada: padrão normal; idade aparente 14 anos; Heidecke **c** (os pontos de "d" são muros, platibanda e policarbonato).
- Área adotada: 147,04 m², a mesma da casa 13, **por hipótese** (planta igual). Conferir na matrícula.
- O condomínio tem pelo menos 13 unidades. Placa do condomínio: "Cond. Lourival …ttler", parcialmente legível.

## Comparável do mesmo condomínio (C16): casa 13
- Chaves na Mão id 47942674, Aruanda Imóveis, ref. AR373. Anunciada em 21/10/2026 por R$ 1.050.000: 147,04 m², 3q/1 suíte, 2 banh., 2 vagas, condomínio R$ 250, IPTU R$ 1.489/ano, móveis inclusos.
- O número 13 aparece na porta nas fotos do anúncio. Interior reformado e decorado (cozinha preta planejada com ilha e churrasqueira, ripado, tijolinho, trilhos de luz, box de vidro). Área externa pequena.
- Homogeneização: oferta ×0,90; estado b (interior reformado) × c do avaliado; quintal maior do avaliado +4%. Resultado: R$ 6.599/m², equivalente a **R$ 970 mil** para a unidade 1. Se o interior da unidade 1 for igual ao da 13, sobe para R$ 983 mil.

## Resultado e sensibilidade
| Cenário | n | R$/m² | Valor |
|---|---|---|---|
| Base anterior (sem a casa 13) | 13 | 5.628 | R$ 827 mil |
| Base com a casa 13 (16 comparáveis, saneados) | 13 | 5.832 | R$ 857 mil |
| Só sobrados em condomínio semelhantes + casa 13 | 9 | — | R$ 908 mil |
| Só a casa 13, homogeneizada | 1 | 6.599 | R$ 970 mil |
| Base com conservação "d" (sem a casa 13) | 13 | — | R$ 799 mil |

Valor adotado: **R$ 900 mil** para o imóvel, dentro do campo de arbítrio (R$ 729–986 mil). O valor fica acima da média do bairro e pondera a casa 13 como referência principal. Não chega aos R$ 970 mil indicados por ela porque a casa 13 está há cerca de 50 dias sem vender a R$ 1.050.000. Com móveis, a faixa de fechamento vai de R$ 900 a 950 mil e o anúncio sugerido é de R$ 989 mil. Grau de fundamentação aproximado: II.

## Fragilidades da amostra (conferir se for usar com o proprietário)
- Idade e estado dos comparáveis foram estimados pelos anúncios. Os "novos" foram marcados como idade 1, estado a.
- Em alguns anúncios a área informada é ambígua (terreno × construída). C14 usa os 196,61 m² construídos da descrição. O anúncio da Rua Leonor Castellano (id 43792212) foi excluído por divergência de área (171 × 131,77 m²).
- Os sobrados novos de R$ 625–780 mil (C08–C10) podem estar num trecho menos valorizado do bairro (região do Tingui). O saneamento descartou dois deles.
- Não há dado de venda efetivada. Se você souber de fechamentos recentes no condomínio ou na rua, eles valem mais que qualquer anúncio.
- Não foi aplicado ajuste para "unidade de ponta com quintal amplo". Se a vistoria confirmar quintal bem maior que o das outras unidades, cabe +2 a 4% dentro do campo de arbítrio.

## Pendências
1. Fotos do interior (ou visita) para confirmar padrão e conservação.
2. Matrícula: área privativa, fração ideal e averbação.
3. Lista dos móveis que ficam.
