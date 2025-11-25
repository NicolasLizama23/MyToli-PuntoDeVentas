from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.recycleview import RecycleView
from kivy.uix.recycleview.views import RecycleDataViewBehavior
from kivy.properties import BooleanProperty
from kivy.uix.recycleboxlayout import RecycleBoxLayout
from kivy.uix.behaviors import FocusBehavior
from kivy.uix.recycleview.layout import LayoutSelectionBehavior
from kivy.uix.popup import Popup
from kivy.clock import Clock
from kivy.lang import Builder
from fpdf import FPDF
import win32print
import win32api
from escpos.printer import Usb
from escpos.image import Image
from PIL import Image as PILImage


Builder.load_file('interfaz/ventas.kv')

from datetime import datetime, timedelta
from sql import FuncionesSQL

inventario=[
	{'codigo': '111', 'nombre': 'leche 1L', 'precio': 20, 'cantidad': 20},
	{'codigo': '222', 'nombre': 'cereal 500g', 'precio': 50, 'cantidad': 15}, 
	{'codigo': '333', 'nombre': 'yogurt 1L', 'precio': 25, 'cantidad': 10},
	{'codigo': '444', 'nombre': 'helado 2L', 'precio': 80, 'cantidad': 20},
	{'codigo': '555', 'nombre': 'alimento para perro 20kg', 'precio': 750.0, 'cantidad': 5},
	{'codigo': '666', 'nombre': 'shampoo', 'precio': 100, 'cantidad': 25},
	{'codigo': '777', 'nombre': 'papel higiénico 4 rollos', 'precio': 35.5, 'cantidad': 30},
	{'codigo': '888', 'nombre': 'jabón para trastes', 'precio': 65, 'cantidad': 5},
	{'codigo': '999', 'nombre': 'refresco 600ml', 'precio': 15, 'cantidad': 10}
]

#RECICLE VIEW 

class SelectableRecycleBoxLayout(FocusBehavior, LayoutSelectionBehavior,
                                 RecycleBoxLayout):
    ''' Adds selection and focus behaviour to the view. '''
    touch_deselect_last = BooleanProperty(True)


class SelectableBoxLayout(RecycleDataViewBehavior, BoxLayout):
    ''' Add selection support to the Label '''
    index = None
    selected = BooleanProperty(False)
    selectable = BooleanProperty(True)

    def refresh_view_attrs(self, rv, index, data):
            self.index = index
            self.ids['_hashtag'].text = str(1+index)
            self.ids['_articulo'].text = data['nombre'].capitalize()
            self.ids['_cantidad'].text = str(data['cantidad_carrito'])
            self.ids['_precio_por_articulo'].text = "{:,}".format(int(data['precio'])).replace(",", ".")
            self.ids['_precio'].text = "{:,}".format(int(data['precio_total'])).replace(",", ".")
            return super(SelectableBoxLayout, self).refresh_view_attrs(
                rv, index, data)

    def on_touch_down(self, touch):
        ''' Add selection on touch down '''
        if super(SelectableBoxLayout, self).on_touch_down(touch):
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

class SelectableBoxLayoutPopup(RecycleDataViewBehavior, BoxLayout):
    ''' Add selection support to the Label '''
    index = None
    selected = BooleanProperty(False)
    selectable = BooleanProperty(True)

    def refresh_view_attrs(self, rv, index, data):
        self.index = index
        self.ids['_codigo'].text = data['codigo']
        self.ids['_articulo'].text = data['nombre'].capitalize()
        self.ids['_cantidad'].text = str(data['cantidad'])
        self.ids['_precio'].text = str("{:.0f}".format(data['precio']))
        return super(SelectableBoxLayoutPopup, self).refresh_view_attrs(rv, index, data)

    def on_touch_down(self, touch):
        ''' Add selection on touch down '''
        if super(SelectableBoxLayoutPopup, self).on_touch_down(touch):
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

