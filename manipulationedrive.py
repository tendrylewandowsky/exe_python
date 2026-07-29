import pandas as pd

path = r"D:\Utilisateurs\tendrinomena1\OneDrive - Axian Group\Fichiers de Soava Mahary Rakotomanana - Flashprod\base_mvola_2026_Avril.csv"

df = pd.read_csv(path, sep="\t", encoding="latin-1", encoding_errors="ignore")

print(df.head())
print(df.shape)

