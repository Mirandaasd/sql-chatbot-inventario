# Guion de construcción y demostración (4:40)

Graba la pantalla con narración. Deja abiertas la aplicación, el repositorio, GitHub Actions y Render antes de empezar. Sustituye los corchetes por datos reales. Muestra evidencia observada durante la grabación; no simules estados verdes ni despliegues. No muestres claves, `.env`, códigos de edición ni cadenas de conexión.

| Tiempo | Pantalla | Narración sugerida |
|---|---|---|
| 0:00-0:20 | Portada con nombre del proyecto y equipo | “Somos [nombres] y este es nuestro chatbot de inventario para la actividad de Base de Datos II. Permite consultar y realizar cambios en PostgreSQL usando solicitudes en español.” |
| 0:20-0:50 | Repositorio público: README, `schema.sql`, `engine.py` y workflow | “La interfaz está hecha con Streamlit. Gemini identifica la operación solicitada, Python valida los datos y el motor selecciona SQL parametrizado. PostgreSQL mantiene las tablas de productos y ventas, con restricciones de integridad.” |
| 0:50-1:30 | Aplicación pública: listar y filtrar precio | “Primero consultamos el inventario. La lista inicial contiene productos ficticios. Ahora pedimos los productos con precio menor a 100 soles. En el detalle se ve la sentencia fija y el valor enviado como parámetro; el modelo no genera SQL libre.” |
| 1:30-2:15 | Crear Cable USB con edición autorizada y confirmar | “Para cambiar datos se necesita una clave de edición que no mostraremos en pantalla. Pedimos registrar un Cable USB. Antes de ejecutarlo, la aplicación enseña la consulta y solicita confirmación. Después verificamos la fila creada y su identificador.” |
| 2:15-2:55 | Actualizar precio del Cable USB; registrar venta de 2 unidades del ID 1 | “Actualizamos el precio usando el identificador del producto. Después registramos una venta de dos teclados. La operación descuenta existencias solo si hay stock suficiente y registra la venta en una misma sentencia.” |
| 2:55-3:20 | Consultar stock/ventas e intentar una solicitud no permitida | “Consultamos el stock y las ventas para comprobar el resultado. También intentamos pedir una operación no admitida: el sistema la rechaza y no ejecuta SQL arbitrario.” |
| 3:20-4:05 | GitHub Actions y Render Events, con ejecuciones reales | “Cada cambio en `main` activa pruebas unitarias y de integración con un PostgreSQL temporal. Render está configurado para desplegar después de que pasen los checks. Aquí mostramos el resultado real de [commit o fecha] en Actions y el evento correspondiente en Render.” |
| 4:05-4:40 | URL pública, equipo y cierre | “El proyecto demuestra consultas y cambios con parámetros, confirmación y restricciones de base de datos. Es una práctica con datos ficticios, no un sistema de producción. Repositorio: [URL]. Aplicación: [URL]. Gracias.” |

## Preparación

1. Comprueba que el repositorio y la aplicación sean públicos y accesibles en una ventana privada.
2. Usa una base de demostración exclusiva. Crea el producto de prueba antes de la venta y elimina ese producto al final solo si no tiene ventas relacionadas.
3. Confirma que Actions terminó en verde y que Render desplegó el commit que aparece en pantalla.
4. Lee el guion con antelación y ensaya el ritmo para que el video no supere cinco minutos.
5. Añade al video o a su descripción las URLs reales del repositorio, la aplicación y los artículos publicados.
