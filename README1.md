# [Nombre del Proyecto] — Proyecto Final de Visualización de Datos

> **Puntaje total de la rúbrica:** 100 puntos
> **Autor(es):** [Nombre(s)]
> **Curso:** Visualización de Datos
> **Fecha:** [Fecha de entrega]

---

## 📌 Descripción general

Breve descripción del proyecto (2–3 oraciones): qué hace la visualización, para quién y por qué es útil.

---

## 1. Definición del problema y dominio *(Criterio 1 — 10 pts)*

- **Problema:** [Definir claramente el problema que se busca resolver.]
- **Relevancia:** [¿Por qué importa? ¿Qué necesidad real responde?]
- **Audiencia objetivo:** [¿Quién es el usuario final de la visualización? Identificar plenamente.]

> 🎯 *Meta rúbrica (Excelente):* problema claramente definido, relevante, audiencia plenamente identificada y la solución responde a una necesidad real.

## 2. Abstracción de datos — *What?* *(Criterio 2 — 10 pts)*

- **Fuente de datos:** [Origen del dataset, enlace o instrucciones de obtención.]
- **Datos y atributos seleccionados:** [Listar los atributos relevantes y su tipo (categórico, ordinal, cuantitativo, temporal...).]
- **Justificación de la selección:** [Por qué estos datos responden al problema.]
- **Transformaciones realizadas:** [Limpieza, agregaciones, normalizaciones, log-transformaciones, etc.]

> 🎯 *Meta rúbrica (Excelente):* selección correcta de datos y atributos, justificación de la elección, identificación de tipos de datos y transformaciones.

## 3. Abstracción de tareas — *Why?* *(Criterio 3 — 10 pts)*

- **Tareas analíticas que soporta la visualización:** [Ej. comparar, identificar tendencias, detectar outliers, explorar distribuciones...]
- **Preguntas que responde:** [Listar preguntas concretas alineadas con el problema.]
- **Alineación con el problema:** [Explicar cómo cada tarea se conecta con la necesidad del usuario.]

> 🎯 *Meta rúbrica (Excelente):* tareas y preguntas claramente definidas y alineadas con el problema.

## 4. Diseño de la visualización — *How?* *(Criterio 4 — 20 pts)* ⭐

- **Tipos de gráficos elegidos:** [Y por qué cada uno es el adecuado para la tarea.]
- **Codificaciones visuales:** [Posición, color, tamaño, forma... justificadas según los principios del curso.]
- **Interacciones:** [Filtros, tooltips, zoom, selección... y el valor que aportan al análisis.]
- **Justificación de cada decisión de diseño:** [Referenciar principios del curso (Munzner, Storytelling with Data).]

> 🎯 *Meta rúbrica (Excelente):* excelente selección de gráficos, codificaciones e interacciones; **todas** las decisiones justificadas según los principios del curso. *Este es el criterio con mayor peso (20 pts).*

## 5. Calidad visual y experiencia de usuario *(Criterio 5 — 10 pts)*

Checklist de diseño:
- [ ] Jerarquía visual clara
- [ ] Buen uso del color (paleta consistente, accesible para daltonismo)
- [ ] Tipografía consistente
- [ ] Etiquetas y leyendas claras
- [ ] Accesibilidad
- [ ] Diseño limpio, consistente y profesional

## 6. Storytelling y comunicación *(Criterio 6 — 15 pts)*

- **Historia/narrativa:** [¿Cuál es el mensaje principal? ¿Cuál es el arco narrativo?]
- **Contexto:** [Qué contexto se proporciona al usuario.]
- **Títulos informativos y anotaciones:** [Títulos que comunican conclusiones, no solo describen ejes.]
- **Énfasis visual:** [Cómo se dirige la atención hacia lo importante.]
- **Conclusiones respaldadas por los datos:** [Principales hallazgos.]

## 7. Implementación técnica *(Criterio 7 — 10 pts)*

### Requisitos

```
[Listar dependencias, ej. Python 3.11, streamlit, pandas, plotly...]
```

