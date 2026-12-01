import unittest
from engine import compile_intent
from db import execute

class EngineTests(unittest.TestCase):
    def test_select(self):
        q = compile_intent({'operacion':'listar'})
        self.assertFalse(q.write)
        self.assertIn('LIMIT 100', q.sql)
    def test_price(self):
        q = compile_intent({'operacion':'precio_menor','precio':100})
        self.assertIn('precio < %s', q.sql)
        self.assertEqual(q.params, (100,))
    def test_injection_is_parameter(self):
        value = "x'; DROP TABLE productos; --"
        q = compile_intent({'operacion':'buscar','nombre':value})
        self.assertNotIn(value, q.sql)
        self.assertEqual(q.params, (value,))
    def test_reject_unknown(self):
        for data in [{'operacion':'drop'}, {'operacion':'no_soportado'}, {'operacion':'listar','sql':'DROP TABLE x'}]:
            with self.subTest(data=data), self.assertRaises(ValueError): compile_intent(data)
    def test_invalid_numbers(self):
        for value in [-1, True, 1.111, float('nan'), float('inf')]:
            with self.subTest(value=value), self.assertRaises(ValueError): compile_intent({'operacion':'precio_menor','precio':value})
    def test_write_requires_id(self):
        with self.assertRaises(ValueError): compile_intent({'operacion':'eliminar'})
    def test_write_authorization(self):
        q = compile_intent({'operacion':'eliminar','id':1})
        with self.assertRaises(PermissionError): execute(q)
    def test_insert(self):
        q = compile_intent({'operacion':'insertar','nombre':'Demo','categoria':'Test','precio':50,'stock':4})
        self.assertTrue(q.write)
        self.assertEqual(q.params, ('Demo','Test',50,4))
    def test_update_targeted(self):
        q = compile_intent({'operacion':'actualizar_stock','id':2,'stock':9})
        self.assertIn('WHERE id=%s',q.sql)
        self.assertEqual(q.params,(9,2))
    def test_sale_atomic(self):
        q = compile_intent({'operacion':'registrar_venta','id':1,'cantidad':2})
        self.assertIn('stock >= %s',q.sql)
        self.assertEqual(q.params,(2,1,2,2))
    def test_no_zero_sale(self):
        with self.assertRaises(ValueError): compile_intent({'operacion':'registrar_venta','id':1,'cantidad':0})

if __name__ == '__main__': unittest.main()
