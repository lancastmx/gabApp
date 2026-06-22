import streamlit as st
import pandas as pd
import plotly.express as px
from procesar_ventas import procesar_datos_crudos
import io

# Configurar la página
st.set_page_config(page_title="Dashboard de Vendedores", page_icon="📊", layout="wide")

# CSS Mágico para arreglar la exportación a PDF (Oculta sidebar y ajusta anchos)
st.markdown("""
<style>
@media print {
    [data-testid="stSidebar"] { display: none !important; }
    header { display: none !important; }
    .block-container {
        max-width: 100% !important;
        padding-top: 0 !important;
        margin: 0 !important;
    }
    .stPlotlyChart { page-break-inside: avoid !important; }
    /* Para evitar que se corten tablas o elementos */
    div[data-testid="stVerticalBlock"] { page-break-inside: auto !important; }
}
</style>
""", unsafe_allow_html=True)

st.title("📊 Rendimiento de Vendedores (Chat)")
st.markdown("Visualización interactiva de los KPIs de ventas.")

import os

st.sidebar.title("⚙️ Configuración y Datos")

# --- Lógica de Base de Datos Maestra ---
MASTER_CSV = 'base_de_datos_maestra.csv'

# 1. Cargar datos históricos si existen
if os.path.exists(MASTER_CSV):
    df_crudo = pd.read_csv(MASTER_CSV, dtype={'Message ID': str, 'Contact ID': str})
else:
    df_crudo = pd.DataFrame()

EVAL_CSV = 'evaluaciones_ia.csv'
if os.path.exists(EVAL_CSV):
    df_evals = pd.read_csv(EVAL_CSV, dtype={'Contact ID': str})
else:
    df_evals = pd.DataFrame(columns=['Fecha_Analisis', 'Fecha_Conversacion', 'Contact ID', 'ID_Vendedor', 'Modelo_IA', 'Estado_Venta', 'Empatia', 'Velocidad_Percibida', 'Intento_Cierre', 'Manejo_Objeciones', 'Calificacion_Global', 'Feedback'])

# 2. Uploader para INYECTAR nuevos datos
archivos_subidos = st.sidebar.file_uploader("📂 Agregar reportes nuevos (CSV)", accept_multiple_files=True, type=['csv'])

if archivos_subidos:
    dfs_nuevos = [pd.read_csv(file, dtype={'Message ID': str, 'Contact ID': str}) for file in archivos_subidos]
    df_nuevos = pd.concat(dfs_nuevos, ignore_index=True)
    
    if not df_crudo.empty:
        df_crudo = pd.concat([df_crudo, df_nuevos], ignore_index=True)
    else:
        df_crudo = df_nuevos
        
    # Eliminar duplicados usando 'Message ID' (identificador único de cada mensaje de WhatsApp)
    df_crudo = df_crudo.drop_duplicates(subset=['Message ID'], keep='last')
    
    # Guardar silenciosamente la nueva base maestra
    df_crudo.to_csv(MASTER_CSV, index=False)
    st.sidebar.success("✅ Base de Datos actualizada y guardada.")

if df_crudo.empty:
    st.title("📊 Bienvenido al Dashboard Inteligente de Ventas")
    st.info("👈 La base de datos está vacía. Por favor, sube tu primer archivo CSV en el menú lateral.")
    st.stop()

# --- Filtro de Fechas ---
st.sidebar.divider()
st.sidebar.markdown("**📅 Filtrar por Rango de Fecha:**")

# Convertir a datetime de pandas para poder filtrar por fecha
df_crudo['Date & Time'] = pd.to_datetime(df_crudo['Date & Time'], errors='coerce')
df_crudo = df_crudo.dropna(subset=['Date & Time'])

min_date = df_crudo['Date & Time'].min().date()
max_date = df_crudo['Date & Time'].max().date()

fechas = st.sidebar.date_input("Selecciona el rango:", [min_date, max_date], min_value=min_date, max_value=max_date)

if len(fechas) == 2:
    start_date, end_date = fechas
    mask = (df_crudo['Date & Time'].dt.date >= start_date) & (df_crudo['Date & Time'].dt.date <= end_date)
    df_filtrado = df_crudo.loc[mask].copy()
else:
    df_filtrado = df_crudo.copy()

