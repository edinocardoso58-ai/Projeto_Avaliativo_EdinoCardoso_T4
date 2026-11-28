# -*- coding: utf-8 -*-
"""
Projeto Avaliativo - Modulo 1 - Semana 13
Visualizacao de Dados e Business Intelligence [T4]
Aluno: Edino Cardoso

Analise exploratoria dos dados de RH (esquema HR do FreeSQL).

Fluxo:
    1. As consultas query_01.sql e query_02.sql foram executadas no FreeSQL
       e os resultados exportados para query_01.csv e query_02.csv.
    2. Este script le os dois CSVs, faz a analise exploratoria, calcula
       estatisticas basicas, identifica outliers e gera os graficos.

Como rodar (os CSVs precisam estar na mesma pasta do script):
    pip install pandas matplotlib
    python analise_rh.py
"""

import os
import pandas as pd
import matplotlib

matplotlib.use("Agg")  # salva os graficos em arquivo, sem abrir janela
import matplotlib.pyplot as plt

ARQ_QUERY_01 = "query_01.csv"
ARQ_QUERY_02 = "query_02.csv"
PASTA_GRAFICOS = "graficos"
os.makedirs(PASTA_GRAFICOS, exist_ok=True)


def titulo(texto):
    print("\n" + "=" * 70)
    print(texto)
    print("=" * 70)


def ler_csv(caminho):
    """Le o CSV exportado do FreeSQL. Tenta virgula e, se vier tudo em uma
    coluna so, tenta ponto e virgula. Deixa os nomes das colunas em maiusculo."""
    df = pd.read_csv(caminho)
    if df.shape[1] == 1:
        df = pd.read_csv(caminho, sep=";")
    df.columns = [c.strip().upper() for c in df.columns]
    return df


# ----------------------------------------------------------------------------
# 1. LEITURA DOS CSVs
# ----------------------------------------------------------------------------
titulo("1. LEITURA DOS DADOS")

df1 = ler_csv(ARQ_QUERY_01)
df2 = ler_csv(ARQ_QUERY_02)

for nome, df in [(ARQ_QUERY_01, df1), (ARQ_QUERY_02, df2)]:
    print(f"\n{nome}: {df.shape[0]} linhas e {df.shape[1]} colunas")
    print(df.dtypes)
    print(df.head())

# ----------------------------------------------------------------------------
# 2. QUALIDADE DOS DADOS
# ----------------------------------------------------------------------------
titulo("2. QUALIDADE DOS DADOS")

for nome, df in [(ARQ_QUERY_01, df1), (ARQ_QUERY_02, df2)]:
    print(f"\n{nome}")
    print("Nulos por coluna:")
    print(df.isna().sum())
    print(f"Linhas duplicadas: {df.duplicated().sum()}")
    print(f"Funcionarios distintos: {df['EMPLOYEE_ID'].nunique()}")

# A data de contratacao vem do CSV como texto (ex.: 2012-06-07T00:00:00Z).
# Converto para datetime para poder usar em analises de tempo.
df1["HIRE_DATE"] = pd.to_datetime(df1["HIRE_DATE"], errors="coerce")
print(f"\nContratacoes de {df1['HIRE_DATE'].min().date()} ate {df1['HIRE_DATE'].max().date()}")

# ----------------------------------------------------------------------------
# 3. ESTATISTICA DESCRITIVA DO SALARIO
# ----------------------------------------------------------------------------
titulo("3. ESTATISTICA DESCRITIVA DO SALARIO (query_01)")

sal = df1["SALARY"]
print(f"Media:   {sal.mean():.2f}")
print(f"Mediana: {sal.median():.2f}")
print(f"Minimo:  {sal.min():.2f}")
print(f"Maximo:  {sal.max():.2f}")
print(f"Desvio padrao: {sal.std():.2f}")

print("\nSalario por departamento:")
por_depto = df1.groupby("DEPARTMENT_NAME")["SALARY"].agg(
    ["count", "mean", "median", "min", "max"]
).round(2).sort_values("mean", ascending=False)
print(por_depto)

