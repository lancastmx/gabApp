import pandas as pd
import math

df_evals = pd.read_csv('d:/gabApp/evaluaciones_ia.csv', dtype={'Contact ID': str})

df_evals['Calificacion_Global'] = pd.to_numeric(df_evals['Calificacion_Global'], errors='coerce').fillna(0)
df_evals['Fecha_Conversacion'] = pd.to_datetime(df_evals['Fecha_Conversacion']).dt.date

df_luis = df_evals[df_evals['ID_Vendedor'] == 'Luis Felipe']

print("--- Datos de Luis Felipe ---")
print(df_luis[['Fecha_Conversacion', 'Calificacion_Global']])

if df_luis.empty:
    print("No hay datos de Luis Felipe.")
else:
    df_tendencia = df_luis.groupby('Fecha_Conversacion').agg(
        X_bar=('Calificacion_Global', 'mean'),
        Rango=('Calificacion_Global', lambda x: x.max() - x.min()),
        Conteo=('Calificacion_Global', 'count')
    ).reset_index()

    print("\n--- Agrupacion por Dia (Luis Felipe) ---")
    print(df_tendencia)
