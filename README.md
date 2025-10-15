# fastapi-geo-api
API de análisis geográfico con FastAPI y Docker.

## Instrucciones de Instalación y Uso

### A. Prerrequisitos
- Tener Docker Desktop (o motor de Docker) instalado y en ejecución.
- Tener el código fuente de la API (incluyendo Dockerfile y requirements.txt).

### B. Construcción de la Imagen
Primero, navega a la raíz del proyecto en tu terminal (donde se encuentra el Dockerfile).

```bash
docker build -t geo-api-image .
```
- `docker build -t geo-api-image .` | Sirve para construir la imagen del Docker.
- `-t geo-api-image` | Le asigna una etiqueta (nombre) a la imagen para fácil referencia.
- `. (punto)` | Indica a Docker que use el Dockerfile que se encuentra en el directorio actual.

### C. Ejecución del Contenedor
Una vez que la imagen esté construida, puedes ejecutarla como un Contenedor.

```bash
docker run -d -p 8000:8000 --name geo-api-container geo-api-image
```
- `docker run -d -p 8000:8000 --name geo-api-container geo-api-image` | Ejecuta el contenedor de la API.
- `-d` | Ejecuta el Contenedor en modo detached (en segundo plano).
- `-p 8000:8000` | Mapea los puertos. El primer 8000 es el puerto de tu máquina (host); el segundo 8000 es el puerto donde Uvicorn corre dentro del Contenedor.
- `--name geo-api-container` | Le asigna un nombre fácil de recordar al Contenedor en ejecución.
- `geo-api-image` | Especifica la imagen que debe utilizar para la ejecución.

### D. Acceso a la API
Una vez ejecutado, tu API estará accesible desde tu navegador:
- **API y Documentación**: http://localhost:8000/docs

### E. Comandos Útiles
- **Detener el Contenedor**: `docker stop geo-api-container`
- **Eliminar el Contenedor**: `docker rm geo-api-container` (Debes detenerlo antes de eliminarlo)
- **Ver los logs**: `docker logs geo-api-container` (Útil para ver si el caché se cargó correctamente).
