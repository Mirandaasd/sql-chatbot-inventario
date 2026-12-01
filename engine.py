"""Convert validated intents into fixed, parameterized PostgreSQL statements."""
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation


@dataclass(frozen=True)
class Query:
    sql: str
    params: tuple = ()
    write: bool = False


def text(value):
    if not isinstance(value, str) or not 1 <= len(value.strip()) <= 100:
        raise ValueError('Se necesita un nombre o categoria de 1 a 100 caracteres.')
    return value.strip()


def integer(value, minimum=0):
    if type(value) is not int or not minimum <= value <= 1_000_000:
        raise ValueError('Cantidad o identificador invalido.')
    return value


def money(value):
    try:
        if type(value) not in (float, int, str):
            raise ValueError()
        number = Decimal(str(value))
        if not number.is_finite() or not 0 <= number <= 1_000_000 or number != number.quantize(Decimal('0.01')):
            raise ValueError()
        return number
    except (InvalidOperation, ValueError):
        raise ValueError('Precio invalido: use hasta dos decimales.') from None


# All identifiers and SQL operators originate in source code, never user/model output.
COLS = 'id, nombre, categoria, precio, stock'
BASE = f'SELECT {COLS} FROM inventario.productos'
FIELDS = {'id': lambda v: integer(v, 1), 'nombre': text, 'categoria': text, 'precio': money, 'stock': integer, 'cantidad': lambda v: integer(v, 1)}
OPS = {
    'listar': (), 'buscar': ('nombre',), 'categoria': ('categoria',),
    'precio_menor': ('precio',), 'stock_bajo': ('stock',), 'resumen': (),
    'ventas': (), 'total_ventas': (), 'insertar': ('nombre', 'categoria', 'precio', 'stock'),
    'actualizar_precio': ('id', 'precio'), 'actualizar_stock': ('id', 'stock'),
    'eliminar': ('id',), 'registrar_venta': ('id', 'cantidad'), 'no_soportado': (),
}


def compile_intent(intent):
    if not isinstance(intent, dict) or not isinstance(intent.get('operacion'), str):
        raise ValueError('Solicitud no reconocida.')
    op = intent['operacion']
    if op not in OPS or op == 'no_soportado':
        raise ValueError('Consulta no soportada o ambigua. Indique los datos requeridos; para cambios use el ID del producto.')
    supplied = {k: v for k, v in intent.items() if k != 'operacion' and v is not None}
    if set(supplied) != set(OPS[op]):
        raise ValueError('Faltan datos o hay campos no permitidos para esta operacion.')
    p = {k: FIELDS[k](supplied[k]) for k in OPS[op]}
    tail = ' ORDER BY id LIMIT 100'
    if op == 'listar': return Query(BASE + tail)
    if op == 'buscar': return Query(BASE + ' WHERE strpos(lower(nombre), lower(%s)) > 0' + tail, (p['nombre'],))
    if op == 'categoria': return Query(BASE + ' WHERE lower(categoria) = lower(%s)' + tail, (p['categoria'],))
    if op == 'precio_menor': return Query(BASE + ' WHERE precio < %s' + tail, (p['precio'],))
    if op == 'stock_bajo': return Query(BASE + ' WHERE stock <= %s' + tail, (p['stock'],))
    if op == 'resumen': return Query('SELECT count(*) AS productos, coalesce(sum(stock),0) AS unidades, coalesce(sum(precio*stock),0) AS valor_inventario FROM inventario.productos')
    if op == 'ventas': return Query('SELECT v.id, v.producto_id, p.nombre, v.cantidad, v.precio_unitario, v.cantidad*v.precio_unitario AS total, v.fecha FROM inventario.ventas v JOIN inventario.productos p ON p.id=v.producto_id ORDER BY v.id DESC LIMIT 100')
    if op == 'total_ventas': return Query('SELECT count(*) AS ventas, coalesce(sum(cantidad*precio_unitario),0) AS total FROM inventario.ventas')
    if op == 'insertar': return Query(f'INSERT INTO inventario.productos (nombre,categoria,precio,stock) VALUES (%s,%s,%s,%s) RETURNING {COLS}', tuple(p[k] for k in OPS[op]), True)
    if op == 'actualizar_precio': return Query(f'UPDATE inventario.productos SET precio=%s WHERE id=%s RETURNING {COLS}', (p['precio'],p['id']), True)
    if op == 'actualizar_stock': return Query(f'UPDATE inventario.productos SET stock=%s WHERE id=%s RETURNING {COLS}', (p['stock'],p['id']), True)
    if op == 'eliminar': return Query(f'DELETE FROM inventario.productos WHERE id=%s RETURNING {COLS}', (p['id'],), True)
    if op == 'registrar_venta': return Query('WITH descuento AS (UPDATE inventario.productos SET stock=stock-%s WHERE id=%s AND stock >= %s RETURNING id,precio) INSERT INTO inventario.ventas (producto_id,cantidad,precio_unitario) SELECT id,%s,precio FROM descuento RETURNING id,producto_id,cantidad,precio_unitario,cantidad*precio_unitario AS total,fecha', (p['cantidad'],p['id'],p['cantidad'],p['cantidad']), True)
    raise ValueError('Operacion no permitida.')
