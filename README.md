# Clima em Aracaju | 2020–2025

Uma análise exploratória da precipitação e da temperatura em Aracaju (SE). O projeto conecta as etapas de coleta, validação, agregação, visualização e comunicação dos resultados.

![Dois gráficos com a precipitação mensal média e as médias das temperaturas máximas e mínimas por mês](imagens/sazonalidade.png)

## O que os dados mostram

- **Maio foi o mês mais chuvoso em média**, com 177,3 mm. **Outubro** teve a menor média, com 30,8 mm.
- **2022** teve o maior total anual do recorte, com 1.210,5 mm. **2021** teve o menor, com 851,6 mm.
- Foram validadas **2.192 observações diárias**, distribuídas em **72 meses completos**.

A média de precipitação de um mês do calendário é a média dos seis acumulados daquele mês. As curvas de temperatura mostram as médias das máximas e mínimas diárias, agregadas primeiro por mês de cada ano. O painel usa uma média ponderada pelo número de dias para o indicador de temperatura do período selecionado.

## Dados e método

**Fonte** — [Open-Meteo Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api), modelo ECMWF ERA5. Coordenadas solicitadas de Aracaju (-10,91; -37,07), fuso `America/Sao_Paulo`, de 01/01/2020 a 31/12/2025.

1. O script lê uma cópia da resposta da API incluída no repositório.
2. A validação verifica unidades, dias ausentes ou duplicados, campos sem valor, precipitação negativa e máxima inferior à mínima.
3. A análise soma a precipitação, conta dias com pelo menos 1 mm e calcula as médias das temperaturas por mês.
4. Os resultados são exportados para CSV e usados no gráfico e no painel.

O ERA5 é uma reanálise em grade. Os valores são estimativas para a área e podem diferir dos registros de uma estação meteorológica. As conclusões descrevem seis anos de dados e não sustentam previsões ou inferências sobre tendências climáticas de longo prazo.

## Como reproduzir

Com Python 3.11 ou mais recente, execute a partir da raiz do repositório.

```bash
python -m pip install -r requirements.txt
python analise.py
python -m streamlit run dashboard.py
```

O painel permite filtrar por intervalo de anos, comparar os perfis mensais e baixar o recorte em CSV. A análise funciona com a cópia incluída, sem chamada à API. Para obter novamente o mesmo recorte da fonte, execute `python analise.py --atualizar`.

| Arquivo | Conteúdo |
| --- | --- |
| `analise.py` | Validação, agregação e geração dos gráficos |
| `dashboard.py` | Painel interativo em Streamlit |
| `dados/origem.json` | Resposta original da API |
| `dados/diario.csv` | Data, máxima e mínima em °C e precipitação em mm |
| `dados/mensal.csv` | Ano, mês, precipitação em mm, dias chuvosos, médias de temperatura em °C e dias observados |

### Usar no Power BI

Importe `dados/mensal.csv` pelo conector **Texto/CSV**. Use vírgula como separador e a localidade **Inglês (Estados Unidos)** na conversão de decimais com ponto. A coluna `mes` é numérica e permite ordenar os meses de 1 a 12. Use `ano` como segmentador e `precipitacao_mm` como soma em um gráfico mensal por ano. Para comparar a sazonalidade entre anos, use a média de `precipitacao_mm` por mês do calendário.

**Créditos dos dados** — [Open-Meteo](https://open-meteo.com/), com dados de reanálise ERA5 do ECMWF/Copernicus Climate Change Service. Consulte a [documentação da fonte](https://open-meteo.com/en/docs/historical-weather-api) para detalhes do modelo e das variáveis.
