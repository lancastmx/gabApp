import pandas as pd
import plotly.graph_objects as go
import math

df_evals = pd.read_csv('d:/gabApp/evaluaciones_ia.csv', dtype={'Contact ID': str})

if 'Fecha_Conversacion' not in df_evals.columns:
    df_evals['Fecha_Conversacion'] = df_evals['Fecha_Analisis'].str[:10]

df_evals['Fecha_Conversacion'] = df_evals['Fecha_Conversacion'].fillna(df_evals['Fecha_Analisis'].str[:10])
df_evals_plot = df_evals.copy()

cols_numericas = ['Calificacion_Global', 'Empatia', 'Velocidad_Percibida', 'Intento_Cierre', 'Manejo_Objeciones']
for col in cols_numericas:
    df_evals_plot[col] = pd.to_numeric(df_evals_plot[col], errors='coerce').fillna(0)
    
df_evals_plot['Fecha_Conversacion'] = pd.to_datetime(df_evals_plot['Fecha_Conversacion']).dt.date

df_filtro_xr = df_evals_plot

df_tendencia = df_filtro_xr.groupby('Fecha_Conversacion').agg(
    X_bar=('Calificacion_Global', 'mean'),
    Rango=('Calificacion_Global', lambda x: x.max() - x.min()),
    Conteo=('Calificacion_Global', 'count')
).reset_index()

try:
    x_double_bar = df_tendencia['X_bar'].mean()
    r_bar = df_tendencia['Rango'].mean()
    
    n_promedio = df_tendencia['Conteo'].mean()
    n_idx = 2 if math.isnan(n_promedio) else max(2, min(10, round(n_promedio)))
    
    print(f"n_promedio: {n_promedio}, n_idx: {n_idx}")
    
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
    A2, D3, D4 = constantes_xr[n_idx]
    
    lcs_x = x_double_bar + (A2 * r_bar)
    lci_x = x_double_bar - (A2 * r_bar)
    
    lcs_r = D4 * r_bar
    lci_r = D3 * r_bar
    
    print(f"X_double_bar: {x_double_bar}, R_bar: {r_bar}")
    print(f"LCS X: {lcs_x}, LCI X: {lci_x}")
    print("Graficas generadas correctamente en memoria.")
    
except Exception as e:
    print(f"ERROR: {e}")