class RV(RecycleView):
    def __init__(self, **kwargs):
        super(RV, self).__init__(**kwargs)
        self.data = []
        self.modificarProducto=None

    def agregar_articulo(self, articulo): 
        articulo['seleccionado']=False
        indice=-1
        if self.data:
            for i in range(len(self.data)):
                if articulo['codigo']==self.data[i]['codigo']:
                    indice=i
            if indice >=0:
                self.data[indice]['cantidad_carrito']+=1
                self.data[indice]['precio_total']=self.data[indice]['precio']*self.data[indice]['cantidad_carrito']
                self.refresh_from_data()
            else:
                self.data.append(articulo)
        else:
            self.data.append(articulo)

    def articulo_seleccionado(self):
        indice=-1
        for i in range(len(self.data)):
            if self.data[i]['seleccionado']:
                indice=i
                break
        return indice
    
    def eliminarArticulo(self):
        indice=self.articulo_seleccionado()
        precio=0
        if indice >= 0:
            self._layout_manager.deselect_node(self._layout_manager._last_selected_node)
            precio=self.data[indice]['precio_total']
            self.data.pop(indice)
            self.refresh_from_data()
        return precio
    
    def modificarArticulo(self):
        indice=self.articulo_seleccionado()
        if indice>=0:
            popup=CambiarCantidadPopup(self.data[indice], self.actualizarArticulo)
            popup.open()

    def actualizarArticulo(self, valor):
        indice=self.articulo_seleccionado()
        if indice>=0:
            if valor==0:
                self.data.pop(indice)
                self._layout_manager.deselect_node(self._layout_manager._last_selected_node)
            else:
                self.data[indice]['cantidad_carrito']=valor
                self.data[indice]['precio_total']=self.data[indice]['precio']*valor
            self.refresh_from_data()
            nuevoTotal = 0
            for data in self.data:
                nuevoTotal+=data['precio_total']  
            self.modificarProducto(False, nuevoTotal)  

class ProductoPorNombrePopup(Popup):
    def __init__(self, input_nombre, agregar_producto_callback, **kwargs):
        super(ProductoPorNombrePopup, self).__init__(**kwargs)
        self.input_nombre=input_nombre
        self.agregar_producto=agregar_producto_callback

    def mostrar_articulos(self):
        connection = FuncionesSQL.create_connection("sdbMYTOLI.sqlite")
        inventario_SQL=FuncionesSQL.execute_read_query(connection, "SELECT * FROM productos")
        self.open()
        for nombre in inventario_SQL:
            if nombre[1].lower().find(self.input_nombre)>=0:
                producto={'codigo': nombre[0], 'nombre': nombre[1], 'precio': nombre[2], 'cantidad': nombre[3]}
                self.ids.rvs.agregar_articulo(producto)

    def seleccionar_articulo(self):
        indice=self.ids.rvs.articulo_seleccionado()
        if indice>=0:
            _articulo=self.ids.rvs.data[indice]
            articulo={}
            articulo['codigo']=_articulo['codigo']
            articulo['nombre']=_articulo['nombre']
            articulo['precio']=_articulo['precio']
            articulo['cantidad_carrito']=1
            articulo['cantidad_inventario']=_articulo['cantidad']
            articulo['precio_total']=_articulo['precio']
            if callable(self.agregar_producto):
                self.agregar_producto(articulo)
            self.dismiss()

class CambiarCantidadPopup(Popup):
    def __init__(self, data, actualizarArticulo_callback, **kwargs):
        super(CambiarCantidadPopup, self).__init__(**kwargs)
        self.data=data
        self.actualizarArticulo = actualizarArticulo_callback
        self.ids.info_nueva_cant_1.text = "Producto: " + self.data['nombre'].capitalize()
        self.ids.info_nueva_cant_2.text = "Cantidad: " + str(self.data['cantidad_carrito'])

    def validarInput(self, texto_input):
        try:
            nueva_cantidad=int(texto_input)
            self.ids.notificacion_no_valido.text=''
            self.actualizarArticulo(nueva_cantidad)
            self.dismiss()
        except:
            self.ids.notificacion_no_valido.text='Cantidad no valida, solo numeros'

