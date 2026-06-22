import pandas as pd
import json
import os

def procesar_datos_crudos(df):
    """
    Procesa un DataFrame crudo y devuelve los dataframes necesarios para el dashboard.
    """
    # 2. Convertir la columna de fecha a un formato que Python entienda cronológicamente
    df['Date & Time'] = pd.to_datetime(df['Date & Time'], errors='coerce')
    
    # Ordenar estrictamente por Cliente (Contact ID) y Fecha para no mezclar conversaciones
    df = df.sort_values(by=['Contact ID', 'Date & Time']).reset_index(drop=True)
    
    # 3. Limpiar y extraer el texto de la columna 'Content' (JSON)
    def extraer_texto_plano(content_str):
        try:
            # Intentar cargar el string como JSON
            data = json.loads(content_str)
            if 'text' in data:
                return data['text']
            elif 'attachment' in data:
                # Si es una imagen o archivo, dejamos una etiqueta descriptiva
                tipo_adjunto = data['attachment'].get('type', 'archivo')
                return f"[Adjunto enviado: {tipo_adjunto}]"
            return ""
        except Exception:
            # Si no es un JSON válido, conservar el texto original limpio
            return str(content_str).strip()
            
    print("Limpiando mensajes y parseando JSON...")
    df['Texto_Limpio'] = df['Content'].apply(extraer_texto_plano)
    df['Longitud_Mensaje_Caracteres'] = df['Texto_Limpio'].apply(lambda x: len(str(x)))

    # 4. Calcular el Tiempo de Respuesta del Vendedor
    # Creamos columnas temporales desplazadas (shift) dentro del mismo Contact ID
    df['Fecha_Mensaje_Anterior'] = df.groupby('Contact ID')['Date & Time'].shift(1)
    df['Remitente_Mensaje_Anterior'] = df.groupby('Contact ID')['Sender Type'].shift(1)
    
    def calcular_minutos_espera(row):
        # El tiempo de respuesta se mide cuando el mensaje anterior fue del CLIENTE ('contact')
        # y el mensaje actual es del VENDEDOR ('user')
        if row['Remitente_Mensaje_Anterior'] == 'contact' and row['Sender Type'] == 'user':
            if pd.notnull(row['Date & Time']) and pd.notnull(row['Fecha_Mensaje_Anterior']):
                # Restamos las fechas para obtener la diferencia
                diferencia = row['Date & Time'] - row['Fecha_Mensaje_Anterior']
                # Convertimos la diferencia a minutos
                return round(diferencia.total_seconds() / 60, 2)
        return None

    print("Calculando tiempos de respuesta...")
    df['Tiempo_Respuesta_Minutos'] = df.apply(calcular_minutos_espera, axis=1)
    
    # Eliminar columnas auxiliares para dejar el reporte limpio
    df = df.drop(columns=['Fecha_Mensaje_Anterior', 'Remitente_Mensaje_Anterior'])
    
    import re
    # 5. Generar una segunda pestaña de Resumen Ejecutivo por Vendedor
    print("Detectando posibles ventas cerradas...")
    def detectar_cierre(textos):
        texto_final = ' '.join(textos.astype(str).str.lower().tail(6))
        return bool(re.search(r'pago|transferencia|comprobante|depósito|deposito|gracias por tu compra|pedido', texto_final))
    
    cierres_por_contacto = df.groupby('Contact ID')['Texto_Limpio'].apply(detectar_cierre)
    contactos_cerrados = set(cierres_por_contacto[cierres_por_contacto].index)

    print("Generando métricas agregadas por vendedor...")
    # Filtramos solo las interacciones de los vendedores humanos (excluimos ia, workflows, y contactos)
    df_vendedores = df[df['Sender Type'] == 'user']
    
    resumen_vendedores = df_vendedores.groupby('Sender ID').agg(
        Total_Conversaciones=('Contact ID', 'nunique'),
        Ventas_Cerradas_Aprox=('Contact ID', lambda x: len(set(x).intersection(contactos_cerrados))),
        Total_Mensajes_Enviados=('Message ID', 'count'),
        Cotizaciones_Enviadas=('Texto_Limpio', lambda x: x.str.lower().str.contains(r'cotiz|presupuesto|precio|costo', na=False).sum()),
        Tiempo_Respuesta_Promedio_Min=('Tiempo_Respuesta_Minutos', 'mean'),
        Mensajes_Con_Adjuntos=('Texto_Limpio', lambda x: x.str.contains(r'\[Adjunto enviado').sum()),
        Extension_Promedio_Respuestas=('Longitud_Mensaje_Caracteres', 'mean')
    ).reset_index()
    
    # Redondear los promedios a 2 decimales
    resumen_vendedores = resumen_vendedores.round(2)
    # Renombrar columna de identificación si es necesario
    resumen_vendedores.rename(columns={'Sender ID': 'ID_Vendedor'}, inplace=True)
    
    # Mapear IDs a nombres reales
    mapeo_nombres = {
        958554: 'Gabriela',
        959164: 'Luis Felipe',
        1081430: 'Antonio',
        958554.0: 'Gabriela',
        959164.0: 'Luis Felipe',
        1081430.0: 'Antonio'
    }
    resumen_vendedores['ID_Vendedor'] = resumen_vendedores['ID_Vendedor'].map(mapeo_nombres).fillna(resumen_vendedores['ID_Vendedor'].astype(str))
    
    # Agregar la columna a la Base de Datos Enriquecida principal
    df['Nombre_Vendedor'] = df['Sender ID'].map(mapeo_nombres).fillna('N/A (Sistema/Cliente)')

    # 5b. Calcular métricas del embudo general
    print("Calculando métricas del embudo de atención...")
    total_contactos = df['Contact ID'].nunique()
    contactos_ai = df[df['Sender Type'] == 'ai_agent']['Contact ID'].nunique()
    contactos_humanos = df[df['Sender Type'] == 'user']['Contact ID'].nunique()
    
    df_funnel = pd.DataFrame({
        'Etapa': ['1. Total Iniciadas', '2. Filtro Bot IA', '3. Transferidas a Humanos'],
        'Cantidad': [total_contactos, contactos_ai, contactos_humanos]
    })
    
    # 5c. Resumen de todos los actores (Humanos, IA, Workflow)
    print("Generando resumen global de actores...")
    df_todos = df[df['Sender Type'] != 'contact'].copy()
    def asignar_responsable(row):
        if row['Sender Type'] == 'user':
            return mapeo_nombres.get(row['Sender ID'], str(row['Sender ID']))
        elif row['Sender Type'] == 'ai_agent':
            return 'Bot de Inteligencia Artificial'
        elif row['Sender Type'] == 'workflow':
            return 'Mensajes Automáticos (Workflow)'
        else:
            return str(row['Sender Type'])

    df_todos['Responsable'] = df_todos.apply(asignar_responsable, axis=1)
    resumen_global = df_todos.groupby('Responsable').agg(
        Total_Conversaciones_Atendidas=('Contact ID', 'nunique'),
        Total_Mensajes_Enviados=('Message ID', 'count'),
        Tiempo_Respuesta_Promedio_Min=('Tiempo_Respuesta_Minutos', 'mean')
    ).reset_index().round(2)
    
    # 5d. Crear tabla de Estado de Conversaciones (Abiertas vs Cerradas)
    print("Generando tabla de Estado de Conversaciones...")
    def obtener_vendedor(vendedores_list):
        nombres = [v for v in vendedores_list if 'N/A' not in str(v)]
        return nombres[-1] if nombres else 'Sin Asignar'
        
    estado_conv = df.groupby('Contact ID').agg(
        Vendedor_Asignado=('Nombre_Vendedor', obtener_vendedor),
        Total_Mensajes=('Message ID', 'count')
    ).reset_index()
    
    estado_conv['Estado'] = estado_conv['Contact ID'].apply(lambda x: 'Cerrada' if x in contactos_cerrados else 'Abierta')

    # Devolver todos los dataframes procesados en memoria
    return df, resumen_vendedores, df_funnel, resumen_global, estado_conv
