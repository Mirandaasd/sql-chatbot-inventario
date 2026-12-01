# CRUD de inventario con PostgreSQL: restricciones y ventas consistentes

**Autor/a:** reemplazar con el nombre del integrante 2 antes de publicar.

Un chatbot que modifica datos debe respetar las mismas reglas que una aplicación tradicional. En nuestro prototipo de inventario, la conversación sirve para elegir una operación; PostgreSQL conserva la responsabilidad de proteger la integridad de los productos y las ventas.

## Un esquema pequeño con reglas explícitas

La tabla `inventario.productos` guarda nombre, categoría, precio y stock. Cada producto tiene un identificador, el nombre no se repite y las restricciones `CHECK` impiden precios o existencias negativos. La tabla `inventario.ventas` referencia el producto vendido, guarda la cantidad y registra el precio unitario aplicado en ese momento. La clave foránea usa `ON DELETE RESTRICT`: un producto con ventas históricas no se elimina accidentalmente.

El esquema incluye seis productos ficticios para que una base recién creada tenga datos de demostración. Una tabla de migraciones registra que esa carga inicial ya se ejecutó; volver a iniciar la aplicación no vuelve a insertar la misma muestra ni la repone si el equipo la borra.

## Validar antes de ejecutar

Gemini devuelve una operación estructurada, por ejemplo `actualizar_precio` junto con el identificador y el nuevo valor. Python comprueba que la operación exista, que no sobren campos y que los tipos y rangos sean válidos. Después construye una consulta parametrizada. Una solicitud que intenta enviar SQL o que no incluye un identificador para una modificación se rechaza.

Las escrituras requieren autorización y confirmación visible. La aplicación enseña la sentencia y los parámetros antes de confirmarla. Las lecturas se realizan en una transacción de solo lectura y las operaciones tienen un límite de tiempo. Estas medidas acotan el prototipo; no reemplazan la autenticación por usuario ni los permisos mínimos de una instalación productiva.

## Registrar una venta como una sola operación

Una venta no debe descontar stock y registrar el movimiento en dos pasos independientes. El motor usa una sentencia con una expresión de tabla común: primero intenta reducir el stock cuando hay suficientes unidades y devuelve el producto actualizado; luego crea el registro de venta a partir de esa fila. Si el producto no existe o el stock es insuficiente, el primer paso no devuelve una fila y el `INSERT` tampoco registra nada.

Este patrón mantiene el descuento y el movimiento dentro de una misma sentencia de PostgreSQL. La aplicación muestra la respuesta para que el equipo pueda comprobar el saldo resultante durante una demostración con datos ficticios.

## Pruebas y aprendizaje

El workflow incluye pruebas para la validación de parámetros, consultas de CRUD, rechazo de entradas no permitidas y consistencia del stock. Las pruebas de base de datos usan una base desechable llamada `chatbot_test`; no se deben ejecutar contra datos importantes porque preparan el esquema de nuevo.

La idea principal es que un modelo de lenguaje puede ayudar a mapear una frase a una intención, pero no debe definir libremente qué instrucciones SQL recibe la base. Las restricciones, las consultas preparadas y las transacciones hacen cumplir las reglas de negocio en el lugar adecuado.

**Código y automatización:** [Repositorio público](https://github.com/Mirandaasd/sql-chatbot-inventario) · [GitHub Actions](https://github.com/Mirandaasd/sql-chatbot-inventario/actions).

**Antes de publicar:** añade la URL real de la aplicación y del video, completa el nombre del autor y agrega una captura propia de una venta confirmada y del stock observado. No describas como ejecutada una prueba que aún no hayas realizado.

**Referencias:** [PostgreSQL: restricciones](https://www.postgresql.org/docs/current/ddl-constraints.html) · [PostgreSQL: transacciones](https://www.postgresql.org/docs/current/tutorial-transactions.html) · [Psycopg: parámetros de consulta](https://www.psycopg.org/psycopg3/docs/basic/params.html)
