import pandas as pd
try:
    df = pd.read_csv('d:/gabApp/evaluaciones_ia.csv', dtype={'Contact ID': str})
    print(f"Filas: {len(df)}")
    print(df.tail(2))
except Exception as e:
    print(f"Error parsing CSV: {e}")
