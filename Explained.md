# Dashboard de optimización y comparación de rutas de recogida de contenedores

## Descripción del proyecto

Este proyecto desarrolla una aplicación interactiva con **Streamlit** para analizar y comparar dos escenarios de optimización de la recogida de residuos en contenedores mediante dos tipos de vehículos: **TEX y ACE**.

El objetivo es facilitar la evaluación de las rutas de recogida, los recursos empleados y los resultados operativos de cada escenario, proporcionando información visual que permita identificar mejoras en la planificación del servicio.

## Objetivos

- Analizar y comparar dos escenarios de planificación de recogida.
- Evaluar el rendimiento de los vehículos TEX y ACE.
- Analizar el número de viajes y contenedores recogidos.
- Comparar los kilogramos recogidos, los kilómetros recorridos y los costes.
- Consultar las rutas y los horarios de cada viaje.
- Facilitar la interpretación de los resultados mediante gráficos y tablas interactivas.

## Datos utilizados

La aplicación trabaja con cuatro archivos CSV:

| Archivo | Descripción |
|---|---|
| `viajes_escenario1.csv` | Información de los viajes del escenario 1. |
| `paradas_escenario1.csv` | Información detallada de las paradas del escenario 1. |
| `viajes_escenario2.csv` | Información de los viajes del escenario 2. |
| `paradas_escenario2.csv` | Información detallada de las paradas del escenario 2. |

### Variables principales

**Datos de viajes:**
- Vehículo.
- Número de viaje.
- Hora de salida y regreso.
- Ruta.
- Número de contenedores.
- Kilogramos recogidos.
- Kilómetros recorridos.
- Coste del viaje.

**Datos de paradas:**
- Vehículo.
- Número de viaje.
- Identificador del contenedor.
- Hora de llegada.
- Inicio y fin del servicio.
- Kilómetros del tramo.

## Funcionalidades del dashboard

La aplicación incluye cinco apartados principales:

1. **Resumen:** presenta los principales indicadores de rendimiento de los escenarios.
2. **Escenario 1:** permite consultar los resultados y el comportamiento de los vehículos en el primer escenario.
3. **Escenario 2:** permite analizar los resultados del segundo escenario.
4. **Comparación:** muestra las diferencias entre ambos escenarios mediante indicadores, tablas y gráficos.
5. **Rutas y horarios:** permite seleccionar un vehículo y un viaje para consultar la secuencia de contenedores, los horarios y los kilómetros de cada tramo.

También permite exportar los resultados de comparación en formato CSV y Excel.

## Tecnologías utilizadas

- **Python:** lenguaje de programación principal.
- **Pandas y NumPy:** tratamiento y análisis de datos.
- **Streamlit:** desarrollo de la aplicación web interactiva.
- **Plotly:** visualización de indicadores y gráficos.
- **OR-Tools:** herramienta de optimización de rutas.
- **Scikit-learn:** herramientas de modelización y evaluación predictiva.
- **Matplotlib y Seaborn:** visualización y análisis exploratorio.

## Estructura del proyecto

```text
proyecto/
│
├── run_app.py
├── requirements.txt
├── viajes_escenario1.csv
├── paradas_escenario1.csv
├── viajes_escenario2.csv
├── paradas_escenario2.csv
└── README.md
```

## Instalación y ejecución

Clonar el repositorio:

```bash
git clone URL_DEL_REPOSITORIO
cd proyecto
```

Instalar las dependencias:

```bash
pip install -r requirements.txt
```

Ejecutar la aplicación:

```bash
streamlit run run_app.py
```

La aplicación se abrirá en el navegador.

## Despliegue

El dashboard está preparado para su publicación mediante **Streamlit Community Cloud**, conectando el repositorio de GitHub y seleccionando `run_app.py` como archivo principal.

## Resultado esperado

El proyecto proporciona una herramienta de apoyo a la toma de decisiones para evaluar diferentes alternativas de organización de la recogida de contenedores.

Mediante la comparación de los dos escenarios, se busca identificar posibles reducciones de kilómetros recorridos, costes y tiempos operativos, así como mejorar la utilización de los vehículos TEX y ACE.

---

**Proyecto de análisis y optimización de rutas de recogida de residuos.**
