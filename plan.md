# Plan de Evolución y Escalabilidad: Dashboard de Ventas Inteligente

Este documento contiene la hoja de ruta (contexto) para llevar este proyecto a su versión final.

## 1. Interfaz de Carga de Archivos Múltiples (Para la Jefatura)
- Integración de `st.file_uploader` en el menú lateral de Streamlit.
- Soporte para subir múltiples archivos CSV (históricos, diarios, semanales, mensuales).
- Reemplazo del análisis de archivos locales fijos por un procesamiento 100% en memoria para que la aplicación sea universal.

## 2. Módulo de Objetivos SMART Generados por Data
- Nueva Pestaña o Sección "🎯 Metas SMART".
- El sistema calculará metas de mejora alcanzables basadas matemáticamente en la data procesada.
- **S**pecific, **M**easurable, **A**chievable, **R**elevant, **T**ime-bound.

## 3. Integración Quirúrgica de IA (Maximizando Tokens y Análisis de Vendedores)
- **Selector Dinámico:** Un campo seguro en la barra lateral para pegar la `API Key` y seleccionar qué modelo utilizar (OpenAI, Gemini, Claude).
- Selección exclusiva de chats críticos ("Abiertos/Estancados" o "Ventas Cerradas") para ahorrar tokens.
- Extracción de un fragmento conciso (últimos mensajes) para reducir el costo de procesamiento por llamada.
- **Botón "Evaluar con IA":** En el visualizador de chat, para lanzar el análisis manual.
- **Resultado Estructurado de la IA:**
  1. **Recomendación Individual:** Feedback concreto sobre la objeción del cliente y qué pudo haber hecho mejor el vendedor.
  2. **Calificación (Score):** Una calificación del 1 al 10 para el vendedor evaluando empatía, rapidez y técnica de venta.

## 4. Empaquetado e Instalación Fácil en Windows
- Creación de `requirements.txt` con librerías exactas (`streamlit`, `pandas`, `plotly`, `openpyxl`, etc.).
- Creación de un script instalador `INICIAR_DASHBOARD.bat` para que la jefa solo le dé doble clic, el cual instalará automáticamente todo e iniciará el servidor en su navegador web.

## 5. Issues y Fixes Pendientes (Deuda Técnica)
- **Fix PDF Cortado:** Mejorar la generación y diseño del PDF nativo. Actualmente, algunas gráficas se pueden ver cortadas al momento de guardar desde la impresión del navegador. Se debe explorar una librería backend (como fpdf2) o mejorar el CSS.
