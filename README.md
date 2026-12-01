# SQL Chatbot | Inventario y ventas

Proyecto academico - Base de Datos II, Actividad Grupal 01-U3, Universidad Privada de Tacna.

**Repositorio publico:** [github.com/Mirandaasd/sql-chatbot-inventario](https://github.com/Mirandaasd/sql-chatbot-inventario) · **Automatizacion:** [GitHub Actions](https://github.com/Mirandaasd/sql-chatbot-inventario/actions)

Aplicacion web que interpreta solicitudes en espanol con Gemini y ejecuta operaciones SQL parametrizadas sobre PostgreSQL. Los datos son ficticios. No es un sistema de produccion.

## Funcionalidades

- Consultar productos, categorias, precios, stock, resumen y ventas.
- Registrar, actualizar y eliminar productos por ID; registrar ventas y descontar stock atomicamente.
- Mostrar SQL, parametros y resultados en una interfaz conversacional.
- Lectura publica; cambios sujetos a clave de edicion y confirmacion.
- CI con pruebas unitarias y PostgreSQL 16; Render despliega despues de pasar CI.

## Arquitectura

```mermaid
flowchart TD
  U[Usuario] --> S[Streamlit / Python]
  S --> G[Gemini API: intencion JSON]
  G --> V[Validador y compilador SQL]
  V --> A[Autorizacion y confirmacion si escribe]
  A --> P[(PostgreSQL)]
  P --> S
  H[GitHub] --> T[GitHub Actions: tests]
  T --> R[Render: despliegue despues de CI]
  R --> S
```

```mermaid
erDiagram
  PRODUCTOS ||--o{ VENTAS : tiene
  PRODUCTOS {
    int id PK
    varchar nombre UK
    varchar categoria
    numeric precio
    int stock
  }
  VENTAS {
    int id PK
    int producto_id FK
    int cantidad
    numeric precio_unitario
    timestamptz fecha
  }
```

Gemini no controla el texto SQL. Devuelve una intencion con campos definidos y el servidor selecciona una sentencia fija. Psycopg transmite valores por separado. La tabla auxiliar `inventario.migraciones` evita sembrar datos repetidamente. El registro de venta utiliza una sola sentencia con CTE y condicion de stock para mantener la consistencia. Un producto con ventas asociadas no puede eliminarse.

## Desarrollo local en Windows (PowerShell)

Requisitos: Python 3.12, Docker Desktop y una clave de Gemini de [Google AI Studio](https://aistudio.google.com/apikey). En PowerShell, desde la carpeta del proyecto:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
docker compose up -d --wait
Copy-Item .env.example .env
notepad .env
```

En `.env`, coloca tu `GEMINI_API_KEY` y una clave aleatoria para `WRITE_ACCESS_CODE`. Mantén ese archivo privado. Para iniciar la base y la aplicación:

```powershell
.\scripts\run-local.ps1
```

Abre http://localhost:8501. El script carga las variables de `.env` solo para ese proceso, inicializa el esquema y ejecuta Streamlit en el equipo local. Para detenerlo, usa `Ctrl+C`; PostgreSQL puede seguir activo en Docker hasta ejecutar `docker compose down`.

## Desarrollo local en Linux

Requisitos: Python 3.12, Docker Compose y una clave de Gemini de [Google AI Studio](https://aistudio.google.com/apikey). Para la base remota puede usarse Neon en vez de Docker.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
docker compose up -d --wait
cp .env.example .env
```

Edita `.env` en VS Code: coloca tu `GEMINI_API_KEY`, una clave de edicion larga y aleatoria (`WRITE_ACCESS_CODE`) y, si corresponde, el modelo habilitado en tu cuenta. El archivo de ejemplo contiene una contrasena local desechable, no usarla en nube. Para una base Neon, cambia `DATABASE_URL` por la URL directa de una base dedicada.

```bash
set -a
source .env
set +a
python db.py
streamlit run app.py --server.address=0.0.0.0 --server.port=8501
```

Abre http://localhost:8501. No hagas publico el puerto de PostgreSQL.

## Pruebas

```bash
python -m unittest discover -s tests -v
```

Las pruebas de integracion solo se ejecutan con `RUN_DB_TESTS=1` y una base desechable llamada `chatbot_test`. **Eliminan el esquema inventario de esa base. Nunca ejecutar contra una base que contenga datos importantes.** GitHub Actions crea automaticamente la base de prueba. No necesita Gemini para CI.

## Demostracion

| Solicitud | Resultado esperado en una base nueva |
|---|---|
| Lista todos los productos | 6 productos |
| Productos con precio menor a 100 | Teclado, Mouse, Audifonos |
| Stock menor o igual a 5 | Webcam, Laptop |
| Resume el inventario | 6 productos, 84 unidades, S/ 21 495 |
| Agrega Cable USB de categoria Accesorios a 25 soles con stock 10 | Requiere clave y confirmacion; nuevo ID |
| Actualiza el precio del producto ID 1 a 90 | Requiere confirmacion; precio 90 |
| Registra una venta de 2 unidades del ID 1 | Stock 18; venta de S/ 180 si se hizo el paso anterior |
| Muestra las ventas | Venta registrada |
| Elimina el producto ID [ID del Cable USB] | Elimina solo ese producto de prueba |
| Elimina todas las tablas | Solicitud no soportada |

Son resultados esperados, no evidencias de una ejecucion real. El ID del nuevo producto se obtiene de la respuesta; no asumirlo si ya hubo otras pruebas.

## Publicacion y automatizacion

Sigue [docs/DESPLIEGUE.md](docs/DESPLIEGUE.md). El repositorio incluye `render.yaml`: Render espera a que el workflow de GitHub Actions termine correctamente antes de desplegar los cambios de `main`. No requiere deploy hook adicional.

## Seguridad y limites

- Solo datos ficticios y una base exclusiva para la actividad.
- Variables de entorno, sin claves en repositorio, capturas ni articulos.
- Escrituras con clave compartida de demostracion y confirmacion; no es autenticacion de produccion.
- Consultas limitadas a operaciones predefinidas; el chatbot no admite SQL arbitrario ni todas las preguntas posibles.
- Lecturas en transaccion de solo lectura; escrituras de producto limitadas por ID; consultas con timeout.
- No se envian a Gemini resultados de la BD, credenciales ni el historial. Cada pregunta se procesa independientemente.
- El intervalo entre solicitudes es por sesion, no un limite global. Controlar cuota de API; usar nivel gratuito cuando disponible. Para produccion, agregar autenticacion individual, roles de BD de minimo privilegio, cuotas globales, auditoria y pruebas adicionales.

## Entregables

En `docs/` hay tres articulos listos para personalizar con el nombre de cada integrante, el enlace de la aplicacion publicada y evidencia propia; tambien incluye el guion de video de 4:40, los pasos de despliegue y la ficha para entregar enlaces. No afirmar que un despliegue o una prueba se completó si no se observó realmente.

