from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.lang import Builder
from kivy.uix.screenmanager import Screen
from sql import FuncionesSQL
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.recycleview import RecycleView
from kivy.uix.recycleview.views import RecycleDataViewBehavior
from kivy.properties import BooleanProperty
from kivy.uix.recycleboxlayout import RecycleBoxLayout
from kivy.uix.popup import Popup
from kivy.uix.behaviors import FocusBehavior
from kivy.uix.recycleview.layout import LayoutSelectionBehavior
from kivy.clock import Clock
from kivy.uix.dropdown import DropDown
from datetime import datetime, timedelta
import csv
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side

Builder.load_file('interfaz_usuario/usuario.kv')

class SelectableRecycleBoxLayout(FocusBehavior, LayoutSelectionBehavior,
                                 RecycleBoxLayout):
    ''' Adds selection and focus behaviour to the view. '''
    touch_deselect_last = BooleanProperty(True)


class SelectableUsuarioLabel(RecycleDataViewBehavior, BoxLayout):
    ''' Add selection support to the Label '''
    index = None
    selected = BooleanProperty(False)
    selectable = BooleanProperty(True)

    def refresh_view_attrs(self, rv, index, data):
            self.index = index
            self.ids['_hashtag'].text = str(1+index)
            self.ids['_nombre'].text = data['nombre'].title()
            self.ids['_username'].text = data['username']
            self.ids['_tipo'].text = str(data['tipo'])
            return super(SelectableUsuarioLabel, self).refresh_view_attrs(
                rv, index, data)

    def on_touch_down(self, touch):
        ''' Add selection on touch down '''
        if super(SelectableUsuarioLabel, self).on_touch_down(touch):
            return True
        if self.collide_point(*touch.pos) and self.selectable:
            return self.parent.select_with_touch(self.index, touch)

    def apply_selection(self, rv, index, is_selected):
        ''' Respond to the selection of items in the view. '''
        self.selected = is_selected
        if is_selected:
            rv.data[index]['seleccionado']=True
        else:
            rv.data[index]['seleccionado']=False

class SelectableProductoLabel(RecycleDataViewBehavior, BoxLayout):
    ''' Add selection support to the Label '''
    index = None
    selected = BooleanProperty(False)
    selectable = BooleanProperty(True)

    def refresh_view_attrs(self, rv, index, data):
            self.index = index
            self.ids['_hashtag'].text = str(1+index)
            self.ids['_codigo'].text = data['codigo']
            self.ids['_articulo'].text = data['nombre'].capitalize()
            self.ids['_cantidad'].text = str(data['cantidad'])
            self.ids['_precio'].text = str("{:.0f}".format(data['precio']))
            return super(SelectableProductoLabel, self).refresh_view_attrs(
                rv, index, data)

    def on_touch_down(self, touch):
        ''' Add selection on touch down '''
        if super(SelectableProductoLabel, self).on_touch_down(touch):
            return True
        if self.collide_point(*touch.pos) and self.selectable:
            return self.parent.select_with_touch(self.index, touch)

    def apply_selection(self, rv, index, is_selected):
        ''' Respond to the selection of items in the view. '''
        self.selected = is_selected
        if is_selected:
            rv.data[index]['seleccionado']=True
        else:
            rv.data[index]['seleccionado']=False

class ItemVentaLabel(RecycleDataViewBehavior, BoxLayout):
	index = None

	def refresh_view_attrs(self, rv, index, data):
		self.index = index
		self.ids['_hashtag'].text = str(1+index)
		self.ids['_codigo'].text = data['codigo']
		self.ids['_articulo'].text = data['producto'].capitalize()
		self.ids['_cantidad'].text = str(data['cantidad'])
		self.ids['_precio_por_articulo'].text = str("{:.0f}".format(data['precio']))+" /artículo"
		self.ids['_total'].text= str("{:.0f}".format(data['total']))
		return super(ItemVentaLabel, self).refresh_view_attrs(
            rv, index, data)

