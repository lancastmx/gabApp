import os
f = 'd:/gabApp/dashboard.py'
text = open(f, encoding='utf-8').read()
text = text.replace('use_container_width=True', "width='stretch'")
open(f, 'w', encoding='utf-8').write(text)
print("Reemplazo completado.")
