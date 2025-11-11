# Atividade Prática MapReduce - Big Data e Cloud Computing

**Aluno:** Pedro Henrique de Britto Batista 
**Matrícula:** 202301423041
**Data:** 11/11/2025

## Resumo Executivo
Este repositório implementa cinco exercícios práticos de processamento de dados e análise: (1) WordCount em Python para contar frequências de palavras em textos; (2) Análise de logs que extrai campos via expressões regulares e gera estatísticas de acesso e status HTTP; (3) Análise de sentimento simples aplicada a textos de entrada; (4) Agregação de vendas para calcular receitas por produto, categoria e período; e (5) um conjunto de jobs implementados com PySpark (WordCount em RDD/DataFrame/SQL, análise de logs e análise de vendas) projetados para rodar em um container Docker. Os scripts leem os arquivos em cada pasta de exercício (ex.: `test_input.txt` ou CSV em `exercicio5/data`), produzem resumos e métricas no terminal e salvam resultados quando aplicável.

## Exercícios Implementados
- [x] Exercício 1: WordCount
- [x] Exercício 2: Log Analysis
- [x] Exercício 3: Sentiment Analysis
- [x] Exercício 4: Sales Aggregation
- [x] Exercício 5: PySpark

## Como Executar
    Dos exercícios 1 a 4 os códigos são rodados localmente, de maneira que consomem o arquivo 'test_input.txt' e devolve o resultado em 'results.txt'. Para rodar localmente utilize o comando 'python {arquivo(Ex.: ex1_wordcount.py)}' na pasta aonde se encontra o arquivo.
    Já para rodar o exercício 5 é nescessário ter o docker desktop instalado na máquina e no diretório raiz do projeto rodar o comando 'docker compose build', o container será criado, os arquivos dentro da pasta exercicio5/data serão consumidos e os resultados aparecerão no terminal dentro do aplicativo do docker.
### Pré-requisitos
```bash
pip install -r requirements.txt