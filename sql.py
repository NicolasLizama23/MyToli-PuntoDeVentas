import sqlite3
from sqlite3 import Error

class FuncionesSQL:
    def create_connection(path):
        connection = None
        try:
            connection = sqlite3.connect(path)
            print("Connection to SQLite DB successful")
        except Error as e:
            print(f"The error '{e}' occurred")

        return connection

    def execute_query(connection, query, data_tuple):
        cursor = connection.cursor()
        try:
            cursor.execute(query, data_tuple)
            connection.commit()
            print("Query executed successfully")
            return cursor.lastrowid
        except Error as e:
            print(f"The error '{e}' occurred")

    def execute_read_query(connection, query, data_tuple=()):
        cursor = connection.cursor()
        result = None
        try:
            cursor.execute(query, data_tuple)
            result = cursor.fetchall()
            return result
        except Error as e:
            print(f"The error '{e}' occurred")




    def create_tables():
        connection = FuncionesSQL.create_connection("sdbMYTOLI.sqlite")

        tabla_productos = """
        CREATE TABLE IF NOT EXISTS productos(
         codigo TEXT PRIMARY KEY, 
         nombre TEXT NOT NULL, 
         precio INTEGER NOT NULL, 
         cantidad INTEGER NOT NULL
        );
        """

        tabla_usuarios = """
        CREATE TABLE IF NOT EXISTS usuarios(
         username TEXT PRIMARY KEY, 
         nombre TEXT NOT NULL, 
         password TEXT NOT NULL,
         tipo TEXT NOT NULL
        );
        """

        tabla_ventas = """
        CREATE TABLE IF NOT EXISTS ventas(
         id INTEGER PRIMARY KEY, 
         total INTEGER NOT NULL, 
         fecha TIMESTAMP,
         username TEXT  NOT NULL, 
         FOREIGN KEY(username) REFERENCES usuarios(username)
        );
        """

        tabla_ventas_detalle = """
        CREATE TABLE IF NOT EXISTS ventas_detalle(
         id INTEGER PRIMARY KEY, 
         id_venta TEXT NOT NULL, 
         precio INTEGER NOT NULL,
         producto TEXT NOT NULL,
         cantidad INTEGER NOT NULL,
         FOREIGN KEY(id_venta) REFERENCES ventas(id),
         FOREIGN KEY(producto) REFERENCES productos(codigo)
        );
        """

        FuncionesSQL.execute_query(connection, tabla_productos, tuple()) 
        FuncionesSQL.execute_query(connection, tabla_usuarios, tuple()) 
        FuncionesSQL.execute_query(connection, tabla_ventas, tuple()) 
        FuncionesSQL.execute_query(connection, tabla_ventas_detalle, tuple()) 

if __name__=="__main__":
#    from datetime import datetime, timedelta
    connection = FuncionesSQL.create_connection("sdbMYTOLI.sqlite")

#    eliminar_prod = "DROP TABLE productos;"
    eliminar_venta = "DROP TABLE ventas;"
#    eliminar_ventas = "DROP TABLE ventas_detalle;"
    FuncionesSQL.execute_query(connection, eliminar_venta, tuple())
#


#    fecha1= datetime.today()-timedelta(days=3)
#   neuva_data=(fecha1, 2)
#    actualizar = """
#    UPDATE
#      ventas
#    SET
#      fecha=?
#    WHERE
#      id = ?
#    """

# FuncionesSQL.execute_query(connection, actualizar, neuva_data)

#    select_ventas = "SELECT * from ventas"
#    ventas = FuncionesSQL.execute_read_query(connection, select_ventas)
#    if ventas:
#        for venta in ventas:
#            print("type:", type(venta), "venta:",venta)
#

#    select_ventas_detalle = "SELECT * from ventas_detalle"
#    ventas_detalle = FuncionesSQL.execute_read_query(connection, select_ventas_detalle)
#   if ventas_detalle:
#        for venta in ventas_detalle:
#           print("type:", type(venta), "venta:",venta)

#    create_user_table = """
#        CREATE TABLE IF NOT EXISTS usuarios(
#        username TEXT PRIMARY KEY, 
#        nombre TEXT NOT NULL, 
#        password TEXT NOT NULL,
#        tipo TEXT NOT NULL
#        );
#        """
#    FuncionesSQL.execute_query(connection, create_user_table, tuple()) 

#    create_product_table = """
#     CREATE TABLE IF NOT EXISTS productos(
#      codigo TEXT PRIMARY KEY, 
#      nombre TEXT NOT NULL, 
#      precio REAL NOT NULL, 
#      cantidad INTEGER NOT NULL
#    );
#     """ 
#    FuncionesSQL.execute_query(connection, create_product_table, tuple()) 
    



#    select_products = "SELECT * from productos"
#    productos = FuncionesSQL.execute_read_query(connection, select_products)
#    for producto in productos:
#        print(producto)



#    usuario_tuple=('nicolon', 'Nicolas', '1234', 'Admin')
#    crear_usuario = """
#    INSERT INTO
#      usuarios (username, nombre, password, tipo)
#    VALUES
#        (?,?,?,?);
#    """
#    FuncionesSQL.execute_query(connection, crear_usuario, usuario_tuple) 


    select_users = "SELECT * from usuarios"
    usuarios = FuncionesSQL.execute_read_query(connection, select_users)
    for usuario in usuarios:
         print("type:", type(usuario), "usuario:",usuario)

#    neuva_data=('Persona 55', '123', 'admin', 'persona1')
#    actualizar = """
#     UPDATE
#       usuarios
#     SET
#       nombre=?, password=?, tipo = ?
#     WHERE
#     username = ?
#     """
#    FuncionesSQL.execute_query(connection, actualizar, neuva_data)

#    select_users = "SELECT * from usuarios"
#    usuarios = FuncionesSQL.execute_read_query(connection, select_users)
#    for usuario in usuarios:
#         print("type:", type(usuario), "usuario:",usuario)



#    select_products = "SELECT * from productos"
#    productos = FuncionesSQL.execute_read_query(connection, select_products)
#    for producto in productos:
#         print(producto)

#    select_users = "SELECT * from usuarios"
#    usuarios = FuncionesSQL.execute_read_query(connection, select_users)
#    for usuario in usuarios:
#        print("type:", type(usuario), "usuario:",usuario)

#    producto_a_borrar=('888',)
#    borrar = """DELETE from productos where codigo = ?"""
#    FuncionesSQL.execute_query(connection, borrar, producto_a_borrar)

#    select_products = "SELECT * from productos"
#    productos = FuncionesSQL.execute_read_query(connection, select_products)
#    for producto in productos:
#         print(producto)
