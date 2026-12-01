# Del lenguaje natural a consultas SQL seguras: un chatbot de inventario

**Autor/a:** reemplazar con el nombre del integrante 1 antes de publicar.

En esta actividad construimos un chatbot web para consultar y modificar un inventario de demostración usando solicitudes en español. El objetivo no es que el modelo escriba consultas SQL, sino que traduzca una petición a una operación limitada que la aplicación pueda validar.

## Componentes

La interfaz está hecha con Streamlit y Python. PostgreSQL almacena los productos y las ventas. Gemini clasifica cada mensaje y devuelve un objeto JSON con una operación y sus datos; el servidor valida ese objeto y elige una sentencia SQL escrita de antemano. Psycopg envía los valores como parámetros separados del texto SQL.

Por ejemplo, para “muestra los productos con precio menor a 100”, la operación `precio_menor` se convierte en una consulta con el operador fijo `<` y un parámetro para el precio. El modelo no puede cambiar las tablas, columnas ni operadores que ejecuta el servidor. Si la solicitud es ambigua, pide varias acciones o contiene campos inesperados, el compilador la rechaza.

## Lecturas y cambios

El prototipo permite listar productos, buscar por nombre o categoría, filtrar por precio y stock, consultar un resumen, ver ventas y calcular su total. También admite insertar productos, actualizar precio o stock, eliminar por identificador y registrar una venta. La lista se limita a cien filas.

Las operaciones de escritura requieren una clave compartida configurada como variable de entorno y un segundo clic de confirmación en la interfaz. La base también protege sus propios datos: precio y stock no pueden ser negativos, el nombre es único y las ventas conservan el precio unitario de ese momento. Para registrar una venta, una sola sentencia descuenta stock solo si alcanza y crea el movimiento a partir de las filas actualizadas. Si no alcanza, no registra una venta parcial.

La clave compartida es suficiente para una práctica académica con datos ficticios, pero no sustituye a cuentas individuales, permisos diferenciados ni auditoría. Tampoco conviene usar esta aplicación con información personal o inventarios reales.

## Construcción y despliegue

El repositorio incluye un workflow de GitHub Actions que instala las dependencias y ejecuta las pruebas con una instancia temporal de PostgreSQL. El archivo `render.yaml` define el servicio web y configura el despliegue después de que pasen los checks de CI. La aplicación y la base usan variables de entorno; las claves no deben guardarse en el repositorio.

La configuración describe un proceso reproducible, pero el estado de una ejecución se debe comprobar en GitHub Actions y Render después de publicar el repositorio. En este artículo no presentamos esos estados como evidencia hasta observarlos en las cuentas del equipo.

## Qué aprendimos

Una interfaz de lenguaje natural no necesita darle al modelo acceso a SQL libre. Separar interpretación, validación y ejecución reduce el alcance de los errores y permite que PostgreSQL aplique las reglas de integridad. Aun así, el prototipo solo entiende las operaciones programadas y cada pregunta se procesa de forma independiente; no recuerda el contexto de turnos anteriores.

**Código y automatización:** [Repositorio público](https://github.com/Mirandaasd/sql-chatbot-inventario) · [GitHub Actions](https://github.com/Mirandaasd/sql-chatbot-inventario/actions).

**Antes de publicar:** añade la URL real de la aplicación, la del video y una captura propia. Completa el nombre del autor y describe solo resultados que el equipo haya observado.

**Referencias:** [Gemini API: structured output](https://ai.google.dev/gemini-api/docs/structured-output) · [Psycopg: parámetros de consulta](https://www.psycopg.org/psycopg3/docs/basic/params.html) · [Render: despliegues](https://render.com/docs/deploys)
