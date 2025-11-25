from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.lang import Builder
from sql import FuncionesSQL
from kivy.clock import Clock


Builder.load_file('interfaz_inicial/inicio.kv')

class InicioVentana(BoxLayout):
    def __init__(self, usuarioIniciado_callback, **kwargs):
        super().__init__(**kwargs)
        self.usuarioIniciado = usuarioIniciado_callback

    def verificarUsuario(self, username, password):
        connection = FuncionesSQL.create_connection("sdbMYTOLI.sqlite")
        users=FuncionesSQL.execute_read_query(connection, "SELECT * FROM usuarios")
        if username == '' or password =='':
            self.ids.inicio_notificacion.text='Falta ingresar el nombre de usuario y/o contraseña'
        else:
            usuario={}
            if users:
                for user in users:
                    if user[0]==username:
                        usuario['nombre']=user[1]
                        usuario['username']=user[0]
                        usuario['password']=user[2]
                        usuario['tipo']=user[3]
                        break
            if usuario:
                if usuario['password']==password:
                    self.ids.username.text=''
                    self.ids.password.text=''
                    self.ids.inicio_notificacion.text=''
                    if usuario['tipo']=='Trabajador':
                        self.parent.parent.current='scrn_ventas'
                    else:
                        self.parent.parent.current='scrn_usuario'
                    self.usuarioIniciado(usuario)
                else:
                    self.ids.inicio_notificacion.text='Usuario o contraseña incorrecta'
            else:
                    self.ids.inicio_notificacion.text='Usuario o contraseña incorrecta'

class InicioApp(App):
    def build(self):
        return InicioVentana()
    
if __name__=="__main__":
    InicioApp().run()