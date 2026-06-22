import pandas as pd

try:
    df = pd.read_csv('d:/gabApp/evaluaciones_ia.csv', dtype={'Contact ID': str})
    print(f"Total filas: {len(df)}")
    print("Vendedores encontrados:")
    print(df['ID_Vendedor'].value_counts())
    
    # Let's check Calificacion_Global
    df['Calificacion_Global'] = pd.to_numeric(df['Calificacion_Global'], errors='coerce')
    print("\nPromedio Calificacion_Global por vendedor:")
    print(df.groupby('ID_Vendedor')['Calificacion_Global'].mean())
    
except Exception as e:
    print(f"Error parsing CSV: {e}")
