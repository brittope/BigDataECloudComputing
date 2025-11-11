FROM python:3.9-slim

LABEL maintainer="IBMEC"
LABEL description="BigData - Exercício 5: WordCount com PySpark"
LABEL version="1.0"

# --- Instala Java (necessário para PySpark) ---
RUN apt-get update && \
    apt-get install -y --no-install-recommends default-jre-headless && \
    rm -rf /var/lib/apt/lists/*

# --- Instala PySpark diretamente ---
RUN pip install --no-cache-dir pyspark==3.5.0

# --- Variáveis de ambiente ---
ENV JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64
ENV PATH="${JAVA_HOME}/bin:${PATH}"

WORKDIR /app

# --- Instala dependências Python adicionais ---
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# --- Copia apenas o exercício 5 ---
COPY exercicio5/ ./exercicio5/

# Ensure entrypoint script is executable
RUN chmod +x ./exercicio5/run_all.sh || true

# --- Comando padrão: roda todos os exercícios em sequência ---
CMD ["sh", "exercicio5/run_all.sh"]
