CREATE SCHEMA IF NOT EXISTS inventario;
CREATE TABLE IF NOT EXISTS inventario.productos (
    id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nombre varchar(100) NOT NULL UNIQUE,
    categoria varchar(100) NOT NULL,
    precio numeric(12,2) NOT NULL CHECK (precio >= 0),
    stock integer NOT NULL CHECK (stock >= 0)
);
CREATE TABLE IF NOT EXISTS inventario.ventas (
    id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    producto_id integer NOT NULL REFERENCES inventario.productos(id) ON DELETE RESTRICT,
    cantidad integer NOT NULL CHECK (cantidad > 0),
    precio_unitario numeric(12,2) NOT NULL CHECK (precio_unitario >= 0),
    fecha timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS inventario.migraciones (version integer PRIMARY KEY);
-- Seed once, even if all products are later deleted.
WITH primera AS (INSERT INTO inventario.migraciones VALUES (1) ON CONFLICT DO NOTHING RETURNING version)
INSERT INTO inventario.productos (nombre,categoria,precio,stock)
SELECT nombre,categoria,precio,stock FROM primera CROSS JOIN (VALUES
    ('Teclado','Perifericos',80.00,20), ('Mouse','Perifericos',45.00,35),
    ('Monitor','Pantallas',650.00,8), ('Audifonos','Audio',95.00,12),
    ('Webcam','Perifericos',120.00,4), ('Laptop','Computadoras',2300.00,5)
) AS datos(nombre,categoria,precio,stock);
