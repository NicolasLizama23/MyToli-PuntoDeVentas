from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from sql import FuncionesSQL
from kivy.core.window import Window

from interfaz_inicial.inicio import InicioVentana
from interfaz_usuario.usuario import UsuarioVentana
from interfaz.ventasApp import VentanaVentas

#Window.maximize()
Window.size=(1366,768)

class MainVentana(BoxLayout):
    FuncionesSQL.create_tables()
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.usuario_widget=UsuarioVentana()
        self.ventas_widget=VentanaVentas(self.usuario_widget.actualizar_productos)
        self.inicio_widget=InicioVentana(self.ventas_widget.usuarioIniciado)
        self.ids.scrn_inicio.add_widget(self.inicio_widget)
        self.ids.scrn_ventas.add_widget(self.ventas_widget)
        self.ids.scrn_usuario.add_widget(self.usuario_widget)

class MainApp(App):
    def build(self):
        return MainVentana()
    
if __name__=="__main__":
    MainApp().run()