class SelectableVentaLabel(RecycleDataViewBehavior, BoxLayout):
	index = None
	selected = BooleanProperty(False)
	selectable = BooleanProperty(True)

	def refresh_view_attrs(self, rv, index, data):
		self.index = index
		self.ids['_hashtag'].text = str(1+index)
		self.ids['_username'].text = data['username']
		self.ids['_cantidad'].text = str(data['productos'])
		self.ids['_total'].text = '$ '+ "{:,}".format(int(data['total'])).replace(",", ".")
		self.ids['_time'].text = str(data['fecha'].strftime("%H:%M:%S"))
		self.ids['_date'].text = str(data['fecha'].strftime("%d/%m/%Y"))
		return super(SelectableVentaLabel, self).refresh_view_attrs(
            rv, index, data)

	def on_touch_down(self, touch):
		if super(SelectableVentaLabel, self).on_touch_down(touch):
			return True
		if self.collide_point(*touch.pos) and self.selectable:
			return self.parent.select_with_touch(self.index, touch)

	def apply_selection(self, rv, index, is_selected):
		self.selected = is_selected
		if is_selected:
			rv.data[index]['seleccionado']=True
		else:
			rv.data[index]['seleccionado']=False

class AdminRV(RecycleView):
    def __init__(self, **kwargs):
        super(AdminRV, self).__init__(**kwargs)
        self.data = []

    def agregar_datos(self, datos): 
        for dato in datos:
            dato['seleccionado']=False
            self.data.append(dato)
        self.refresh_from_data()


    def dato_seleccionado(self):
        indice=-1
        for i in range(len(self.data)):
            if self.data[i]['seleccionado']:
                indice=i
                break
        return indice
    
class ProductoPopup(Popup):
    def __init__(self, agregar_callback, **kwargs):
        super(ProductoPopup, self).__init__(**kwargs)
        self.agregar_callback=agregar_callback

    def abrir(self, agregar, producto=None):
        if agregar:
            self.ids.producto_info_1.text='Agregar Nuevo Producto'
            self.ids.producto_codigo.disabled=False
        else:
            self.ids.producto_info_1.text='Modificar Producto'
            self.ids.producto_codigo.text=producto['codigo']
            self.ids.producto_codigo.disabled=True
            self.ids.producto_nombre.text=producto['nombre']
            self.ids.producto_cantidad.text=str(producto['cantidad'])
            self.ids.producto_precio.text=str(producto['precio'])
        self.open()
    
    def verificar(self, producto_codigo, producto_nombre, producto_cantidad, producto_precio):
        alert1='Falta: '
        alert2=''
        validado={}
        if not producto_codigo:
            alert1+='Codigo. '
            validado['codigo']=False
        else:
            try:
                numeric=int(producto_codigo)
                validado['codigo']=producto_codigo
            except:
                alert2+='Codigo no valido. '
                validado['codigo']=False
        if not producto_nombre:
            alert1+='Nombre. '
            validado['nombre']=False
        else:
            validado['nombre']=producto_nombre.lower()

        if not producto_precio:
            alert1+='Precio. '
            validado['precio']=False
        else:
            try:
                numeric=int(producto_precio)
                validado['precio']=producto_precio
            except:
                alert2+='Precio no valido. '
                validado['precio']=False

        if not producto_cantidad:
            alert1+='Cantidad. '
            validado['cantidad']=False
        else:
            try:
                numeric=int(producto_cantidad)
                validado['cantidad']=producto_cantidad
            except:
                alert2+='Cantidad no valida. '
                validado['cantidad']=False

        valores=list(validado.values())
        if False in valores:
            self.ids.no_valid_notif.text=alert1+alert2
        else:
            self.ids.no_valid_notif.text='Validado'
            validado['cantidad']=int(validado['cantidad'])
            validado['precio']=int(validado['precio'])
            self.agregar_callback(True, validado)
            self.dismiss()



