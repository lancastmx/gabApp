import pandas as pd

df_base = pd.read_csv('d:/gabApp/base_de_datos_maestra.csv', dtype={'Contact ID': str})

map_vendedores = {
    '958554': 'Gabriela',
    '959164': 'Luis Felipe',
    '1081430': 'Antonio'
}

df_vendedores = df_base[df_base['Sender Type'] == 'user'].copy()
df_vendedores['Nombre_Vendedor'] = df_vendedores['Sender ID'].map(map_vendedores)

print("Contactos unicos por vendedor:")
print(df_vendedores.groupby('Nombre_Vendedor')['Contact ID'].nunique())