### Instalación

```bash
# Clonar el repositorio
git clone [url-del-repo]
cd [nombre-del-proyecto]

# Crear entorno e instalar dependencias
pip install -r requirements.txt
```

### Ejecución

```bash
[Comando para ejecutar, ej. streamlit run app.py]
```

### Estructura del proyecto

```
├── README.md
├── requirements.txt
├── data/                # Dataset o instrucciones de obtención
├── src/                 # Código fuente
├── notebooks/           # Análisis exploratorio (si aplica)
└── docs/                # Documento técnico (2–4 páginas)
```

> 🎯 *Meta rúbrica (Excelente):* proyecto funcional, **reproducible**, bien organizado y documentado; interacciones funcionales que aportan valor.

## 8. Presentación y defensa oral *(Criterio 8 — 10 pts)*

- Duración: **10–12 minutos**, con demostración en vivo del proyecto.
- Preparar defensa de cada decisión de diseño (Criterios 1–6 son la base de las preguntas).
- Demostrar dominio del proyecto y responder preguntas con solvencia.

## 9. Incorporación del feedback del Pitch *(Criterio 9 — 5 pts)*

| Observación recibida en el Pitch | Cambio realizado | Justificación |
|---|---|---|
| [Feedback 1] | [Qué se cambió] | [Por qué mejora el proyecto] |
| [Feedback 2] | [Qué se cambió] | [Por qué mejora el proyecto] |

---

## 🧩 Relación con el Modelo Anidado de Munzner

| Nivel del Modelo | Pregunta | Dónde se aborda |
|---|---|---|
| Domain Problem Characterization | ¿Cuál es el problema y quién es el usuario? | Sección 1 |
| Data Abstraction | **What?** ¿Qué datos serán visualizados? | Sección 2 |
| Task Abstraction | **Why?** ¿Qué tareas soporta la visualización? | Sección 3 |
| Idiom (Visual Encoding & Interaction) | **How?** ¿Cómo se representan los datos? | Secciones 4 y 5 |
| Algorithm | ¿Cómo se implementa la solución? | Sección 7 |

## 📖 Principios de *Storytelling with Data* aplicados

- [ ] Comprensión del contexto y de la audiencia
- [ ] Selección de la visualización más adecuada para comunicar el mensaje
- [ ] Eliminación de elementos innecesarios (*clutter*)
- [ ] Uso de énfasis visual para dirigir la atención
- [ ] Principios de diseño: alineación, contraste, espacio en blanco y consistencia
- [ ] Narrativa clara basada en los datos
- [ ] Comunicación efectiva de conclusiones y recomendaciones

---

## 📦 Entregables

1. **Código fuente** del proyecto (Jupyter Notebook, Quarto, aplicación o dashboard) → `src/` / `notebooks/`
2. **Conjunto de datos** utilizado o instrucciones para su obtención → `data/`
3. **Documento técnico** (2–4 páginas) → `docs/` — debe describir:
   - Problema y audiencia
   - Abstracción de datos (*What?*)
   - Abstracción de tareas (*Why?*)
   - Justificación del diseño (*How?*)
   - Principales hallazgos
4. **Presentación oral** (10–12 min) con demostración y defensa de decisiones de diseño
5. **Repositorio o carpeta reproducible** — este README debe permitir ejecutar el proyecto siguiendo las instrucciones

## 🧮 Resumen de puntajes

| # | Criterio | Puntos |
|---|---|---|
| 1 | Definición del problema y dominio | 10 |
| 2 | Abstracción de datos (What?) | 10 |
| 3 | Abstracción de tareas (Why?) | 10 |
| 4 | Diseño de la visualización (How?) | **20** |
| 5 | Calidad visual y experiencia de usuario | 10 |
| 6 | Storytelling y comunicación | 15 |
| 7 | Implementación técnica | 10 |
| 8 | Presentación y defensa oral | 10 |
| 9 | Incorporación del feedback del Pitch | 5 |
| | **TOTAL** | **100** |