class VistaProductos(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        Clock.schedule_once(self.cargarProductos, 1)

    def cargarProductos(self, *args):
        _productos=[]
        connection = FuncionesSQL.create_connection("sdbMYTOLI.sqlite")
        invetario_sql= FuncionesSQL.execute_read_query(connection, "SELECT * FROM productos")
        if invetario_sql:
            for producto in invetario_sql:
                _productos.append({'codigo': producto[0], 'nombre': producto[1], 'precio': producto[2], 'cantidad': producto[3]})
        self.ids.rv_productos.agregar_datos(_productos)

    def agregarProducto(self, agregar=False, validado=None):
        if agregar:
            producto_tuple=tuple(validado.values())
            connection = FuncionesSQL.create_connection("sdbMYTOLI.sqlite")
            crearProducto= """
            INSERT INTO
                productos (codigo, nombre, precio, cantidad)
            VALUES
                (?, ?, ?, ?);
            """
            FuncionesSQL.execute_query(connection, crearProducto, producto_tuple)
            self.ids.rv_productos.data.append(validado)
            self.ids.rv_productos.refresh_from_data()
        else:
            popup=ProductoPopup(self.agregarProducto)
            popup.abrir(True)

    def modificarProducto(self, modificar=False, validado=None):
        indice=self.ids.rv_productos.dato_seleccionado()
        if modificar:
            producto_tuple=(validado['nombre'], validado['precio'], validado['cantidad'], validado['codigo'])
            connection = FuncionesSQL.create_connection("sdbMYTOLI.sqlite")
            actualizar= """
            UPDATE
                productos
            SET
                nombre=?, precio=?, cantidad=?
            WHERE
                codigo=?
            """
            FuncionesSQL.execute_query(connection, actualizar, producto_tuple)
            self.ids.rv_productos.data[indice]['nombre']=validado['nombre']
            self.ids.rv_productos.data[indice]['cantidad']=validado['cantidad']
            self.ids.rv_productos.data[indice]['precio']=validado['precio']
            self.ids.rv_productos.refresh_from_data()
            
        else:
            if indice>0:
                producto=self.ids.rv_productos.data[indice]
                popup=ProductoPopup(self.modificarProducto)
                popup.abrir(False, producto)


    def eliminarProducto(self):
        indice=self.ids.rv_productos.dato_seleccionado()
        if indice>=0:
            producto_tuple=(self.ids.rv_productos.data[indice]['codigo'],)
            connection = FuncionesSQL.create_connection("sdbMYTOLI.sqlite")
            borrar= """DELETE FROM productos WHERE codigo=? """
            FuncionesSQL.execute_query(connection, borrar, producto_tuple)
            self.ids.rv_productos.data.pop(indice)
            self.ids.rv_productos.refresh_from_data()

    def actualizar_productos(self, productos_actualizados):
        for producto_nuevo in productos_actualizados:
            for producto_viejo in self.ids.rv_productos.data:
                 if producto_nuevo['codigo']==producto_viejo['codigo']:
                      producto_viejo['cantidad']=producto_nuevo['cantidad']
                      break
        self.ids.rv_productos.refresh_from_data()

class UsuarioPopup(Popup):
	def __init__(self, _agregar_callback, **kwargs):
		super(UsuarioPopup, self).__init__(**kwargs)
		self.agregar_usuario=_agregar_callback

	def abrir(self, agregar, usuario=None):
		if agregar:
			self.ids.usuario_info_1.text='Agregar Usuario Nuevo'
			self.ids.usuario_username.disabled=False
		else:
			self.ids.usuario_info_1.text='Modificar Usuario'
			self.ids.usuario_username.text=usuario['username']
			self.ids.usuario_username.disabled=True
			self.ids.usuario_nombre.text=usuario['nombre']
			self.ids.usuario_password.text=usuario['password']
			if usuario['tipo']=='admin':
				self.ids.admin_tipo.state='down'
			else:
				self.ids.trabajador_tipo.state='down'
		self.open()

	def verificar(self, usuario_username, usuario_nombre, usuario_password, admin_tipo, trabajador_tipo):
		alert1 = 'Falta: '
		validado = {}
		if not usuario_username:
			alert1+='Username. '
			validado['username']=False
		else:
			validado['username']=usuario_username

		if not usuario_nombre:
			alert1+='Nombre. '
			validado['nombre']=False
		else:
			validado['nombre']=usuario_nombre.lower()

		if not usuario_password:
			alert1+='Password. '
			validado['password']=False
		else:
			validado['password']=usuario_password

		if admin_tipo=='normal' and trabajador_tipo=='normal':
			alert1+='Tipo. '
			validado['tipo']=False
		else:
			if admin_tipo=='down':
				validado['tipo']='Admin'
			else:
				validado['tipo']='Trabajador'

		valores = list(validado.values())

		if False in valores:
			self.ids.no_valid_notif.text=alert1
		else:
			self.ids.no_valid_notif.text=''
			self.agregar_usuario(True,validado)
			self.dismiss()


class VistaUsuarios(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        Clock.schedule_once(self.cargar_usuarios, 1)

    def cargar_usuarios(self, *args):
        _usuarios=[]
        connection=FuncionesSQL.create_connection("sdbMYTOLI.sqlite")
        usuarios_sql = FuncionesSQL.execute_read_query(connection, "SELECT * from usuarios")
        if usuarios_sql:
            for usuario in usuarios_sql:
                _usuarios.append({'nombre': usuario[1], 'username': usuario[0], 'password': usuario[2], 'tipo': usuario[3]})
        self.ids.rv_usuarios.agregar_datos(_usuarios)

    def agregar_usuario(self, agregar=False, validado=None):
        if agregar:
            usuario_tuple=tuple(validado.values())
            connection=FuncionesSQL.create_connection("sdbMYTOLI.sqlite")
            crear_usuario = """
			INSERT INTO
				usuarios (username, nombre, password, tipo)
			VALUES
				(?,?,?,?);
			"""
            FuncionesSQL.execute_query(connection, crear_usuario, usuario_tuple)
            self.ids.rv_usuarios.data.append(validado)
            self.ids.rv_usuarios.refresh_from_data()
        else:
            popup=UsuarioPopup(self.agregar_usuario)
            popup.abrir(True)

    def modificar_usuario(self, modificar=False, validado=None):
        indice = self.ids.rv_usuarios.dato_seleccionado()
        if modificar:
            usuario_tuple=(validado['nombre'],validado['password'],validado['tipo'],validado['username'])
            connection=FuncionesSQL.create_connection("sdbMYTOLI.sqlite")
            actualizar = """
			UPDATE
			  usuarios
			SET
			  nombre=?, password=?, tipo = ?
			WHERE
			  username = ?
			"""
            FuncionesSQL.execute_query(connection, actualizar, usuario_tuple)
            self.ids.rv_usuarios.data[indice]['nombre']=validado['nombre']
            self.ids.rv_usuarios.data[indice]['tipo']=validado['tipo']
            self.ids.rv_usuarios.data[indice]['password']=validado['password']
            self.ids.rv_usuarios.refresh_from_data()
        else:
            if indice>=0:
                usuario = self.ids.rv_usuarios.data[indice]
                popup = UsuarioPopup(self.modificar_usuario)
                popup.abrir(False,usuario)
		

    def eliminar_usuario(self):
        indice = self.ids.rv_usuarios.dato_seleccionado()
        if indice>=0:
            usuario_tuple=(self.ids.rv_usuarios.data[indice]['username'],)
            connection=FuncionesSQL.create_connection("sdbMYTOLI.sqlite")
            borrar = """DELETE from usuarios where username = ?"""
            FuncionesSQL.execute_query(connection, borrar, usuario_tuple)
            self.ids.rv_usuarios.data.pop(indice)
            self.ids.rv_usuarios.refresh_from_data()

class InfoVentaPopup(Popup):
    connection=FuncionesSQL.create_connection("sdbMYTOLI.sqlite")
    select_item_query="SELECT nombre FROM productos WHERE codigo=?"
    def __init__(self, venta, **kwargs):
        super(InfoVentaPopup, self).__init__(**kwargs)	
        self.venta=[{"codigo": producto[3], "producto": FuncionesSQL.execute_read_query(self.connection, self.select_item_query, (producto[3],))[0][0], "cantidad": producto[4], "precio": producto[2], "total": producto[4]*producto[2]} for producto in venta]


    def mostrar(self):
        self.open()
        total_items=0
        total_dinero=0
        for articulo in self.venta:
            total_items+=articulo['cantidad']
            total_dinero+=articulo['total']
        self.ids.total_items.text=str(total_items)
        self.ids.total_dinero.text="$ " + "{:,}".format(int(total_dinero)).replace(",", ".")
        self.ids.info_rv.agregar_datos(self.venta)

    
class VistaVentas(Screen):
    productos_actuales=[]

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    def crear_excel(self):
        connection = FuncionesSQL.create_connection("sdbMYTOLI.sqlite")
        select_item_query = "SELECT nombre FROM productos WHERE codigo=?"
        
        if self.ids.ventas_rv.data:
            excel_nombre = "ventas_excel/"+"Venta del " + self.ids.date_id.text + ".xlsx"
            productos_excel = []
            total = 0

            for venta in self.productos_actuales:
                for item in venta:
                    item_found = next((producto for producto in productos_excel if producto["codigo"] == item[3]), None)
                    total += item[2] * item[4]
                    if item_found:
                        item_found['cantidad'] += item[4]
                        item_found['precio_total'] = item_found['precio'] * item_found['cantidad']
                    else:
                        nombre = FuncionesSQL.execute_read_query(connection, select_item_query, (item[3],))[0][0].title()
                        productos_excel.append({
                            'nombre': nombre,
                            'codigo': item[3],
                            'cantidad': item[4],
                            'precio': item[2],
                            'precio_total': item[2] * item[4]
                        })
            
            # Crear el archivo Excel
            workbook = Workbook()
            sheet = workbook.active
            sheet.title = "Ventas"

            fuente_header = Font(bold=True, color="FFFFFF")
            relleno_header = PatternFill(start_color="4CAF50", end_color="4CAF50", fill_type="solid")
            centrado = Alignment(horizontal="center", vertical="center")
            bordeado = Border(
                left=Side(style="thin"),
                right=Side(style="thin"),
                top=Side(style="thin"),
                bottom=Side(style="thin")
            )

            # Agregar encabezados
            encabezados = ['Nombre', 'Código', 'Cantidad', 'Precio', 'Precio Total']
            for col, encabezado in enumerate(encabezados, start=1):
                cell = sheet.cell(row=1, column=col, value=encabezado)
                cell.font = fuente_header
                cell.fill = relleno_header
                cell.alignment = centrado
                cell.border = bordeado

            # Agregar los datos de los productos
            for row_index, producto in enumerate(productos_excel, start=2):
                relleno_filas = PatternFill(start_color="F0F0F0", end_color="F0F0F0", fill_type="solid") if row_index % 2 == 0 else None
                sheet.append([
                    producto['nombre'],
                    producto['codigo'],
                    producto['cantidad'],
                    producto['precio'],
                    producto['precio_total']
                ])

                for col_index in range(1, 6):
                    cell = sheet.cell(row=row_index, column=col_index)
                    cell.border = bordeado
                    if relleno_filas:
                        cell.fill = relleno_filas

            # Agregar total al final
            total_filas = len(productos_excel) + 2
            sheet.append(['', '', '', 'Total:', total])
            for col_index in range(4, 6):
                cell = sheet.cell(row=total_filas, column=col_index)
                cell.font = Font(bold=True)
                cell.border = bordeado

            # Ajustar ancho de las columnas
            ancho_columnas = [35, 10, 10, 10, 15]
            for i, width in enumerate(ancho_columnas, start=1):
                sheet.column_dimensions[sheet.cell(row=1, column=i).column_letter].width = width

            # Guardar el archivo
            workbook.save(excel_nombre)
            self.ids.notificacion.text = 'Excel creado y guardado'
        else:
            self.ids.notificacion.text = 'No hay datos para guardar'

    def crear_csv(self):
        connection=FuncionesSQL.create_connection("sdbMYTOLI.sqlite")
        select_item_query=" SELECT nombre FROM productos WHERE codigo=? "
        if self.ids.ventas_rv.data:
            csv_nombre="ventas_csv/"+self.ids.date_id.text+".csv"
            productos_csv=[]
            total=0

            for venta in self.productos_actuales:
                for item in venta:
                    item_found=next((producto for producto in productos_csv if producto["codigo"] == item[3]), None)
                    total+=item[2]*item[4]
                    if item_found:
                        item_found['cantidad']+=item[4]
                        item_found['precio_total']=item_found['precio']*item_found['cantidad']
                    else:
                        nombre=FuncionesSQL.execute_read_query(connection, select_item_query, (item[3],))[0][0]
                        productos_csv.append({'nombre': nombre, 'codigo': item[3], 'cantidad': item[4], 'precio': item[2], 'precio_total': item[2]*item[4]})
            fieldnames=['nombre', 'codigo', 'cantidad', 'precio', 'precio_total']
            bottom=[{'precio_total': total}]
            with open(csv_nombre, 'w', encoding='UTF8', newline='') as f:
                writer=csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(productos_csv)
                writer.writerows(bottom)

            self.ids.notificacion.text= 'CSV creada y guardada'
        else:
            self.ids.notificacion.text= 'No hay datos para guardar'

    def mas_info(self):
        indice=self.ids.ventas_rv.dato_seleccionado()
        if indice>=0:
            venta=self.productos_actuales[indice]
            p=InfoVentaPopup(venta)
            p.mostrar()

    def cargar_venta(self, choice='Default'):
        connection = FuncionesSQL.create_connection("sdbMYTOLI.sqlite")
        valid_imput=True
        final_sum=0
        f_inicio=datetime.strptime('01/01/00', '%d/%m/%y')
        f_fin=datetime.strptime('01/01/2099', '%d/%m/%Y')

        _ventas=[]
        _total_productos=[]

        select_ventas_query = """ SELECT * FROM ventas WHERE fecha BETWEEN ? AND ? """
        select_productos_query = """ SELECT * FROM ventas_detalle WHERE id_venta=? """


        self.ids.ventas_rv.data=[]
        if choice == 'Default':
            f_inicio=datetime.today().date()
            f_fin=f_inicio+timedelta(days=1)
            self.ids.date_id.text=str(f_inicio.strftime("%d-%m-%y"))
        elif choice=='Date':
            date=self.ids.single_date.text
            try:
                f_elegida=datetime.strptime(date, '%d/%m/%y')
            except:
                valid_imput=False
            if valid_imput:
                f_inicio=f_elegida
                f_fin=f_elegida+timedelta(days=1)
                self.ids.date_id.text=f_elegida.strftime('%d-%m-%y')
        else:
            if self.ids.initial_date.text:
                initial_date=self.ids.initial_date.text
                try:
                    f_inicio=datetime.strptime(initial_date, '%d/%m/%y')
                except:
                    valid_imput=False

            if self.ids.last_date.text:
                last_date=self.ids.last_date.text
                try:
                    f_fin=datetime.strptime(last_date, '%d/%m/%y')
                except:
                    valid_imput=False

            if valid_imput:
                self.ids.date_id.text=f_inicio.strftime('%d-%m-%y')+" al "+f_fin.strftime('%d-%m-%y')

        if valid_imput:
            inicio_fin=(f_inicio, f_fin)
            ventas_sql = FuncionesSQL.execute_read_query(connection, select_ventas_query, inicio_fin,)
            if ventas_sql:
                for venta in ventas_sql:
                    final_sum+=venta[1]
                    ventas_detalle_sql=FuncionesSQL.execute_read_query(connection, select_productos_query, (venta[0], ))
                    _total_productos.append(ventas_detalle_sql)
                    count=0
                    for producto in ventas_detalle_sql:
                        count+=producto[4]
                    _ventas.append({"username": venta[3], "productos": count, "total": venta[1], "fecha": datetime.strptime(venta[2], '%Y-%m-%d %H:%M:%S.%f')})
                self.ids.ventas_rv.agregar_datos(_ventas)
                self.productos_actuales=_total_productos
        self.ids.final_sum.text="$ " + "{:,}".format(int(final_sum)).replace(",", ".")
        self.ids.initial_date.text=''
        self.ids.last_date.text=''
        self.ids.single_date.text=''
        self.ids.notificacion.text= 'Datos de la Venta'


class OpcionDropDown(DropDown):
	def __init__(self, cambiar_callback, **kwargs):
		self._succ_cb = cambiar_callback
		super(OpcionDropDown, self).__init__(**kwargs)

	def vista(self, vista):
		if callable(self._succ_cb):
			self._succ_cb(True, vista)

class UsuarioVentana(BoxLayout):
    def __init__(self,**kwargs):
        super().__init__(**kwargs)
        self.vista_actual='Productos'
        self.vista_manager= self.ids.vista_manager
        self.dropdown = OpcionDropDown(self.cambiarVista)
        self.ids.cambiar_vista.bind(on_release=self.dropdown.open)

    def cambiarVista(self, cambio=False, vista=None):
        if cambio:
             self.vista_actual=vista
             self.vista_manager.current=self.vista_actual
             self.dropdown.dismiss()
    
    def inicio(self):
        self.parent.parent.current='scrn_inicio'

    def ventas(self):
        self.parent.parent.current='scrn_ventas'

    def actualizar_productos(self, productos):
        self.ids.vista_productos.actualizar_productos(productos)

class UsuarioApp(App):
    def build(self):
        return UsuarioVentana()
    
if __name__=="__main__":
    UsuarioApp().run()