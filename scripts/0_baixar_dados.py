"""Etapa 0 — baixa as bases de decisões publicadas pela ABJ (licença MIT).

Fonte: github.com/abjur/levantamentos, pasta data-raw/anatocismo.
Não exige login nem senha: os dados são públicos.
"""
import urllib.request
from config import ARQUIVOS, BRUTOS, FONTE_URL

for tribunal, arquivo in ARQUIVOS.items():
    destino = BRUTOS / arquivo
    if destino.exists():
        print(f"{tribunal}: já existe ({destino.name})")
        continue
    print(f"{tribunal}: baixando {arquivo}...")
    urllib.request.urlretrieve(FONTE_URL.format(arquivo=arquivo), destino)
print("Pronto.")
