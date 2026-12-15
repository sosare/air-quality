# Air Quality — OpenAQ v3 ETL & AQI Analysis

Sistema en Python para la extracción, limpieza, cálculo del **Índice de Calidad del Aire (AQI - metodología EPA)** y análisis exploratorio de contaminantes atmosféricos (`PM2.5`, `PM10`, `O3`, `NO2`, `SO2`, `CO`) utilizando la **API v3 de OpenAQ**.

## Hallazgos Principales (Muestra US — 3,846 registros válidos)

- **Calidad del aire predominante:** El **93.4%** de las mediciones (3,594 registros) se clasificaron en la categoría **Good**, y el **6.4%** (248 registros) en **Moderate**. Solo se detectaron 4 eventos puntuales en categorías de riesgo (_Unhealthy for Sensitive Groups_, _Unhealthy_ y _Very Unhealthy_).
- **Contaminantes críticos:** Las partículas **PM2.5** y el **Ozono troposférico (O₃)** presentaron los valores promedio de AQI más altos del estudio.
- **Cobertura de monitoreo:** El **O₃** contó con la mayor disponibilidad de sensores (1,507 observaciones), mientras que el **CO** registró la menor cobertura (230 observaciones).

![Observaciones por contaminante](reports/figures/observaciones_contaminante.png)
![AQI promedio por contaminante](reports/figures/aqi_promedio_contaminante.png)

## Estructura del Proyecto

```text
air-quality/
├── data/
│   ├── raw/                  # Datos crudos descargados (ignorado en Git)
│   ├── processed/            # Tablas procesadas en CSV/XLSX (ignorado en Git)
│   └── sample/               # Dataset de muestra para reproducir el notebook
│       └── sample_air_quality_US.csv
├── notebooks/
│   └── air_quality.ipynb     # Pipeline completo de limpieza, cálculo AQI y EDA
├── reports/
│   └── figures/              # Gráficas exportadas del análisis
│       ├── observaciones_contaminante.png
│       └── aqi_promedio_contaminante.png
├── src/
│   ├── __init__.py
│   └── api_client.py         # Cliente HTTP para OpenAQ API v3
├── .env.example              # Plantilla de variables de entorno
├── .gitignore
├── main.py                   # Interfaz CLI para extracción de datos
├── README.md
└── requirements.txt
```