print("\nSalario por cargo (top 10 pela media):")
por_cargo = df1.groupby("JOB_TITLE")["SALARY"].agg(
    ["count", "mean", "median", "min", "max"]
).round(2).sort_values("mean", ascending=False)
print(por_cargo.head(10))

# ----------------------------------------------------------------------------
# 4. COMPARACAO ENTRE REGIOES (query_02)
# ----------------------------------------------------------------------------
titulo("4. SALARIO POR REGIAO E PAIS (query_02)")

por_regiao = df2.groupby("REGION_NAME")["SALARY"].agg(
    ["count", "mean", "median", "min", "max"]
).round(2).sort_values("mean", ascending=False)
print(por_regiao)

por_pais = df2.groupby("COUNTRY_NAME")["SALARY"].agg(
    ["count", "mean", "median", "min", "max"]
).round(2).sort_values("mean", ascending=False)
print("\nPor pais:")
print(por_pais)

# ----------------------------------------------------------------------------
# 5. OUTLIERS (regra do intervalo interquartil, IQR)
# ----------------------------------------------------------------------------
titulo("5. OUTLIERS DE SALARIO")

q1 = sal.quantile(0.25)
q3 = sal.quantile(0.75)
iqr = q3 - q1
limite_inf = q1 - 1.5 * iqr
limite_sup = q3 + 1.5 * iqr

outliers = df1[(df1["SALARY"] < limite_inf) | (df1["SALARY"] > limite_sup)]
print(f"Q1 = {q1:.2f} | Q3 = {q3:.2f} | IQR = {iqr:.2f}")
print(f"Limites: {limite_inf:.2f} a {limite_sup:.2f}")
print(f"Outliers encontrados: {len(outliers)} de {len(df1)} funcionarios "
      f"({len(outliers) / len(df1) * 100:.1f}%)")
if len(outliers) > 0:
    print(outliers[["FIRST_NAME", "LAST_NAME", "JOB_TITLE", "DEPARTMENT_NAME", "SALARY"]]
          .sort_values("SALARY", ascending=False).to_string(index=False))

# Outliers dentro de cada departamento (mesma regra do IQR, mas por grupo).
# Um salario pode ser normal na empresa toda e ainda assim fugir do padrao
# do proprio departamento.
print("\nOutliers por departamento (IQR dentro do departamento):")
lista_outliers_depto = []
for depto, grupo in df1.groupby("DEPARTMENT_NAME"):
    if len(grupo) < 4:
        continue  # grupos muito pequenos nao permitem calcular quartis com sentido
    g1, g3 = grupo["SALARY"].quantile(0.25), grupo["SALARY"].quantile(0.75)
    giqr = g3 - g1
    fora = grupo[(grupo["SALARY"] < g1 - 1.5 * giqr) | (grupo["SALARY"] > g3 + 1.5 * giqr)]
    if len(fora) > 0:
        lista_outliers_depto.append(fora)
        print(f"  {depto}: {len(fora)} de {len(grupo)} "
              f"(salarios: {sorted(fora['SALARY'].tolist())})")
total_outliers_depto = sum(len(x) for x in lista_outliers_depto)
print(f"Total de outliers dentro dos departamentos: {total_outliers_depto}")

# salario fora da faixa do cargo (MIN_SALARY e MAX_SALARY da tabela JOBS)
fora_faixa = df1[(df1["SALARY"] < df1["MIN_SALARY"]) | (df1["SALARY"] > df1["MAX_SALARY"])]
print(f"\nFuncionarios com salario fora da faixa do cargo: {len(fora_faixa)}")
if len(fora_faixa) > 0:
    print(fora_faixa[["FIRST_NAME", "LAST_NAME", "JOB_TITLE", "SALARY", "MIN_SALARY", "MAX_SALARY"]]
          .to_string(index=False))

