import pandas as pd
from procesar_ventas import procesar_datos_crudos

df_crudo = pd.read_csv('d:/gabApp/base_de_datos_maestra.csv', dtype={'Message ID': str, 'Contact ID': str})
df_crudo['Date & Time'] = pd.to_datetime(df_crudo['Date & Time'], errors='coerce')
df_crudo = df_crudo.dropna(subset=['Date & Time'])

df_base, _, _, _, _ = procesar_datos_crudos(df_crudo)

df_evals = pd.read_csv('d:/gabApp/evaluaciones_ia.csv', dtype={'Contact ID': str})

for vend in ['Luis Felipe', 'Antonio']:
    df_vendedor = df_base[df_base['Nombre_Vendedor'] == vend]
    contactos = df_vendedor['Contact ID'].unique()
    
    evaluados_por_vendedor = df_evals[df_evals['ID_Vendedor'] == vend]['Contact ID'].astype(str).unique()
    pendientes = [str(c) for c in contactos if str(c) not in evaluados_por_vendedor]
    
    print(f"\n--- {vend} ---")
    print(f"Total en Base Maestra: {len(contactos)}")
    print(f"Total Evaluados en CSV: {len(evaluados_por_vendedor)}")
    print(f"Pendientes para Evaluar: {len(pendientes)}")
