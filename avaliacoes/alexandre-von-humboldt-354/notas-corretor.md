# Notas técnicas — Alexandre Von Humboldt, 354 (uso interno)

Data: 10/12/2026. Cálculo completo em `resultado.md` e entrada em `dados.json`. O script está em `skills/avaliacao-imoveis/scripts/avaliar.py`.

## Avaliado
- Fonte dos dados: anúncio atual no Chaves na Mão (id 47942674, Aruanda Imóveis, ref. AR373), publicado em 21/10/2026 por R$ 1.050.000: área privativa 147,04 m², 3q/1 suíte, 2 banh., 2 vagas, condomínio R$ 250, IPTU R$ 1.489/ano, móveis planejados e eletrodomésticos inclusos.
- Fotos do Drive: 71 arquivos, cerca de 25 cenas diferentes, **nenhuma do interior**. A pasta "Documentos" estava vazia.
- Classificação adotada: padrão normal; idade aparente 14 anos; Heidecke **c** (os pontos de "d" são muros, platibanda e policarbonato).
- O condomínio tem pelo menos 12 unidades. Placa do condomínio: "Cond. Lourival …ttler", parcialmente legível.

## Resultado e sensibilidade
| Cenário | n | R$/m² | Valor |
|---|---|---|---|
| Base (15 comparáveis, saneados) | 13 | 5.628 | R$ 827 mil |
| Sem C04 (ajuste 0,76, fora de 0,80–1,25) | 11 | 5.795 | R$ 852 mil |
| Sem o grupo de "sobrados novos" baratos (C08–C10, C12) | 11 | 5.889 | R$ 866 mil |
| Só sobrados em condomínio semelhantes | 8 | 6.125 | R$ 901 mil |
| Base com conservação "d" | 13 | — | R$ 799 mil |
| Base com fator oferta 0,95 | 13 | — | R$ 874 mil |

Valor adotado: **R$ 850 mil**, no centro dos cenários e dentro do campo de arbítrio. A faixa vai de R$ 800 a 900 mil. Grau de fundamentação aproximado: II.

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
