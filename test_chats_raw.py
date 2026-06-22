import pandas as pd
df_base = pd.read_csv('d:/gabApp/base_de_datos_maestra.csv', dtype={'Contact ID': str})

vendedores = {
    '210006798031': 'Gabriela',
    '210008439401': 'Luis Felipe',
    '210009585541': 'Antonio'
}

df_vendedores = df_base[df_base['Sender Type'] == 'user'].copy()
df_vendedores['Nombre_Vendedor'] = df_vendedores['Sender ID'].map(vendedores)

print("Contactos crudos disponibles por vendedor:")
print(df_vendedores.groupby('Nombre_Vendedor')['Contact ID'].nunique())
