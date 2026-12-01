# Publicacion paso a paso

## 1. GitHub

1. El repositorio público preparado para esta actividad es https://github.com/Mirandaasd/sql-chatbot-inventario. Si tu equipo debe usar otra cuenta u organización, crea allí un repositorio público llamado `sql-chatbot-inventario`.
2. Descomprime el ZIP de código y abre la carpeta `sql-chatbot` en VS Code. Asegúrate de incluir `.github`, `.gitignore` y `.env.example`.
3. En terminal ejecuta (reemplaza USUARIO por tu cuenta):

```bash
git init -b main
git add .
git status --short
git commit -m "feat: chatbot SQL de inventario y ventas"
git remote add origin https://github.com/USUARIO/sql-chatbot-inventario.git
git push -u origin main
```

Desde la carpeta del proyecto en tu equipo local, ejecuta los comandos anteriores y no subas `.env`. En Settings > Collaborators invita a los integrantes. En Actions verifica que `Tests and deployment gate` pase; si Actions está deshabilitado, habilítalo en Settings > Actions.

## 2. PostgreSQL en Neon

1. Entra en https://console.neon.tech/ y crea un proyecto de demostracion (elige un plan gratuito si esta disponible).
2. Crea o selecciona una base dedicada al chatbot. En Connect copia la cadena PostgreSQL directa (desactivar pooling para esta aplicacion sencilla). Conserva los parametros TLS de la URL.
3. Guarda la URL en privado: sera `DATABASE_URL`. El arranque crea las tablas y datos ficticios automaticamente.

Alternativa: Render Postgres. Su instancia gratuita expira a los 30 dias; por eso se propone Neon. Verifica cuotas y vigencia de los planes antes de seleccionar servicios.

## 3. Gemini

1. Abre https://aistudio.google.com/apikey, crea una API key para el proyecto.
2. Usa `GEMINI_API_KEY` como variable de entorno. El proyecto usa `gemini-3.8-flash`, compatible con la Interactions API y salidas estructuradas. Puedes cambiar `GEMINI_MODEL` por otro modelo vigente que admita ambas funciones. Revisa disponibilidad, cuotas y precios en tu cuenta antes de publicar.
3. No compartas la clave ni habilites facturacion sin revisar costos. Usa una clave diferente y revocala si se expone.

## 4. Render

1. En https://dashboard.render.com/ conecta GitHub y autoriza el repositorio.
2. New > Blueprint, elige el repo de GitHub y la rama main. Render detectara `render.yaml`.
3. Ingresa las variables pendientes: `DATABASE_URL`, `GEMINI_API_KEY`, `WRITE_ACCESS_CODE` (clave aleatoria larga, solo equipo). El modelo y la version de Python estan definidos en el blueprint.
4. Selecciona el plan gratuito si esta disponible; aplica el blueprint. El arranque ejecuta `python db.py` y despues Streamlit en el puerto de Render.
5. Copia la URL HTTPS que realmente aparezca y abrela. Prueba lectura anonima y escritura autorizada (no reveles la clave al grabar).

Si prefieres crear un Web Service manualmente: Python, rama main, build `pip install -r requirements.txt`, start `python db.py && streamlit run app.py --server.address=0.0.0.0 --server.port=$PORT --server.headless=true`, health check `/_stcore/health`. Configura las mismas variables y en Settings > Auto-Deploy elige **After CI Checks Pass**.

La instancia gratuita puede dormir tras un periodo de inactividad y tardar en arrancar. No es un servicio de produccion.

## 5. Comprobar despliegue automatizado

1. Modifica un texto del README o un detalle visible de la interfaz.
2. Haz commit y push a `main`.
3. Comprueba en GitHub Actions que pasan las pruebas unitarias y de integracion.
4. Comprueba en Render > Events que se inicia un nuevo despliegue y finaliza correctamente.
5. Guarda capturas de Actions, Render y de las operaciones SQL en el chatbot. Oculta claves y URL de BD.

## 6. Publicar evidencias

- Cada integrante publica su articulo en Medium, Dev.to o Hashnode. Usar borradores de `docs/`, ajustar a lo realmente hecho y completar URL/capturas.
- Publica un video de maximo 5 minutos en YouTube u otra red publica. Usa el guion adjunto.
- Envia al Telegram del curso los enlaces de todos los articulos y del video; incluye repo y app si lo deseas.
- Completa `ENTREGA_ENLACES.txt` con enlaces reales, comprime ese archivo en ZIP y sube el ZIP al aula.
- Abre todos los enlaces en una ventana privada para verificar acceso. No incluir claves ni enlaces de administracion.

## Referencias tecnicas

- https://ai.google.dev/gemini-api/docs/structured-output
- https://render.com/docs/deploys
- https://render.com/docs/blueprint-spec
- https://render.com/docs/free
- https://neon.com/docs/get-started-with-neon/connect-neon
- https://docs.streamlit.io/
