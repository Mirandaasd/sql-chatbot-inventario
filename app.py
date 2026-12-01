import hmac
import logging
import os
import time
import streamlit as st
from ai import interpret
from db import execute
from engine import compile_intent

logging.basicConfig(level=logging.INFO)
st.set_page_config(page_title='SQL Chatbot | Inventario', page_icon='📦', layout='wide')
st.title('SQL Chatbot · Inventario y ventas')
st.caption('Base de Datos II · U3 · Python / PostgreSQL / Gemini')
st.caption("Universidad Privada de Tacna | Actividad Grupal 01-U3 | v1.1")

with st.sidebar:
    st.header('Modo de acceso')
    access = st.text_input('Clave de edicion', type='password')
    expected = os.getenv('WRITE_ACCESS_CODE', '')
    authorized = bool(expected) and hmac.compare_digest(access.encode(), expected.encode())
    st.info('Edicion habilitada' if authorized else 'Solo lectura (publico)')
    st.markdown('**Ejemplos**\n- Lista los productos\n- Productos con precio menor a 100\n- Stock menor o igual a 5\n- Resume el inventario\n- Total de ventas\n- Actualiza el precio del producto ID 1 a 90\n- Registra una venta de 2 unidades del ID 1')
    st.caption('Utilice solo datos ficticios. Las preguntas se envian a Gemini; no se envian credenciales ni resultados de la base de datos.')
    if st.button('Limpiar chat'):
        st.session_state.history = []
        st.session_state.pending = None
        st.rerun()

if not os.getenv('DATABASE_URL') or not os.getenv('GEMINI_API_KEY'):
    st.error('Configuracion pendiente: DATABASE_URL y GEMINI_API_KEY son obligatorios.')
    st.stop()

if 'history' not in st.session_state: st.session_state.history = []
if 'pending' not in st.session_state: st.session_state.pending = None
if 'last_request' not in st.session_state: st.session_state.last_request = 0.0

def add(message, query=None, rows=None):
    st.session_state.history.append({'role':'assistant','text':message,'query':query,'rows':rows})
    st.session_state.history = st.session_state.history[-30:]


def run_query(query):
    try:
        rows = execute(query, authorized=authorized)
        if query.write:
            msg = 'Operacion confirmada y ejecutada.' if rows else 'No se modificaron registros: ID inexistente o stock insuficiente.'
        else:
            msg = f'Resultado: {len(rows)} fila(s). Las listas muestran como maximo 100 registros.'
        add(msg, query, rows)
    except Exception as exc:
        logging.warning('Database operation failed: %s', type(exc).__name__)
        add('No se pudo ejecutar la operacion. Compruebe datos, duplicados, relaciones y conexion.', query)

for item in st.session_state.history:
    with st.chat_message(item['role']):
        st.text(item['text'])
        if item.get('query'):
            with st.expander('SQL y parametros', expanded=False):
                st.code(item['query'].sql, language='sql')
                st.text(str(item['query'].params))
        if item.get('rows'):
            st.dataframe(item['rows'], hide_index=True, use_container_width=True)

pending = st.session_state.pending
if pending:
    st.warning('Cambio pendiente. Verifique el SQL y los parametros antes de confirmar.')
    st.code(pending.sql, language='sql')
    st.text(str(pending.params))
    yes, no = st.columns(2)
    if yes.button('Confirmar cambio', disabled=not authorized, type='primary'):
        st.session_state.pending = None
        run_query(pending)
        st.rerun()
    if no.button('Cancelar cambio'):
        st.session_state.pending = None
        add('Operacion cancelada. No se modificaron datos.')
        st.rerun()

prompt = st.chat_input('Escribe una solicitud sobre el inventario...', max_chars=500, disabled=bool(pending))
if prompt:
    if time.monotonic() - st.session_state.last_request < 3:
        st.warning('Espera unos segundos entre consultas.')
        st.stop()
    st.session_state.last_request = time.monotonic()
    st.session_state.history.append({'role':'user','text':prompt})
    with st.spinner('Interpretando solicitud...'):
        try:
            query = compile_intent(interpret(prompt))
            if query.write:
                if authorized: st.session_state.pending = query
                else: add('La escritura requiere una clave de edicion.', query)
            else: run_query(query)
        except ValueError as exc:
            # Never display provider payloads or exception details from JSON parsing.
            add('Solicitud no soportada o datos invalidos. Prueba un ejemplo del menu e indica ID para modificaciones.')
        except Exception as exc:
            logging.warning('Interpretation failed: %s', type(exc).__name__)
            add('No se pudo interpretar la solicitud. Verifica el modelo, la API y su cuota.')
    st.rerun()
