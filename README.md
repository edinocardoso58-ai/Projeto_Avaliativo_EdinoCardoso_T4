# Análise de Salários do RH com SQL e Python

**Aluno:** Édino Cardoso

**Turma:** T4

**Disciplina:** Visualização de Dados e Business Intelligence, Módulo 1, Semana 13 (Projeto Avaliativo)

**Vídeo de apresentação:** [Assistir no Google Drive](https://drive.google.com/file/d/13A5hPCCooJF000jbRRnmxEj1NmpdfTIg/view?usp=sharing)

## Objetivo do trabalho

Atuar como analista de dados da área de RH de uma empresa. O objetivo é entender como os salários estão distribuídos, como se relacionam com cargos e departamentos e se existem padrões de remuneração por região. Para isso, busquei os dados com SQL no banco FreeSQL (esquema HR), exportei o resultado para CSV e fiz a análise exploratória em Python.

## Estrutura do repositório

| Arquivo | Conteúdo |
|---|---|
| `query_01.sql` | Consulta 1: salário por departamento e cargo |
| `query_02.sql` | Consulta 2: funcionários por região, com localização |
| `query_01.csv` | Resultado da consulta 1 exportado do FreeSQL (106 linhas) |
| `query_02.csv` | Resultado da consulta 2 exportado do FreeSQL (106 linhas) |
| `analise_rh.py` | Análise exploratória em Python |
| `graficos/` | Histograma e boxplots gerados pelo script |
| `README.md` | Esta documentação |

## Como os dados foram buscados

Usei o FreeSQL (freesql.com), com o esquema Human Resources (HR). Executei as duas consultas na planilha SQL do site e baixei cada resultado em CSV pelo botão Download.

### Tabelas usadas

| Tabela | O que guarda |
|---|---|
| `EMPLOYEES` | Funcionários, com salário, data de contratação, cargo e departamento |
| `DEPARTMENTS` | Departamentos e o local onde ficam |
| `JOBS` | Cargos, com o salário mínimo e o máximo de cada um |
| `LOCATIONS` | Locais, com cidade e estado |
| `COUNTRIES` | Países e a região a que pertencem |
| `REGIONS` | Regiões (Américas e Europa nos dados retornados) |

### Resumo das consultas

**Consulta 1 (salário por departamento e cargo).** Parte de `EMPLOYEES` e faz dois `LEFT JOIN`, com `DEPARTMENTS` e com `JOBS`. O filtro `WHERE e.department_id IS NOT NULL` mantém só funcionários que têm departamento. Retorna 106 linhas, com salário, departamento e a faixa salarial do cargo.

**Consulta 2 (funcionários por região).** Parte de `EMPLOYEES` e faz quatro `LEFT JOIN`, passando por `DEPARTMENTS`, `LOCATIONS`, `COUNTRIES` e `REGIONS`. O filtro `WHERE r.region_name IS NOT NULL` mantém só registros em que a região foi encontrada. Retorna 106 linhas, com cidade, estado, país e região.

## Como a base foi tratada

Os dados já saíram do banco bem organizados, então o tratamento foi pequeno, mas conferi cada ponto no script:

- **Nulos:** nenhum nulo na consulta 1. Na consulta 2 só o campo `STATE_PROVINCE` tem um valor vazio (o funcionário de Recursos Humanos em Londres). Mantive assim porque esse campo não entra nas análises de salário.
- **Duplicatas:** nenhuma linha duplicada nas duas consultas, e 106 funcionários distintos em cada uma.
- **Tipos:** os salários já vieram como número. A data de contratação veio como texto (por exemplo `2012-06-07T00:00:00Z`) e foi convertida para datetime. As contratações vão de 13/01/2011 a 21/04/2018.
- **Faixa salarial:** conferi se cada salário está entre o mínimo e o máximo do cargo (tabela `JOBS`).

## Análise feita em Python

O script `analise_rh.py` lê os dois CSVs com pandas e faz:

1. Conferência de qualidade dos dados (nulos, duplicatas, funcionários distintos).
2. Estatística descritiva do salário: média, mediana, mínimo, máximo e desvio padrão, no geral, por departamento e por cargo.
3. Comparação entre regiões e países (consulta 2).
4. Identificação de outliers pela regra do intervalo interquartil (IQR), na empresa toda e dentro de cada departamento.
5. Posição do salário dentro da faixa do cargo (0% é o mínimo do cargo e 100% é o máximo).
6. Três gráficos: histograma dos salários, boxplot por departamento e boxplot por região.

## Principais resultados

**Estatísticas gerais do salário (106 funcionários):**

| Medida | Valor |
|---|---|
| Média | 6.456,75 |
| Mediana | 6.150,00 |
| Mínimo | 2.100,00 |
| Máximo | 24.000,00 |
| Desvio padrão | 3.927,80 |

**Por departamento:** Executive tem a maior média (19.333,33) e Shipping a menor (3.475,56). Shipping (45) e Sales (34) concentram 79 dos 106 funcionários, ou 74,5%.

**Por região:**

| Região | Funcionários | Média | Mediana | Desvio padrão |
|---|---|---|---|---|
| Europe | 36 | 8.916,67 | 8.900 | 2.025,20 |
| Americas | 70 | 5.191,66 | 3.300 | 4.076,20 |

### Gráficos

![Distribuição de salários](graficos/histograma_salarios.png)

![Salário por departamento](graficos/boxplot_departamento.png)

![Salário por região](graficos/boxplot_regiao.png)

## Principais insights

1. **A empresa se concentra em dois departamentos.** Shipping e Sales reúnem quase três quartos dos funcionários. Como Shipping tem os menores salários, isso puxa a mediana geral para baixo e forma o grande bloco de salários até cerca de 3.500 no histograma.
2. **A distribuição é assimétrica à direita.** A média (6.456,75) fica acima da mediana (6.150), por causa de uma cauda de salários altos que chega a 24.000.
3. **A Europa paga mais em média, mas isso vem da composição das equipes.** Dos 36 funcionários europeus, 34 são de Sales (em Oxford). Nas Américas estão Shipping (45 funcionários, em South San Francisco) e também os executivos, por isso a média é menor (5.191,66), a mediana é bem baixa (3.300) e a dispersão é o dobro da europeia. A comparação mostra diferença entre os grupos, e não que a região em si determine o salário.
4. **O número de outliers depende de como se olha.** Na empresa toda só há 1 outlier, o salário de 24.000 do presidente (0,9% dos funcionários). Dentro de cada departamento há 8: 5 em Shipping e 1 em cada um de Finance, IT e Purchasing. Isso mostra que um salário pode parecer normal na empresa e ainda assim fugir do padrão do próprio departamento.
5. **Nenhum salário está fora da faixa do cargo.** Em média, os funcionários estão em 35% da faixa do cargo, o que indica espaço para crescimento. Quatro estão a partir de 90% da faixa e perto do teto: um Accountant em 100%, um Public Relations Representative em 91,7%, um Sales Representative em 91,5% e um Stock Manager em 90%.

## Pré-requisitos

- Python 3 instalado.
- As bibliotecas `pandas` e `matplotlib`, que se instalam com `pip install pandas matplotlib`.
- Os arquivos `query_01.csv`, `query_02.csv` e `analise_rh.py` na mesma pasta.
- Acesso ao FreeSQL (freesql.com) apenas se for necessário refazer a extração dos dados. Não é preciso para rodar a análise, porque os CSVs já estão no repositório.

## Como executar o projeto

1. Instale o Python 3 e as bibliotecas:
   ```
   pip install pandas matplotlib
   ```
2. Baixe o repositório e deixe `query_01.csv`, `query_02.csv` e `analise_rh.py` na mesma pasta.
3. Rode no terminal:
   ```
   python analise_rh.py
   ```
4. O script imprime o resultado no terminal e salva os gráficos na pasta `graficos/`.

Para refazer a extração, abra o FreeSQL, selecione o esquema HR, execute o conteúdo de `query_01.sql` e `query_02.sql` e baixe os resultados em CSV com os nomes `query_01.csv` e `query_02.csv`.

## Organização do trabalho

- [x] Montar a consulta 1 (`query_01.sql`)
- [x] Montar a consulta 2 (`query_02.sql`)
- [x] Exportar os dados para CSV
- [x] Ler os CSVs no Python
- [x] Fazer a análise exploratória
- [x] Criar os gráficos
- [x] Escrever os resultados no README
- [x] Revisar o projeto final
- [x] Gravar e enviar o vídeo

## Sugestões de melhoria para futuras versões

- Incluir a tabela `JOB_HISTORY` para analisar a evolução de cargos e salários ao longo do tempo.
- Usar o percentual de comissão (`COMMISSION_PCT`) para calcular a remuneração total de Sales, já que só o salário base não mostra o ganho real.
- Cruzar tempo de casa (a partir de `HIRE_DATE`) com salário, para ver se a faixa atual acompanha a antiguidade.
- Calcular a posição média na faixa por cargo, para definir uma faixa de entrada adequada para novos contratados.
- Dividir a análise por departamento dentro de cada região, para separar o efeito da região do efeito da composição das equipes.
