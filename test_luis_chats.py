import pandas as pd
import json

df_crudo = pd.read_csv('d:/gabApp/base_de_datos_maestra.csv', dtype={'Contact ID': str, 'Sender ID': str})

map_vendedores = {
    '958554': 'Gabriela',
    '959164': 'Luis Felipe',
    '1081430': 'Antonio',
    '958554.0': 'Gabriela',
    '959164.0': 'Luis Felipe',
    '1081430.0': 'Antonio'
}

df_vendedores = df_crudo[df_crudo['Sender Type'] == 'user'].copy()
df_vendedores['Nombre_Vendedor'] = df_vendedores['Sender ID'].map(map_vendedores)

luis_contacts = df_vendedores[df_vendedores['Nombre_Vendedor'] == 'Luis Felipe']['Contact ID'].unique()

print(f"Contactos de Luis Felipe: {len(luis_contacts)}")
if len(luis_contacts) > 0:
    first_luis = luis_contacts[0]
    chat_luis = df_crudo[df_crudo['Contact ID'] == first_luis].sort_values('Date & Time')
    
    print(f"\n--- Primer Chat de Luis Felipe ({first_luis}) ---")
    mensajes = []
    for _, row in chat_luis.iterrows():
        tipo = row.get('Sender Type', 'contact')
        if tipo == 'contact':
            rem = 'Cliente'
        elif tipo == 'user':
            rem = 'Vendedor Humano'
        else:
            rem = 'Bot/Sistema'
            
        cont = row.get('Content', '')
        if pd.isna(cont): cont = ''
        mensajes.append(f"{rem}: {cont}")
        
    chat_text = "\n".join(mensajes)
    print(chat_text[:500] + "..." if len(chat_text) > 500 else chat_text)
    
    if chat_text.strip() == "":
        print("\nEl chat está VACÍO.")
    else:
        print(f"\nTamaño del chat: {len(chat_text)} caracteres.")