class PagarPopup(Popup):
    def __init__(self, total, pagado_callback, **kwargs):
        super(PagarPopup, self).__init__(**kwargs)
        self.total=total
        self.pagado=pagado_callback
        self.ids.total.text= '$'+"{:,}".format(int(self.total)).replace(",", ".")
        self.ids.boton_pagar.bind(on_release=self.dismiss)

    def mostrarCambio(self):
        recibido=self.ids.recibido.text
        try:
            cambio=int(recibido)-int(self.total)
            if cambio >= 0:
                self.ids.cambio.text= "$"+"{:,}".format(int(cambio)).replace(",", ".")
                self.ids.boton_pagar.disabled=False
            else:
                self.ids.cambio.text="El pago es menor a la cantidad a Pagar"
        except:
            self.ids.cambio.text="Pago no valido..."

    def confirmar_pago(self, *args):
        try:
            if self.metodo_pago_sel == "efectivo":
                recibido = self.ids.recibido.text
                cambio = self.ids.cambio.text
            else:
                recibido = self.total
                cambio = 0
            self.pagado(recibido, cambio, self.metodo_pago_sel)  # Pasa los valores al callback
            self.dismiss()
        except ValueError:
            self.ids.cambio.text = "Error al procesar el pago"
            
    
    def metodo_pago(self, metodo):
        """
        Activa o muestra los BoxLayout correspondientes según el método de pago seleccionado.
        Se espera que 'metodo' sea un string: 'efectivo', 'debito', 'credito', 'amipass', 'pluxee' o 'junaeb'.
        """
        # Si se selecciona 'efectivo', mostramos y habilitamos los campos de efectivo.
        self.metodo_pago_sel = metodo
        if metodo == "efectivo":
            self.ids.box_efectivo_uno.opacity = 1
            self.ids.box_efectivo_uno.disabled = False
            self.ids.box_efectivo_dos.opacity = 1
            self.ids.box_efectivo_dos.disabled = False
        else:
            # Para otros métodos, ocultamos y deshabilitamos los campos de efectivo.
            self.ids.box_efectivo_uno.opacity = 0
            self.ids.box_efectivo_uno.disabled = True
            self.ids.box_efectivo_dos.opacity = 0
            self.ids.box_efectivo_dos.disabled = True

        # Si es que quieres habilitar el botón de pagar para todos los métodos (o aplicar lógica diferente),
        # puedes modificar la siguiente línea:
        self.ids.boton_pagar.disabled = False

    def pagoDebito(self, debito):
        self.ids.boton_debito = debito
    def pagoCredito(self, credito):
        self.ids.boton_credito = credito
    def pagoPluxee(self, pluxee):
        self.ids.boton_pluxee = pluxee
    def pagoAmipass(self, amipass):
        self.ids.boton_amipass = amipass
    def pagoJunaeb(self, junaeb):
        self.ids.boton_junaeb = junaeb

class NuevaCompraPopup(Popup):
    def __init__(self, nuevaCompra_callback, **kwargs):
        super(NuevaCompraPopup, self).__init__(**kwargs)
        self.nuevaCompra=nuevaCompra_callback
        self.ids.aceptar.bind(on_release=self.dismiss)

