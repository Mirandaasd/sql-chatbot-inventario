# CI/CD para un chatbot SQL: pruebas automáticas y despliegue en Render

**Autor/a:** reemplazar con el nombre del integrante 3 antes de publicar.

Un proyecto no queda desplegado solo por tener un archivo de configuración. En esta actividad preparamos un flujo para que los cambios pasen primero por una verificación automática y, si la cuenta y el servicio están conectados, puedan publicarse después en una aplicación web.

## El flujo de CI

El archivo `.github/workflows/ci.yml` se activa en cambios a `main`, en pull requests y manualmente desde Actions. GitHub Actions obtiene el código, configura Python, instala `requirements.txt` y levanta PostgreSQL 16 como servicio temporal. Las pruebas comprueban el motor de consultas y las operaciones de base de datos. Al terminar el job, la base temporal desaparece; las credenciales definidas para CI son valores de prueba, no secretos de producción.

La aplicación no necesita una clave de Gemini para estas pruebas. El motor traduce objetos de intención a consultas fijas y el workflow ejercita esa lógica directamente. Así se detectan errores de validación, autorización, CRUD y registro de ventas sin consumir llamadas a una API externa.

## Despliegue configurado como infraestructura

`render.yaml` describe el servicio Python, el comando de instalación, el comando de arranque y el endpoint de salud de Streamlit. La base PostgreSQL se configura por separado y la URL se guarda en `DATABASE_URL`. También se guardan en el panel de Render `GEMINI_API_KEY` y `WRITE_ACCESS_CODE`; nunca se agregan al repositorio ni al video.

El campo `autoDeployTrigger: checksPass` indica que Render espere los checks del commit antes de iniciar un despliegue automático. GitHub Actions publica el resultado del workflow como un check. La aplicación escucha el puerto que asigna la plataforma y ejecuta la inicialización del esquema al arrancar.

## Qué significa verificarlo

La configuración en Git es solo una parte de la entrega. El equipo todavía debe crear el repositorio público, conectarlo con Render, configurar los secretos y confirmar que Actions termine en verde y que el servicio responda en su URL pública. El plan gratuito puede suspender servicios inactivos y tiene límites de uso; no debe presentarse como una solución de producción.

Para documentar una publicación real, guarda el enlace del commit, una captura del check exitoso, el evento de despliegue completado en Render y una consulta hecha en la aplicación. Oculta claves y cadenas de conexión. Si un check falla o el servicio no responde, describe el error y el cambio que lo resolvió antes de afirmar que el despliegue funciona.

## Cierre

El flujo CI/CD vuelve repetible la verificación del proyecto: las pruebas se ejecutan con cada cambio y Render puede desplegar solo después de los checks. La automatización no reemplaza la observación del servicio, la configuración privada de credenciales ni la comprobación final de la URL.

**Código y automatización:** [Repositorio público](https://github.com/Mirandaasd/sql-chatbot-inventario) · [GitHub Actions](https://github.com/Mirandaasd/sql-chatbot-inventario/actions).

**Antes de publicar:** añade la URL real de la aplicación y del video, completa el nombre del autor e incorpora capturas de un check verde y del despliegue del commit que verificó el equipo.

**Referencias:** [GitHub Actions: workflows](https://docs.github.com/actions/writing-workflows) · [Render: despliegues](https://render.com/docs/deploys) · [Render: especificación de Blueprints](https://render.com/docs/blueprint-spec)