if df_filtrado.empty:
    st.warning("⚠️ No hay conversaciones en este rango de fechas.")
    st.stop()

# Procesar datos usando los filtrados
df_base, df_metricas, df_funnel, df_global, df_estado = procesar_datos_crudos(df_filtrado)

# Botón mágico para imprimir a PDF en el sidebar
st.sidebar.divider()
st.sidebar.markdown("**Opciones de Exportación:**")
import streamlit.components.v1 as components
with st.sidebar:
    components.html(
        """
        <script>
        function printPage() {
            window.parent.print();
        }
        </script>
        <button onclick="printPage()" style="width:100%; padding:10px; background-color:#FF4B4B; color:white; border:none; border-radius:5px; cursor:pointer; font-weight:bold; font-family:sans-serif;">
            📥 Descargar como PDF (Reporte Completo)
        </button>
        <p style="font-size: 11px; color: gray; font-family: sans-serif; text-align: center; margin-top: 5px;">
            En la ventana, elige "Guardar como PDF".
        </p>
        """,
        height=85
    )

st.sidebar.divider()
st.sidebar.markdown("**🧠 Motor de Inteligencia Artificial**")

proveedor_ia = st.sidebar.selectbox("Proveedor de IA:", ["OpenAI", "Google Gemini"])

if proveedor_ia == "OpenAI":
    opciones_modelos = ["gpt-3.5-turbo", "gpt-4o-mini", "gpt-4o"]
else:
    opciones_modelos = ["gemini-3.5-flash", "gemini-3.1-pro", "gemini-3.1-flash-lite"]

modelo_seleccionado = st.sidebar.selectbox("Selecciona el modelo exacto:", opciones_modelos)
api_key = st.sidebar.text_input(f"Ingresa tu API Key de {proveedor_ia}:", type="password", help="Tu llave privada para usar los tokens. No se guarda en ningún lado.")