class VentanaVentas(BoxLayout):
    datos_usuario=None
    def __init__(self,actualizar_productos_callback, **kwargs):
        super().__init__(**kwargs)
        self.total=0
        self.ids.rvs.modificarProducto=self.modificarProducto
        self.actualizar_productos=actualizar_productos_callback

        self.ahora=datetime.now()
        self.ids.fecha.text=self.ahora.strftime("%d/%m/%y")
        Clock.schedule_interval(self.actualizaHora, 1)
        self.ids.hora.text=self.ahora.strftime("%H:%M:%S")

    def eliminarProducto(self):
        menos_precio=self.ids.rvs.eliminarArticulo()
        self.total-=menos_precio
        self.ids.sub_total.text= '$'+"{:,}".format(int(self.total)).replace(",", ".")
        
    def modificarProducto(self, cambio=True, nuevoTotal=None):
        if cambio:
            self.ids.rvs.modificarArticulo()
        else:
            self.total=nuevoTotal
            self.ids.sub_total.text= '$'+"{:,}".format(int(self.total)).replace(",", ".")

    def actualizaHora(self, *args):
        self.ahora=self.ahora+timedelta(seconds=1)
        self.ids.hora.text=self.ahora.strftime("%H:%M:%S")

    def agregarCodigoProd(self, codigo):
        connection = FuncionesSQL.create_connection("sdbMYTOLI.sqlite")
        inventario_SQL=FuncionesSQL.execute_read_query(connection, "SELECT * FROM productos")
        for producto in inventario_SQL:
            if codigo==producto[0]:
                articulo={}
                articulo['codigo']=producto[0]
                articulo['nombre']=producto[1]
                articulo['precio']=producto[2]
                articulo['cantidad_carrito']=1
                articulo['cantidad_inventario']=producto[3]
                articulo['precio_total']=producto[2]
                self.agregar_producto(articulo)
                self.ids.buscar_codigo.text=''
                break

    def agregarNombreProd(self, nombre):
        self.ids.buscar_nombre.text=''
        popup=ProductoPorNombrePopup(nombre, self.agregar_producto)
        popup.mostrar_articulos()

    def agregar_producto(self, articulo):
        self.total+=articulo['precio']
        self.ids.sub_total.text= '$'+"{:,}".format(int(self.total)).replace(",", ".")
        self.ids.rvs.agregar_articulo(articulo)

    def pagar(self):
        if self.ids.rvs.data:
            popup=PagarPopup(self.total, self.pagado)
            popup.open()
        else:
            self.ids.notificacion_falla.text='No hay nada para pagar'

    def pagado(self, recibido, cambio, metodo):
        self.ids.notificacion_exito.text="El pago se realizo correctamente"
        self.ids.notificacion_falla.text=''
        self.ids.total.text='$'+"{:,}".format(int(self.total)).replace(",", ".")
        self.ids.buscar_codigo.disabled=True
        self.ids.buscar_nombre.disabled=True
        self.ids.pagar.disabled=True
        connection = FuncionesSQL.create_connection("sdbMYTOLI.sqlite")
        actualizar= """ UPDATE productos SET cantidad=? WHERE codigo=? """
        actualizar_admin=[]

        venta = """ INSERT INTO ventas (total, fecha, username) VALUES (?, ?, ?) """
        venta_tuple = (self.total, self.ahora, self.datos_usuario['username'])
        venta_id = FuncionesSQL.execute_query(connection, venta, venta_tuple)
        ventas_detalle= """ INSERT INTO ventas_detalle (id_venta, precio, producto, cantidad) VALUES (?, ?, ?, ?) """

        detalle_venta=[]
        for producto in self.ids.rvs.data:
            nueva_cantidad=0
            if producto['cantidad_inventario']-producto['cantidad_carrito']>0:
                nueva_cantidad = producto['cantidad_inventario']-producto['cantidad_carrito']
                productoTuple=(nueva_cantidad, producto['codigo'])
                ventas_detalle_tuple = (venta_id, producto['precio'], producto['codigo'], producto['cantidad_carrito'])
                actualizar_admin.append({'codigo': producto['codigo'],'cantidad': nueva_cantidad})
                detalle_venta.append({'codigo': producto['codigo'], 'nombre': producto['nombre'], 'cantidad': producto['cantidad_carrito'], 'precio': producto['precio']})
                FuncionesSQL.execute_query(connection, ventas_detalle, ventas_detalle_tuple)
                FuncionesSQL.execute_query(connection, actualizar, productoTuple)

        self.ultima_venta= {'id_venta': venta_id, 'fecha': self.ahora, 'total': self.total, 'detalle': detalle_venta, 'recibido': recibido, 'cambio': cambio, 'metodo_pago': metodo}
        self.actualizar_productos(actualizar_admin)

        recibo = self.generar_recibo(self.ultima_venta)
        print(type(recibo))  # Debería ser <class 'bytes'>
        self.imprimir_recibo(recibo)



    def generar_recibo(self, venta):
        """Genera el texto crudo del recibo."""

        # Comandos ESC/POS
        ESC = b'\x1b'
        TXT_ALIGN_CENTER = ESC + b'\x61\x01'  # Centrar texto
        TXT_ALIGN_LEFT = ESC + b'\x61\x00'   # Alinear texto a la izquierda
        TXT_BOLD_ON = ESC + b'\x45\x01'      # Negrita activada
        TXT_BOLD_OFF = ESC + b'\x45\x00'     # Negrita desactivada
        TXT_SIZE_NORMAL = ESC + b'\x21\x00'  # Tamaño normal
        TXT_SIZE_DOUBLE = b'\x1d!' + b'\x11'
        TXT_SIZE_3X = b'\x1d!' + b'\x22'
        TXT_FONT_A = ESC + b'\x4d\x00'       # Fuente A (normal)
        TXT_FONT_B = ESC + b'\x4d\x01'       # Fuente B (más pequeña)
        TXT_SET_CHARSET = ESC + b'\x74\x10'  # Latin-1 para ñ y acentos
        CUT_PAPER = b'\x1d\x56\x42\x00'  # Corte parcial

        ancho_linea = 38

        # Generar contenido del Recibo
        recibo = TXT_SET_CHARSET
        recibo += TXT_SIZE_DOUBLE + TXT_ALIGN_LEFT
        recibo += TXT_BOLD_ON
        recibo += b"COMIDA CASERA\n"
        recibo += b"MY TOLI\n"
        recibo += b"\n" * 1
        recibo += TXT_SIZE_NORMAL + TXT_BOLD_OFF
        recibo += b"RUT EMPRESA: 11.788.793-6\n"
        recibo += f"Fecha: {venta['fecha'].strftime('%d/%m/%Y %H:%M:%S')}\n".encode('utf-8')
        recibo += TXT_ALIGN_LEFT + b"=" * ancho_linea + b"\n" 


        recibo += TXT_BOLD_ON
        recibo += f"{'PRODUCTO':<18}{f'CANTIDAD':>6}{f'PRECIO':>10}\n".encode('latin-1')
        recibo += TXT_BOLD_OFF
        recibo += b"-" * ancho_linea + b"\n"

        # Detalle de los productos
        for item in venta['detalle']:
            nombre_producto = item['nombre'].capitalize()
            linea_producto = f"{nombre_producto[:18]:<18}{item['cantidad']:>6}  x   ${item['precio']:>6}\n"
            recibo += linea_producto.encode('latin-1')
        recibo += b"=" * ancho_linea + b"\n"

        recibo += TXT_BOLD_ON
        if venta['metodo_pago'] == "efectivo":
            total_linea = f"{'TOTAL:':<28}{f'${venta['total']}':>8}\n"
            recibido_linea = f"{'RECIBIDO:':<28}{f'${venta['recibido']}':>8}\n"
            cambio_linea = f"{'VUELTO A DAR:':<28}{f'${venta['cambio']}':>8}\n"
            recibo += total_linea.encode('latin-1')
            recibo += recibido_linea.encode('latin-1')
            recibo += cambio_linea.encode('latin-1')
        else:
            total_linea = f"{'TOTAL:':<28}{f'${venta['total']}':>8}\n"
            metodo_linea = f"{'PAGADO CON:':<28}{venta['metodo_pago'].upper():>8}\n"
            recibo += total_linea.encode('latin-1')
            recibo += metodo_linea.encode('latin-1')
        recibo += TXT_BOLD_OFF + b"\n"

        recibo += TXT_ALIGN_CENTER
        recibo += "Gracias por su compra\n".encode('latin-1')

        recibo += b"\n" * 3  # Espacio para el corte
        recibo += CUT_PAPER
        return recibo
        
    def imprimir_recibo(self, texto):
        """Envía el texto crudo a la impresora."""
        import win32print

        impresora = win32print.GetDefaultPrinter()
        print(f"Imprimiendo en: {impresora}")

        try:

            if isinstance(texto, str):
                texto = texto.encode('utf-8')

            # Abrir conexión con la impresora
            hprinter = win32print.OpenPrinter(impresora)
            hjob = win32print.StartDocPrinter(hprinter, 1, ("Recibo", None, "RAW"))
            win32print.StartPagePrinter(hprinter)
            win32print.WritePrinter(hprinter, texto)
            win32print.EndPagePrinter(hprinter)
            win32print.EndDocPrinter(hprinter)
            print("Recibo enviado correctamente.")
        except Exception as e:
            print(f"Error al imprimir: {e}")
        finally:
            win32print.ClosePrinter(hprinter)

    def nuevaCompra(self, desde_popup=False):
        if desde_popup:
            self.ids.rvs.data=[]
            self.total=0
            self.ids.sub_total.text= '0'            
            self.ids.total.text= '0'
            self.ids.notificacion_exito.text=""
            self.ids.notificacion_falla.text=''
            self.ids.buscar_codigo.disabled=False
            self.ids.buscar_nombre.disabled=False
            self.ids.rvs.refresh_from_data()
            self.ids.pagar.disabled=False

        elif len(self.ids.rvs.data):
            popup=NuevaCompraPopup(self.nuevaCompra)
            popup.open()

    def usuario(self):
        self.parent.parent.current='scrn_usuario'

    def salir(self):
        if self.ids.rvs.data:
            self.ids.notificacion_falla.text='Terminar la venta en curso antes'
        else:
            self.parent.parent.current='scrn_inicio'

    def usuarioIniciado(self, usuario):
        self.ids.bienvenido_label.text='Bienvenido '+ usuario['nombre'].title()
        self.datos_usuario=usuario
        if usuario['tipo']=='Trabajador':
            self.ids.admin_boton.disabled=True
            self.ids.admin_boton.text=''
            self.ids.admin_boton.opacity=0
        else:
            self.ids.admin_boton.disabled=False
            self.ids.admin_boton.text='Admin'
            self.ids.admin_boton.opacity=1

class VentasApp(App):
    def build(self):
        return VentanaVentas()
        
if __name__=='__main__':
    VentasApp().run()