# Posicao do salario dentro da faixa do cargo (0% = salario minimo do cargo,
# 100% = salario maximo). Ajuda a ver quem ja esta no teto e nao tem mais
# espaco para aumento dentro do cargo.
df1["POS_FAIXA"] = (df1["SALARY"] - df1["MIN_SALARY"]) / (df1["MAX_SALARY"] - df1["MIN_SALARY"]) * 100
print("\nPosicao do salario dentro da faixa do cargo (%):")
print(df1["POS_FAIXA"].describe().round(1))
perto_teto = df1[df1["POS_FAIXA"] >= 90]
print(f"\nFuncionarios a partir de 90% da faixa do cargo: {len(perto_teto)}")
if len(perto_teto) > 0:
    print(perto_teto[["FIRST_NAME", "LAST_NAME", "JOB_TITLE", "SALARY", "MAX_SALARY", "POS_FAIXA"]]
          .sort_values("POS_FAIXA", ascending=False).round(1).to_string(index=False))

# ----------------------------------------------------------------------------
# 6. GRAFICOS
# ----------------------------------------------------------------------------
titulo("6. GRAFICOS")

# 6.1 Histograma da distribuicao de salarios
plt.figure(figsize=(8, 5))
plt.hist(sal, bins=15, edgecolor="black")
plt.axvline(sal.mean(), linestyle="--", label=f"Media ({sal.mean():.0f})")
plt.axvline(sal.median(), linestyle=":", label=f"Mediana ({sal.median():.0f})")
plt.title("Distribuicao de salarios")
plt.xlabel("Salario")
plt.ylabel("Quantidade de funcionarios")
plt.legend()
plt.tight_layout()
plt.savefig(os.path.join(PASTA_GRAFICOS, "histograma_salarios.png"), dpi=120)
plt.close()
print("Salvo: histograma_salarios.png")

# 6.2 Boxplot do salario por departamento
ordem = df1.groupby("DEPARTMENT_NAME")["SALARY"].median().sort_values().index
dados = [df1.loc[df1["DEPARTMENT_NAME"] == d, "SALARY"] for d in ordem]
plt.figure(figsize=(10, 6))
plt.boxplot(dados)
# os nomes sao colocados depois, para funcionar em qualquer versao do matplotlib
plt.xticks(range(1, len(ordem) + 1), ordem, rotation=45, ha="right")
plt.title("Salario por departamento")
plt.ylabel("Salario")
plt.tight_layout()
plt.savefig(os.path.join(PASTA_GRAFICOS, "boxplot_departamento.png"), dpi=120)
plt.close()
print("Salvo: boxplot_departamento.png")

# 6.3 Boxplot do salario por regiao
ordem_r = df2.groupby("REGION_NAME")["SALARY"].median().sort_values().index
dados_r = [df2.loc[df2["REGION_NAME"] == r, "SALARY"] for r in ordem_r]
plt.figure(figsize=(8, 5))
plt.boxplot(dados_r)
plt.xticks(range(1, len(ordem_r) + 1), ordem_r)
plt.title("Salario por regiao")
plt.ylabel("Salario")
plt.tight_layout()
plt.savefig(os.path.join(PASTA_GRAFICOS, "boxplot_regiao.png"), dpi=120)
plt.close()
print("Salvo: boxplot_regiao.png")

# ----------------------------------------------------------------------------
# 7. RESUMO FINAL
# ----------------------------------------------------------------------------
titulo("7. RESUMO")

depto_mais_caro = por_depto["mean"].idxmax()
depto_mais_barato = por_depto["mean"].idxmin()
regiao_mais_cara = por_regiao["mean"].idxmax()
print(f"Funcionarios analisados: {df1['EMPLOYEE_ID'].nunique()}")
print(f"Salario medio geral: {sal.mean():.2f} (mediana {sal.median():.2f})")
print(f"Departamento com maior media: {depto_mais_caro} ({por_depto.loc[depto_mais_caro, 'mean']:.2f})")
print(f"Departamento com menor media: {depto_mais_barato} ({por_depto.loc[depto_mais_barato, 'mean']:.2f})")
print(f"Regiao com maior media: {regiao_mais_cara} ({por_regiao.loc[regiao_mais_cara, 'mean']:.2f})")
print(f"Outliers de salario (empresa toda): {len(outliers)}")
print(f"Outliers de salario (dentro dos departamentos): {total_outliers_depto}")
print(f"Salarios fora da faixa do cargo: {len(fora_faixa)}")
print(f"Funcionarios a partir de 90% da faixa do cargo: {len(perto_teto)}")
