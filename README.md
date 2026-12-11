# Establecimientos Educativos y Bibliotecas Populares en Argentina

Análisis de datos, modelado relacional y visualización sobre la relación entre establecimientos educativos (EE), bibliotecas populares (BP) y población por departamento en la República Argentina (datos del Censo 2022, INDEC y Ministerio de Capital Humano).

## Objetivo
Evaluar si existe una relación proporcional entre la cantidad de establecimientos educativos y de bibliotecas populares a nivel provincial y departamental, considerando la estructura poblacional y las particularidades territoriales de cada jurisdicción.

## Fuentes de Datos
- **Establecimientos Educativos (EE):** Padrón de establecimientos educativos (63.662 registros relevados en el análisis de calidad).
- **Bibliotecas Populares (BP):** Padrón de bibliotecas populares (1.902 registros analizados).
- **Población:** Datos por departamento/área del Censo 2022 (INDEC).

## Procesamiento, Modelado y Calidad de Datos
- **Normalización (1FN–3FN):** Detección de atributos no atómicos en EE (`mail`, `teléfono`) y dependencias transitivas/funcionales en EE y BP (`localidad`, `departamento`, `provincia`, `cod_tel`).
- **Auditoría de calidad:**
  - *Códigos postales en BP:* 243 de 1.902 registros presentaban formato alfanumérico frente a criterios numéricos.
  - *Completitud de correos en EE:* 12.354 de 63.662 registros sin `@` o dato faltante.
- **DER y Modelo Relacional:** Definición de entidades (`Establecimiento_Educativo`, `Biblioteca_Popular`, `Departamento`) y entidades débiles (`Comun` por nivel educativo/edad: jardín 3–5, primaria 6–12, secundaria 13–18; y `Poblacion` por departamento y edad).
- **Criterios de consistencia territorial:** Agrupación de comunas de CABA bajo el código `02000`, estandarización de códigos en Tierra del Fuego (`94007` Río Grande y `94014` Ushuaia) y detección del caso de Tolhuin entre fuentes.

## Hallazgos Principales
- **Sin proporcionalidad estricta, pero con tendencia:** No existe una proporción lineal uniforme entre EE y BP entre provincias con cantidades similares de bibliotecas, aunque en la mayoría de las jurisdicciones (19 de 23) los departamentos con mayor cantidad de EE también concentran la mayor cantidad de BP.
- **Oferta educativa por grupo etario:** Al comparar contra la población del rango etario correspondiente, la relación de jardines respecto a su grupo etario tiende a ser mayor que la de niveles primario y secundario.
- **Distribución y casos destacados:** Destacan concentraciones particulares como Confluencia (Neuquén) en cantidad de bibliotecas populares y el predominio de dominios como Hotmail, Gmail y Yahoo en los correos registrados de BP.

## Estructura del Repositorio
- `notebooks_o_scripts/` — Procesamiento con Python, consultas SQL en **DuckDB** y gráficos con **matplotlib**.
- `data/` — Datos originales (o referencias), tablas derivadas del modelo y salidas de consultas (`Resultado_Consulta_I.csv` – `IV.csv`).
- `anexo/` — Tablas anexo y material complementario.
- `docs/` — Informe completo del trabajo (`TP_DZN_Informe.docx`).

## Stack Tecnológico
- **Python**, **DuckDB** (SQL), **matplotlib**, **SQL / Modelado Relacional (DER)**, **Word / Documentación técnica**.

## Equipo y Rol
Trabajo práctico grupal realizado en el marco de *Laboratorio de Datos (FCEyN – UBA)* junto a **Blas Da Silva** y **Joaquín Zubiri**.
- **Mi aporte:** *(completá aquí tus tareas específicas, por ejemplo: limpieza/modelado, consultas SQL, visualizaciones o redacción/análisis)*.
