# 1. ESPECIFICAR LA IMAGEN BASE
FROM python:3.11-slim

# 2. CONFIGURAR EL ENTORNO
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1
ENV APP_HOME /usr/src/app

# 3. CREAR DIRECTORIO DE TRABAJO
WORKDIR $APP_HOME

# 4. INSTALAR DEPENDENCIAS
COPY requirements.txt .

# Instala todas las dependencias del requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# 5. COPIAR EL CÓDIGO FUENTE
COPY . $APP_HOME

# 6. DEFINIR EL COMANDO DE EJECUCIÓN
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]