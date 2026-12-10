# Homogeneização por fatores (NBR 14653-2)

A ideia: cada comparável é "transformado" num imóvel igual ao avaliado. Se o comparável tem uma vaga a menos, seu valor sobe; se está em melhor estado, desce. Depois de homogeneizados, os valores unitários (R$/m²) devem ficar próximos entre si, e a média deles vezes a área do avaliado dá o valor.

O script `scripts/avaliar.py` combina os fatores de forma **aditiva**, como é usual no tratamento por fatores:

```
V_homog = V_unit × [1 + Σ (F_i − 1)]
```

A forma aditiva evita que vários ajustes pequenos se multipliquem e inflem o resultado.

## Fatores calculados pelo script

### Fator oferta
Anúncio é preço pedido. Desconto padrão de **0,90** (10%) sobre ofertas; vendas reais usam 1,00. Ajuste conforme o mercado local: em mercado muito aquecido 0,95; em mercado parado ou imóvel há muito tempo anunciado, 0,85. O fator oferta é aplicado multiplicando o preço antes dos demais (ele corrige o dado, não uma diferença entre imóveis).

### Fator área
Imóveis maiores costumam ter R$/m² menor. Fórmula clássica (Abunahman):

```
F_área = (Área_comparável / Área_avaliado) ^ n
n = 0,25 se a diferença de área é até 30%; n = 0,125 se maior
```

### Fator padrão
Razão entre índices de padrão construtivo. Escala do script (ajuste se o usuário tiver referência local melhor, como os índices do CUB por padrão):

| Padrão | Índice |
|---|---|
| baixo | 0,80 |
| normal | 1,00 |
| alto | 1,25 |
| luxo | 1,55 |

`F_padrão = índice_avaliado / índice_comparável`

### Fator conservação (Ross-Heidecke)
Combina idade e estado. Depreciação por idade (Ross):

```
R = 0,5 × (x/n + x²/n²)     x = idade, n = vida útil
```

Vida útil padrão: apartamento 60 anos, casa 70, sala/loja 60, galpão 50.

Estado (Heidecke), depreciação adicional sobre o que sobrou:

| Código | Estado | Depreciação |
|---|---|---|
| a | novo | 0% |
| b | entre novo e regular | 0,32% |
| c | regular | 2,52% |
| d | entre regular e reparos simples | 8,09% |
| e | reparos simples | 18,10% |
| f | entre reparos simples e importantes | 33,20% |
| g | reparos importantes | 52,60% |
| h | entre reparos importantes e sem valor | 75,20% |

```
D = R + (1 − R) × H
F_conservação = 1 + fração_benfeitoria × [(1 − D_avaliado) / (1 − D_comparável) − 1]
```

A **fração da benfeitoria** existe porque só a construção deprecia; o terreno (ou a fração ideal) não. Padrão: apartamento 0,70, casa 0,60, sala 0,70. Reforma recente: use como idade a "idade aparente" (por exemplo, apartamento de 30 anos totalmente reformado há 3 anos ≈ idade aparente 10–15).

### Fator vagas
Converte a diferença de vagas em dinheiro, usando o valor de mercado de uma vaga na região (o usuário informa; se não souber, estimar a partir de vagas avulsas anunciadas no bairro, ou usar algo como 5–8% do valor de um apartamento típico de 2 quartos do bairro).

```
F_vagas = 1 + (vagas_avaliado − vagas_comparável) × valor_vaga / preço_comparável_ajustado_pela_oferta
```

### Fator andar
Opcional. Percentual por andar de diferença (padrão 0,5% por andar, limitado a ±5%). Em prédio sem elevador o efeito se inverte acima do 2º andar; nesse caso use `fatores_manuais`.

### Fator localização
Manual, de cada comparável (`fator_localizacao`). Quanto o avaliado está melhor (> 1) ou pior (< 1) localizado que aquele comparável. Fique entre 0,90 e 1,10 salvo motivo claro. Referências úteis para justificar: Planta Genérica de Valores do município (valor venal por face de quadra), base de cálculo de ITBI, proximidade de comércio/transporte, rua barulhenta, vista.

## Fatores manuais

Qualquer outro ajuste vai em `fatores_manuais` de cada comparável, como dicionário `{"nome": fator}`: suíte a mais, lazer completo do condomínio, mobília planejada inclusa no preço, posição solar, piscina, etc. Prefira ajustar o **preço** (descontando mobília, por exemplo) quando o valor do item é conhecido, e use fator só quando não for.

## Saneamento da amostra

1. Calcula a média dos valores homogeneizados.
2. Descarta o dado mais distante se estiver a mais de 30% da média.
3. Recalcula e repete até nenhum dado sair do limite.

Verifique os descartados: às vezes o dado está errado (área total no lugar de privativa), e corrigir é melhor que descartar.

## Intervalo e campo de arbítrio

- **Intervalo de confiança de 80%** em torno da média (t de Student com n−1 graus de liberdade). Amplitude acima de ~30% do valor central indica precisão baixa.
- **Campo de arbítrio**: ±15% do valor central. É onde o avaliador pode posicionar o valor final por fatores não captados no cálculo, desde que justifique.

## Grau de fundamentação (aproximado, tratamento por fatores)

| Item | Grau III | Grau II | Grau I |
|---|---|---|---|
| Dados efetivamente usados | ≥ 12 | ≥ 5 | ≥ 3 |
| Intervalo do ajuste total de cada dado | 0,80–1,25 | 0,50–2,00 | 0,40–2,50 |

O script mostra em qual faixa a amostra se encaixa nesses dois itens. A norma tem outros critérios (identificação dos dados, apresentação); para opinião de preço de mercado, os dois acima já dizem se o resultado é sólido.

## Terrenos

Unidade: R$/m² de terreno. Use `tipo: "terreno"`, sem padrão nem conservação (o script ignora esses fatores para terreno). Fatores comuns em `fatores_manuais`:

- **Testada** (frente): `F = (testada_avaliado / testada_comparável) ^ 0,25`, com testadas próximas da de referência da região (comum 10–12 m em lotes urbanos).
- **Profundidade**: penaliza lotes muito rasos ou muito profundos em relação à profundidade padrão da região.
- **Topografia**: plano 1,00; aclive leve 0,95; declive leve 0,90; aclive/declive acentuado 0,80–0,85 (o valor do avaliado sobre o do comparável).
- **Esquina**: 1,05–1,10 para uso comercial; residencial costuma ser neutro.
- **Zoneamento**: diferenças de coeficiente de aproveitamento e uso permitido pesam muito; quando divergem, o comparável raramente é bom.
