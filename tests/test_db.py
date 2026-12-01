import os
import unittest
from db import connect, initialize, execute
from engine import compile_intent

@unittest.skipUnless(os.getenv('RUN_DB_TESTS') == '1', 'Requires disposable PostgreSQL test DB')
class DatabaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with connect() as conn:
            name = conn.execute('SELECT current_database() AS name').fetchone()['name']
            if name != 'chatbot_test': raise RuntimeError('Use only chatbot_test for destructive tests.')
    def setUp(self):
        with connect() as conn: conn.execute('DROP SCHEMA IF EXISTS inventario CASCADE')
        initialize()
    def run_intent(self, op, **kwargs):
        return execute(compile_intent({'operacion':op, **kwargs}), authorized=True)
    def test_seed_is_idempotent(self):
        initialize()
        self.assertEqual(len(self.run_intent('listar')), 6)
    def test_crud(self):
        item = self.run_intent('insertar',nombre='USB prueba',categoria='Accesorios',precio=25,stock=10)[0]
        i = item['id']
        self.assertEqual(self.run_intent('actualizar_precio',id=i,precio=30)[0]['precio'],30)
        self.assertEqual(self.run_intent('actualizar_stock',id=i,stock=7)[0]['stock'],7)
        self.assertEqual(self.run_intent('eliminar',id=i)[0]['id'],i)
        self.assertEqual(self.run_intent('buscar',nombre='USB prueba'),[])
    def test_sale_and_insufficient_stock(self):
        self.assertEqual(self.run_intent('registrar_venta',id=1,cantidad=2)[0]['total'],160)
        self.assertEqual(self.run_intent('buscar',nombre='Teclado')[0]['stock'],18)
        self.assertEqual(self.run_intent('registrar_venta',id=1,cantidad=100),[])
        self.assertEqual(self.run_intent('total_ventas')[0]['total'],160)
    def test_injection(self):
        self.assertEqual(self.run_intent('buscar',nombre="x'; DROP TABLE productos; --"),[])
        self.assertEqual(len(self.run_intent('listar')),6)