if True:
    
    st.header("🌪️ Embudo de Atención General")
    st.markdown("Muestra cuántas conversaciones inician, cuántas filtra el Bot y cuántas llegan a un Vendedor Humano.")
    fig_funnel = px.funnel(df_funnel, x='Cantidad', y='Etapa', color_discrete_sequence=['#ff6b6b'])
    st.plotly_chart(fig_funnel, width='stretch')
    
    st.divider()

    st.header("🏆 KPIs por Vendedor")
    
    # Asegurar que el ID_Vendedor sea texto (Plotly lo tomará como categoría)
    df_metricas['ID_Vendedor'] = df_metricas['ID_Vendedor'].astype(str)
    
    col1, col2, col3, col_cierres = st.columns(4)
    
    with col1:
        st.subheader("Tiempo Promedio de Respuesta (Minutos)")
        st.markdown("Menor es mejor.")
        fig_tiempo = px.bar(
            df_metricas.sort_values('Tiempo_Respuesta_Promedio_Min'), 
            x='ID_Vendedor', 
            y='Tiempo_Respuesta_Promedio_Min',
            color='Tiempo_Respuesta_Promedio_Min',
            color_continuous_scale='RdYlGn_r',
            text='Tiempo_Respuesta_Promedio_Min'
        )
        fig_tiempo.update_traces(texttemplate='%{text} min', textposition='outside')
        st.plotly_chart(fig_tiempo, width='stretch')
        
    with col2:
        st.subheader("Volumen de Mensajes Enviados")
        fig_volumen = px.bar(
            df_metricas.sort_values('Total_Mensajes_Enviados', ascending=False), 
            x='ID_Vendedor', 
            y='Total_Mensajes_Enviados',
            color='Total_Mensajes_Enviados',
            color_continuous_scale='Blues',
            text='Total_Mensajes_Enviados'
        )
        fig_volumen.update_xaxes(type='category')
        st.plotly_chart(fig_volumen, width='stretch')
        
    with col3:
        st.subheader("Total de Conversaciones")
        fig_conv = px.bar(
            df_metricas.sort_values('Total_Conversaciones', ascending=False), 
            x='ID_Vendedor', 
            y='Total_Conversaciones',
            color='Total_Conversaciones',
            color_continuous_scale='Purples',
            text='Total_Conversaciones'
        )
        fig_conv.update_xaxes(type='category')
        st.plotly_chart(fig_conv, width='stretch')
        
    with col_cierres:
        st.subheader("Ventas Cerradas (Aprox)")
        st.markdown("Conversaciones con pago.")
        fig_cierres = px.bar(
            df_metricas.sort_values('Ventas_Cerradas_Aprox', ascending=False), 
            x='ID_Vendedor', 
            y='Ventas_Cerradas_Aprox',
            color='Ventas_Cerradas_Aprox',
            color_continuous_scale='Oranges',
            text='Ventas_Cerradas_Aprox'
        )
        fig_cierres.update_xaxes(type='category')
        st.plotly_chart(fig_cierres, width='stretch')

    st.divider()
    
    st.header("📈 Cotizaciones y Otros Indicadores")
    col4, col5, col6 = st.columns(3)
    
    with col4:
        st.subheader("Cotizaciones Enviadas (Aprox)")
        fig_cotiz = px.bar(
            df_metricas.sort_values('Cotizaciones_Enviadas', ascending=False), 
            x='ID_Vendedor', 
            y='Cotizaciones_Enviadas',
            color='Cotizaciones_Enviadas',
            color_continuous_scale='Greens',
            text='Cotizaciones_Enviadas'
        )
        fig_cotiz.update_xaxes(type='category')
        st.plotly_chart(fig_cotiz, width='stretch')
        
    with col5:
        st.subheader("Extensión Promedio de Mensaje (Caracteres)")
        fig_ext = px.bar(
            df_metricas, 
            x='ID_Vendedor', 
            y='Extension_Promedio_Respuestas',
            color_discrete_sequence=['#5c3c92']
        )
        fig_ext.update_xaxes(type='category')
        st.plotly_chart(fig_ext, width='stretch')
        
    with col6:
        st.subheader("Uso de Adjuntos (Fotos/Docs)")
        fig_adj = px.pie(
            df_metricas, 
            names='ID_Vendedor', 
            values='Mensajes_Con_Adjuntos',
            hole=0.4
        )
        st.plotly_chart(fig_adj, width='stretch')
        
    st.divider()
    
    # ---------------------------------------------
    # NUEVA SECCIÓN: METAS SMART AUTOMÁTICAS
    # ---------------------------------------------
    st.header("🎯 Objetivos SMART Sugeridos")
    st.markdown("Basado en el análisis de datos de tu equipo en este periodo, el sistema propone las siguientes metas estratégicas:")
    
    if not df_metricas.empty and len(df_metricas) >= 2:
        idx_max_time = df_metricas['Tiempo_Respuesta_Promedio_Min'].idxmax()
        idx_min_time = df_metricas['Tiempo_Respuesta_Promedio_Min'].idxmin()
        vendedor_lento = df_metricas.loc[idx_max_time]
        vendedor_rapido = df_metricas.loc[idx_min_time]
        
        col_s, col_m, col_a, col_r, col_t = st.columns(5)
        
        meta_tiempo = max(5, vendedor_lento['Tiempo_Respuesta_Promedio_Min'] * 0.5)
        
        with col_s:
            st.markdown("### 🎯 **S**")
            st.markdown("**Específico (Acción)**")
            st.info(f"Implementar una política de 'Primer Contacto Rápido' (ej. uso de respuestas predefinidas en WhatsApp) para el ejecutivo **{vendedor_lento['ID_Vendedor']}**.")
            
        with col_m:
            st.markdown("### 📏 **M**")
            st.markdown("**Medible (Métrica)**")
            st.info(f"El indicador a medir es el *Tiempo de Respuesta Promedio*. La meta numérica es disminuirlo de **{vendedor_lento['Tiempo_Respuesta_Promedio_Min']:.0f} min** a **{meta_tiempo:.0f} min**.")
            
        with col_a:
            st.markdown("### 💪 **A**")
            st.markdown("**Alcanzable (Realista)**")
            st.info(f"Es alcanzable porque el sistema actual lo permite; **{vendedor_rapido['ID_Vendedor']}** ya sostiene un promedio operativo de **{vendedor_rapido['Tiempo_Respuesta_Promedio_Min']:.0f} min**.")
            
        with col_r:
            st.markdown("### 🚀 **R**")
            st.markdown("**Relevante (Impacto)**")
            st.info("Atender al prospecto 'en caliente' evita fugas de atención y aumenta directamente nuestra tasa de conversión a *Ventas Cerradas*.")
            
        with col_t:
            st.markdown("### ⏱️ **T**")
            st.markdown("**Temporal (Plazo)**")
            st.info("Lograr y estabilizar esta métrica en un plazo de **14 días**, con revisiones de progreso al final de cada semana.")
    else:
        st.info("Se necesitan datos de al menos 2 vendedores para generar comparativas y objetivos automáticos.")

    st.divider()
    
    st.header("🤖 Resumen Global de Actores (Humanos y Bots)")
    st.markdown("Comparativa de todas las conversaciones y mensajes manejados por cada entidad en el sistema.")
    st.dataframe(df_global)
    
    st.divider()
    
    st.header("💬 Auditoría de Conversaciones por Vendedor")
    st.markdown("Filtra por vendedor y selecciona un chat específico para evaluar su desempeño usando IA.")
    
    vendedores_lista = [v for v in df_base['Nombre_Vendedor'].dropna().unique() if 'N/A' not in str(v)]
    vendedor_sel = st.selectbox("1. Selecciona un Vendedor:", vendedores_lista)
    if vendedor_sel:
        # Obtener los IDs de conversación en los que participó este vendedor
        df_vendedor = df_base[df_base['Nombre_Vendedor'] == vendedor_sel]
        contactos = df_vendedor['Contact ID'].unique()
        
        # --- Identificar cuáles están evaluados ---
        evaluados_por_vendedor = []
        if not df_evals.empty:
            evaluados_por_vendedor = df_evals[df_evals['ID_Vendedor'] == vendedor_sel]['Contact ID'].astype(str).unique()
            
        opciones_contacto = []
        for c in contactos:
            if str(c) in evaluados_por_vendedor:
                opciones_contacto.append(f"{c} ✅ Evaluado")
            else:
                opciones_contacto.append(f"{c} ⏳ Pendiente")
                
        total_evaluados = len([opt for opt in opciones_contacto if '✅' in opt])
        pendientes = [str(c) for c in contactos if str(c) not in evaluados_por_vendedor]
        
        contacto_sel_str = st.selectbox(
            f"2. Selecciona una Conversación (Progreso: {total_evaluados}/{len(contactos)} evaluadas):", 
            opciones_contacto
        )
        
        # Extraer el ID real (el primer token antes del espacio)
        contacto_sel = contacto_sel_str.split(" ")[0]
        
        if contacto_sel:
            # Traer todo el historial de ese Contact ID
            chat_historial = df_base[df_base['Contact ID'] == contacto_sel].copy()
            chat_historial = chat_historial.sort_values('Date & Time')
            
            # Limpiar tabla para lectura
            chat_vista = chat_historial[['Date & Time', 'Sender Type', 'Nombre_Vendedor', 'Texto_Limpio']].copy()
            chat_vista.rename(columns={
                'Date & Time': 'Fecha y Hora',
                'Sender Type': 'Tipo Emisor',
                'Texto_Limpio': 'Mensaje'
            }, inplace=True)
            
            st.dataframe(chat_vista, width='stretch', hide_index=True)
            
            # --- INTEGRACIÓN DE INTELIGENCIA ARTIFICIAL ESTRUCTURADA ---
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown("### 🧠 Auditoría Quirúrgica con Inteligencia Artificial")
            
            with st.expander("ℹ️ Ver Criterios de Evaluación del Algoritmo"):
                st.markdown("""
                Para evitar sesgos y que parezca "magia", el sistema instruye a la Inteligencia Artificial a leer **toda la conversación completa** desde el primer saludo hasta la despedida, y calificar estrictamente del **1 al 10** los siguientes parámetros del vendedor:
                * **📦 Estado de Venta:** Analiza toda la conversación y determina si la venta resultó CERRADA (ej. el cliente pagó o se generó factura), PENDIENTE (ej. se requiere seguimiento posterior) o ABIERTA (ej. primer contacto o cliente indeciso sin resolución).
                * **🤝 Empatía:** Evalúa el tacto, la calidez y la atención al detalle (penaliza si el trato es robótico o si se equivocan en el nombre del cliente).
                * **⚡ Velocidad (Ritmo):** Evalúa si el vendedor mantuvo fluida la atención o si hizo preguntas repetitivas que ya habían sido respondidas arriba.
                * **💰 Intento de Cierre:** Evalúa la proactividad del vendedor para forzar sanamente la venta (pedir datos de envío, mandar métodos de pago o factura).
                * **🛡️ Manejo de Objeciones:** Evalúa la habilidad del vendedor para resolver dudas técnicas o bloqueos por parte del cliente.
                * **🥇 Calificación Global:** Nota ponderada del desempeño general.
                
                *Nota: La IA recibe instrucciones de enfocarse ÚNICAMENTE en las acciones del vendedor seleccionado.*
                """)
                
            def ejecutar_evaluacion_ia(chat_df, contacto_id):
                mensajes_contexto = chat_df.to_dict('records')
                prompt = f"""
                Eres un experto Director de Ventas. Analiza la siguiente conversación COMPLETA de WhatsApp entre el equipo de ventas y un cliente potencial:
                {mensajes_contexto}
                
                IMPORTANTE: Estás evaluando ÚNICA Y EXCLUSIVAMENTE el desempeño del vendedor llamado: **{vendedor_sel}**. 
                Ignora las intervenciones de otros vendedores (como Gabriela, Luis, u otros). Tu calificación y tu feedback deben ir dirigidos directamente a evaluar lo que hizo {vendedor_sel}.
                
                Debes devolver tu respuesta ESTRICTAMENTE en formato JSON puro, sin backticks ni markdown, con las siguientes claves exactas:
                {{
                  "estado_venta": "<Elige estrictamente una de estas 3 palabras: 'CERRADA', 'PENDIENTE', o 'ABIERTA' basándote en el desenlace del chat>",
                  "calificacion_global": <numero del 1 al 10>,
                  "empatia": <numero del 1 al 10 evaluando su calidez y tono>,
                  "velocidad_percibida": <numero del 1 al 10 evaluando si mantuvo el ritmo>,
                  "intento_cierre": <numero del 1 al 10 evaluando si propuso avanzar a la venta>,
                  "manejo_objeciones": <numero del 1 al 10 evaluando resolucion de dudas>,
                  "feedback_cualitativo": "<Genera el feedback ESTRICTAMENTE estructurado bajo la metodología SMART usando Markdown. Ejemplo: '\\n**🎯 Específico:** Acción concreta que debe corregir.\\n**📏 Medible:** Cómo mediremos esa acción.\\n**💪 Alcanzable:** Por qué es realista lograrlo.\\n**🚀 Relevante:** Por qué esto le ayudará a cerrar la venta.\\n**⏱️ Temporal:** Cuándo debe aplicarlo exactamente en su siguiente contacto con este cliente.'>"
                }}
                """
                import json
                import datetime
                
                resultado_str = ""
                if proveedor_ia == "OpenAI":
                    from openai import OpenAI
                    client = OpenAI(api_key=api_key)
                    response = client.chat.completions.create(
                        model=modelo_seleccionado,
                        response_format={"type": "json_object"},
                        messages=[{"role": "user", "content": prompt}]
                    )
                    resultado_str = response.choices[0].message.content
                else:
                    from google import genai
                    from google.genai import types
                    client = genai.Client(api_key=api_key)
                    response = client.models.generate_content(
                        model=modelo_seleccionado,
                        contents=prompt,
                        config=types.GenerateContentConfig(
                            response_mime_type="application/json",
                        )
                    )
                    resultado_str = response.text
                
                datos_ia = json.loads(resultado_str.strip('`').replace('json\n','').strip())
                
                try:
                    fecha_chat = pd.to_datetime(chat_df['Date & Time'].iloc[0]).strftime('%Y-%m-%d')
                except Exception as e:
                    fecha_chat = datetime.datetime.now().strftime('%Y-%m-%d')
                    
                nuevo_registro = pd.DataFrame([{
                    'Fecha_Analisis': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    'Fecha_Conversacion': fecha_chat,
                    'Contact ID': contacto_id,
                    'ID_Vendedor': vendedor_sel,
                    'Modelo_IA': modelo_seleccionado,
                    'Estado_Venta': datos_ia.get('estado_venta', 'Desconocido').upper(),
                    'Empatia': datos_ia.get('empatia', 0),
                    'Velocidad_Percibida': datos_ia.get('velocidad_percibida', 0),
                    'Intento_Cierre': datos_ia.get('intento_cierre', 0),
                    'Manejo_Objeciones': datos_ia.get('manejo_objeciones', 0),
                    'Calificacion_Global': datos_ia.get('calificacion_global', 0),
                    'Feedback': datos_ia.get('feedback_cualitativo', '')
                }])
                return nuevo_registro

            col_b1, col_b2 = st.columns(2)
            
            with col_b1:
                if st.button(f"✨ Evaluar ESTE Chat ({modelo_seleccionado})", type="primary", width='stretch'):
                    if not api_key:
                        st.error(f"⚠️ Por favor ingresa tu API Key de {proveedor_ia} en la barra lateral.")
                    else:
                        with st.spinner(f"Analizando conversación con {modelo_seleccionado}..."):
                            try:
                                n_reg = ejecutar_evaluacion_ia(chat_vista, contacto_sel)
                                if df_evals.empty:
                                    df_evals = n_reg
                                else:
                                    df_evals = pd.concat([df_evals, n_reg], ignore_index=True)
                                    df_evals = df_evals.drop_duplicates(subset=['Contact ID', 'ID_Vendedor'], keep='last')
                                df_evals.to_csv(EVAL_CSV, index=False)
                                st.success("✅ Guardado en base de datos de IA.")
                            except Exception as e:
                                st.error(f"Error de conexión o JSON con la IA. Detalle: {e}")
                                
            with col_b2:
                if st.button(f"🤖 Evaluar TODOS los Pendientes ({len(pendientes)})", type="secondary", width='stretch'):
                    if not api_key:
                        st.error(f"⚠️ Por favor ingresa tu API Key en la barra lateral.")
                    elif not pendientes:
                        st.info("¡Felicidades! No hay chats pendientes de evaluar para este vendedor.")
                    else:
                        import time
                        progreso_bar = st.progress(0)
                        status_text = st.empty()
                        
                        exitos = 0
                        for i, cid in enumerate(pendientes):
                            status_text.markdown(f"⏳ **Procesando {i+1} de {len(pendientes)}...** (Contacto: `{cid}`)")
                            chat_loop = df_vendedor[df_vendedor['Contact ID'] == cid]
                            try:
                                reg = ejecutar_evaluacion_ia(chat_loop, cid)
                                
                                # Guardar incrementalmente en CSV por si el proceso se interrumpe
                                if df_evals.empty:
                                    df_evals = reg
                                else:
                                    df_evals = pd.concat([df_evals, reg], ignore_index=True)
                                    df_evals = df_evals.drop_duplicates(subset=['Contact ID', 'ID_Vendedor'], keep='last')
                                df_evals.to_csv(EVAL_CSV, index=False)
                                exitos += 1
                            except Exception as e:
                                st.error(f"Falló el contacto {cid}: {e}. (Posible límite de velocidad de IA alcanzado).")
                                break
                            
                            progreso_bar.progress((i + 1) / len(pendientes))
                            if i < len(pendientes) - 1:
                                time.sleep(4.1) # 15 RPM límite de Gemini Free
                                
                        status_text.success(f"¡Volcado Masivo Completado! Se evaluaron {exitos} conversaciones de {len(pendientes)}.")
            
            # --- MOSTRAR RESULTADO HISTÓRICO O ACTUAL DE ESTE CHAT ---
            if not df_evals.empty:
                eval_actual = df_evals[(df_evals['Contact ID'] == contacto_sel) & (df_evals['ID_Vendedor'] == vendedor_sel)]
                if not eval_actual.empty:
                    fila = eval_actual.iloc[0]
                    st.markdown("### 📊 Métricas de Inteligencia Artificial")
                    st.markdown(f"*(Evaluado por {fila['Modelo_IA']})*")
                    
                    c1, c2, c3, c4, c5, c6 = st.columns(6)
                    c1.metric("📦 Estado", f"{fila.get('Estado_Venta', 'N/A')}")
                    c2.metric("🥇 Global", f"{fila['Calificacion_Global']}/10")
                    c3.metric("🤝 Empatía", f"{fila['Empatia']}/10")
                    c4.metric("⚡ Velocidad", f"{fila['Velocidad_Percibida']}/10")
                    c5.metric("💰 Cierre", f"{fila['Intento_Cierre']}/10")
                    c6.metric("🛡️ Objeciones", f"{fila['Manejo_Objeciones']}/10")
                    
                    st.info(f"**💡 Feedback del Director:**\n\n{fila['Feedback']}")
            
    st.divider()

    st.header("📋 Datos Base Completos")
    st.dataframe(df_base)
    
    st.divider()
    
    st.header("📈 Evolución de Habilidades (IA)")
    st.markdown("Visualiza el progreso de las habilidades blandas de tus vendedores a través del tiempo, evaluado quirúrgicamente por la Inteligencia Artificial.")
    
    if df_evals.empty:
        st.info("Aún no hay suficientes evaluaciones para graficar. Evalúa algunas conversaciones en la pestaña 'Auditoría Individual'.")
    else:
        # Asegurar compatibilidad si el CSV viejo no tenía Fecha_Conversacion
        if 'Fecha_Conversacion' not in df_evals.columns:
            df_evals['Fecha_Conversacion'] = df_evals['Fecha_Analisis'].str[:10]
        
        # Limpiar NaNs en fechas
        df_evals['Fecha_Conversacion'] = df_evals['Fecha_Conversacion'].fillna(df_evals['Fecha_Analisis'].str[:10])
        
        df_evals_plot = df_evals.copy()
        
        # --- 1. FORZAR DATOS NUMÉRICOS PARA LAS GRÁFICAS ---
        cols_numericas = ['Calificacion_Global', 'Empatia', 'Velocidad_Percibida', 'Intento_Cierre', 'Manejo_Objeciones']
        for col in cols_numericas:
            df_evals_plot[col] = pd.to_numeric(df_evals_plot[col], errors='coerce').fillna(0)
            
        # --- 2. FILTRO DE RANGO DE FECHAS Y VISTA ---
        df_evals_plot['Fecha_Conversacion'] = pd.to_datetime(df_evals_plot['Fecha_Conversacion']).dt.date
        
        st.markdown("### 📈 Gráficas de Control Estadístico X-R")
        st.markdown("Estas gráficas evalúan el rendimiento bajo los estándares de control de calidad Seis Sigma.")
        
        col_filtros1, col_filtros2 = st.columns(2)
        with col_filtros1:
            vendedores_evaluados = df_evals_plot['ID_Vendedor'].unique().tolist()
            opciones_xr = ["Global del Equipo"] + vendedores_evaluados
            # Preseleccionar el vendedor que el usuario está viendo arriba, si existe
            idx_defecto = opciones_xr.index(vendedor_sel) if vendedor_sel in opciones_xr else 0
            filtro_xr = st.selectbox("Filtrar Análisis X-R por Vendedor:", opciones_xr, index=idx_defecto)
            
        with col_filtros2:
            min_eval_date = df_evals_plot['Fecha_Conversacion'].min()
            max_eval_date = df_evals_plot['Fecha_Conversacion'].max()
            fechas_xr = st.date_input("Filtrar por Fecha de la Venta:", [min_eval_date, max_eval_date], min_value=min_eval_date, max_value=max_eval_date)
            
        if len(fechas_xr) == 2:
            f_in, f_fi = fechas_xr
        elif len(fechas_xr) == 1:
            f_in, f_fi = fechas_xr[0], fechas_xr[0]
        else:
            f_in, f_fi = min_eval_date, max_eval_date
            
        df_evals_plot = df_evals_plot[(df_evals_plot['Fecha_Conversacion'] >= f_in) & (df_evals_plot['Fecha_Conversacion'] <= f_fi)]
        
        try:
            if df_evals_plot.empty:
                st.warning("⚠️ No hay evaluaciones guardadas en el rango de fechas seleccionado.")
            else:
                df_evals_plot = df_evals_plot.sort_values('Fecha_Conversacion')
                import plotly.graph_objects as go
                
                if filtro_xr == "Global del Equipo":
                    df_filtro_xr = df_evals_plot
                    titulo_extra = "(Global del Equipo)"
                else:
                    df_filtro_xr = df_evals_plot[df_evals_plot['ID_Vendedor'] == filtro_xr]
                    titulo_extra = f"({filtro_xr})"
                    
                # Agrupar por día para calcular Media (X-bar) y Rango (R)
                df_tendencia = df_filtro_xr.groupby('Fecha_Conversacion').agg(
                    X_bar=('Calificacion_Global', 'mean'),
                    Rango=('Calificacion_Global', lambda x: x.max() - x.min()),
                    Conteo=('Calificacion_Global', 'count')
                ).reset_index()
                
                # Promedios globales
                x_double_bar = df_tendencia['X_bar'].mean()
                r_bar = df_tendencia['Rango'].mean()
                
                # Constantes Seis Sigma para Control X-R basadas en tamaño de muestra (n)
                constantes_xr = {
                    2: [1.880, 0, 3.267],
                    3: [1.023, 0, 2.574],
                    4: [0.729, 0, 2.282],
                    5: [0.577, 0, 2.114],
                    6: [0.483, 0, 2.004],
                    7: [0.419, 0.076, 1.924],
                    8: [0.373, 0.136, 1.864],
                    9: [0.337, 0.184, 1.816],
                    10: [0.308, 0.223, 1.777]
                }
                
                # Calcular n promedio para sacar constantes
                import math
                n_promedio = df_tendencia['Conteo'].mean()
                n_idx = 2 if math.isnan(n_promedio) else max(2, min(10, round(n_promedio)))
                A2, D3, D4 = constantes_xr[n_idx]
                
                # Calcular Limites de Control
                lcs_x = x_double_bar + (A2 * r_bar)
                lci_x = x_double_bar - (A2 * r_bar)
                
                lcs_r = D4 * r_bar
                lci_r = D3 * r_bar
                
                # 1. Gráfica X-barra
                fig_x = go.Figure()
                fig_x.add_trace(go.Scatter(x=df_tendencia['Fecha_Conversacion'], y=df_tendencia['X_bar'], mode='lines+markers', name='Media Diaria (X̄)', line=dict(color='blue', width=3), marker=dict(size=8)))
                fig_x.add_hline(y=x_double_bar, line_dash="solid", line_color="green", annotation_text=f"Línea Central (X̿): {x_double_bar:.2f}", annotation_position="top left")
                fig_x.add_hline(y=lcs_x, line_dash="dash", line_color="red", annotation_text=f"LCS: {lcs_x:.2f}", annotation_position="top left")
                fig_x.add_hline(y=max(0, lci_x), line_dash="dash", line_color="red", annotation_text=f"LCI: {max(0, lci_x):.2f}", annotation_position="bottom left")
                
                fig_x.update_layout(title=f"Gráfica X: Promedio de Calificación Diaria {titulo_extra}", yaxis_title="Calificación (1-10)", xaxis_title="Fecha de la Venta")
                fig_x.update_yaxes(range=[0, 10.5])
                st.plotly_chart(fig_x, width='stretch')
                
                # 2. Gráfica R
                fig_r = go.Figure()
                fig_r.add_trace(go.Scatter(x=df_tendencia['Fecha_Conversacion'], y=df_tendencia['Rango'], mode='lines+markers', name='Rango Diario (R)', line=dict(color='orange', width=3), marker=dict(size=8)))
                fig_r.add_hline(y=r_bar, line_dash="solid", line_color="green", annotation_text=f"Línea Central (R̄): {r_bar:.2f}", annotation_position="top left")
                fig_r.add_hline(y=lcs_r, line_dash="dash", line_color="red", annotation_text=f"LCS: {lcs_r:.2f}", annotation_position="top left")
                fig_r.add_hline(y=max(0, lci_r), line_dash="dash", line_color="red", annotation_text=f"LCI: {max(0, lci_r):.2f}", annotation_position="bottom left")
                
                fig_r.update_layout(title=f"Gráfica R: Variabilidad Diaria {titulo_extra}", yaxis_title="Rango (Max - Min)", xaxis_title="Fecha de la Venta")
                st.plotly_chart(fig_r, width='stretch')
                
                st.markdown("### 🗃️ Registro Crudo de Evaluaciones")
                st.dataframe(df_evals_plot[['Fecha_Conversacion', 'ID_Vendedor', 'Contact ID', 'Estado_Venta', 'Calificacion_Global', 'Modelo_IA']], width='stretch', hide_index=True)
        except Exception as e:
            st.error(f"Error interno al renderizar gráficas: {e}")
