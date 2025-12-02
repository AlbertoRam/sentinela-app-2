import os
# Configuración para evitar logs basura
os.environ["KIVY_NO_CONSOLELOG"] = "1"

import re
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput
from kivy.uix.screenmanager import ScreenManager, Screen, SlideTransition
from kivy.core.window import Window
from kivy.utils import get_color_from_hex, platform
from kivy.graphics import Color, Rectangle

# Si estás en PC, el mapa puede requerir instalación extra. 
# En Android se maneja con Buildozer.
try:
    from kivy_garden.mapview import MapView, MapMarker
    MAPA_DISPONIBLE = True
except:
    MAPA_DISPONIBLE = False

# --- CONFIGURACIÓN DE COLORES (V21.2 STYLE) ---
Window.clearcolor = get_color_from_hex('#121212') # Fondo Negro Suave
C_TOPBAR = get_color_from_hex('#2c3e50')          # Azul Oscuro Header
C_SIDEBAR = get_color_from_hex('#212121')         # Gris Oscuro
C_CARD = get_color_from_hex('#1e1e1e')            # Tarjetas
C_ACCENT = get_color_from_hex('#00695c')          # Teal (Botones Acción)
C_TEXT = get_color_from_hex('#ffffff')            # Texto Blanco
C_WARNING = get_color_from_hex('#f39c12')         # Amarillo Riesgo

# --- MOTOR PROLOG ---
class PrologEngine:
    def __init__(self, archivo_nombre):
        self.knowledge_base = {}
        self.cargar_archivo(archivo_nombre)

    def cargar_archivo(self, archivo):
        if not os.path.exists(archivo):
            self.knowledge_base["error"] = "⚠️ Archivo pap.pl no encontrado"
            return
        try:
            with open(archivo, 'r', encoding='utf-8') as f:
                self.parse_data(f.read())
        except Exception as e:
            self.knowledge_base["error"] = f"Error: {e}"

    def parse_data(self, data):
        pattern = re.compile(r"accion\((.*?),\s*'(.*?)'\)\.")
        for match in pattern.finditer(data):
            self.knowledge_base[match.group(1).strip()] = match.group(2).strip()

    def consultar(self, clave):
        return self.knowledge_base.get(clave, "Protocolo estándar de seguridad.")

motor_pap = PrologEngine("pap.pl")

# --- COMPONENTES UI PERSONALIZADOS ---

class TopBar(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.size_hint_y = 0.08
        self.padding = [15, 0]
        self.spacing = 10
        
        with self.canvas.before:
            Color(rgba=C_TOPBAR)
            self.rect = Rectangle(size=self.size, pos=self.pos)
            self.bind(size=self._update_rect, pos=self._update_rect)

        # Botón Hamburguesa (Simulado)
        btn_menu = Button(text="☰", font_size='24sp', size_hint_x=None, width=50, background_color=(0,0,0,0), color=C_TEXT)
        self.add_widget(btn_menu)
        
        # Título
        self.add_widget(Label(text="GESTIÓN DE EMERGENCIAS", font_size='16sp', bold=True, halign='left', valign='middle', color=C_TEXT))
        
        # Usuario
        self.add_widget(Label(text="👤 Cuenta", font_size='14sp', size_hint_x=None, width=80, color=C_TEXT))

    def _update_rect(self, instance, value):
        self.rect.pos = instance.pos
        self.rect.size = instance.size

class MenuButton(Button):
    """Botón grande del Dashboard"""
    def __init__(self, icon, text, color_icon=C_TEXT, **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ''
        self.background_color = C_CARD
        self.markup = True
        # Formato con icono grande y color específico
        hex_col = self.to_hex(color_icon)
        self.text = f"[size=40sp][color={hex_col}]{icon}[/color][/size]\n\n[b]{text}[/b]"
        self.halign = 'center'
        self.valign = 'middle'
        self.color = C_TEXT

    def to_hex(self, color_list):
        # Convierte formato Kivy (r,g,b,a) a Hex para markup
        r, g, b, a = color_list
        return f"#{int(r*255):02x}{int(g*255):02x}{int(b*255):02x}"

class ActionButton(Button):
    """Botón de lista secundaria"""
    def __init__(self, text, **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ''
        self.background_color = C_SIDEBAR
        self.size_hint_y = None
        self.height = 60
        self.text = text
        self.halign = 'left'
        self.padding_x = 20

# --- PANTALLAS ---

class DashboardScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation='vertical')
        layout.add_widget(TopBar())

        # Contenido
        content = BoxLayout(orientation='vertical', padding=20, spacing=20)
        content.add_widget(Label(text="Panel General", font_size='22sp', size_hint_y=0.1, color=C_TEXT, bold=True))

        # Grid de 3 Categorías (Nivel 1)
        grid = GridLayout(cols=1, spacing=20, size_hint_y=0.8)

        # 1. Atención Médica (Verde)
        btn_med = MenuButton("🏥", "Atención Médica", get_color_from_hex('#2ecc71'))
        btn_med.bind(on_press=lambda x: self.ir_categoria("cat_med"))
        grid.add_widget(btn_med)

        # 2. Gestión de Riesgos (Amarillo/Naranja)
        btn_risk = MenuButton("⚠️", "Gestión de Riesgos", get_color_from_hex('#f39c12'))
        btn_risk.bind(on_press=lambda x: self.ir_categoria("cat_risk"))
        grid.add_widget(btn_risk)

        # 3. Logística (Morado)
        btn_log = MenuButton("📦", "Logística", get_color_from_hex('#9b59b6'))
        btn_log.bind(on_press=lambda x: self.ir_categoria("cat_log"))
        grid.add_widget(btn_log)

        content.add_widget(grid)
        layout.add_widget(content)

        # Footer Mapa y SOS
        footer = BoxLayout(size_hint_y=0.15, spacing=10, padding=[20, 10])
        btn_map = Button(text="🧭 MAPA", background_normal='', background_color=C_ACCENT)
        btn_map.bind(on_press=lambda x: self.manager.current_set('map_screen'))
        
        btn_sos = Button(text="🆘 911", background_normal='', background_color=(0.8,0,0,1))
        btn_sos.bind(on_press=self.llamar_sos)

        footer.add_widget(btn_map)
        footer.add_widget(btn_sos)
        layout.add_widget(footer)

        self.add_widget(layout)

    def ir_categoria(self, cat_id):
        self.manager.get_screen('category_screen').cargar_categoria(cat_id)
        self.manager.transition = SlideTransition(direction='left')
        self.manager.current = 'category_screen'
    
    def manager_set(self, name): # Helper for lambda binding
        self.manager.current = name

    def llamar_sos(self, instance):
        # Código real para llamar en Android
        try:
            from plyer import call
            call.makecall(tel='911')
        except:
            print("Simulando llamada al 911 (Solo funciona en Android)")

class CategoryScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.layout = BoxLayout(orientation='vertical')
        self.add_widget(self.layout)
        
        # Datos
        self.data = {
            "cat_med": ["Primeros Auxilios", "Soporte Vital", "RCP", "Hemorragias", "Heridas", "Huesos", "Envenenamientos"],
            "cat_risk": ["Tipos de Desastres", "Planificación", "Sistema SCI", "Trauma"],
            "cat_log": ["Apoyo Psicológico (PAP)", "Comunicaciones"]
        }

    def cargar_categoria(self, cat_id):
        self.layout.clear_widgets()
        
        # Header
        header = BoxLayout(size_hint_y=0.1, padding=10)
        btn_back = Button(text="⬅ Volver", size_hint_x=0.3, background_normal='', background_color=(0,0,0,0))
        btn_back.bind(on_press=self.volver)
        
        title_map = {"cat_med": "Atención Médica", "cat_risk": "Riesgos", "cat_log": "Logística"}
        lbl_title = Label(text=title_map.get(cat_id, ""), font_size='20sp', bold=True, color=C_TEXT)
        
        header.add_widget(btn_back)
        header.add_widget(lbl_title)
        self.layout.add_widget(header)

        # Lista Scrollable
        scroll = ScrollView()
        list_layout = GridLayout(cols=1, spacing=5, size_hint_y=None)
        list_layout.bind(minimum_height=list_layout.setter('height'))

        for item in self.data.get(cat_id, []):
            btn = ActionButton(text=f"•  {item}")
            if "Psicológico" in item:
                btn.bind(on_press=self.ir_pap)
                # Icono especial para diferenciarlo
                btn.text = f"🧠  {item}"
            elif "Desastres" in item:
                 btn.text = f"☢️  {item}"
            
            list_layout.add_widget(btn)

        scroll.add_widget(list_layout)
        self.layout.add_widget(scroll)

    def volver(self, instance):
        self.manager.transition = SlideTransition(direction='right')
        self.manager.current = 'dashboard'

    def ir_pap(self, instance):
        self.manager.transition = SlideTransition(direction='left')
        self.manager.current = 'pap_screen'

class PapScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation='vertical', padding=20, spacing=10)

        # Header Volver
        h = BoxLayout(size_hint_y=0.08)
        b = Button(text="⬅ Volver", size_hint_x=0.3, background_color=(0,0,0,0))
        b.bind(on_press=self.volver)
        h.add_widget(b)
        h.add_widget(Label())
        layout.add_widget(h)

        layout.add_widget(Label(text="Evaluación de Ayuda Psicológica", font_size='20sp', bold=True, size_hint_y=0.1, color=get_color_from_hex('#4fc3f7')))

        # Campos (Diseño minimalista plano)
        self.sintoma = self.make_spinner("Síntoma observado...", ["Llanto descontrolado", "Silencio absoluto", "Temblores", "Hiperventilación", "Agresividad verbal", "Miedo"])
        layout.add_widget(self.sintoma)
        
        self.edad = self.make_spinner("Grupo de Edad...", ["Niño", "Adolescente", "Adulto", "Anciano"])
        layout.add_widget(self.edad)

        self.intensidad = self.make_spinner("Intensidad...", ["Leve", "Moderada", "Severa"])
        layout.add_widget(self.intensidad)

        self.lugar = self.make_spinner("Lugar...", ["Albergue", "Zona del Desastre", "Hospital", "Vía Pública"])
        layout.add_widget(self.lugar)

        layout.add_widget(Label(size_hint_y=0.05)) # Espacio

        # Botón Acción (Teal)
        btn_gen = Button(text="GENERAR PROTOCOLO", size_hint_y=0.12, background_normal='', background_color=C_ACCENT, bold=True)
        btn_gen.bind(on_press=self.calcular)
        layout.add_widget(btn_gen)

        # Resultado
        self.res = TextInput(text="El protocolo aparecerá aquí...", readonly=True, background_color=C_CARD, foreground_color=C_TEXT, size_hint_y=0.35)
        layout.add_widget(self.res)

        self.add_widget(layout)

    def make_spinner(self, txt, vals):
        return Spinner(text=txt, values=vals, size_hint_y=None, height='50dp', background_normal='', background_color=get_color_from_hex('#424242'))

    def volver(self, i): self.manager.current = 'category_screen'

    def calcular(self, i):
        # Lógica simplificada de conexión
        s = self.sintoma.text
        e = self.edad.text
        
        clave = "contencion_86_miedo_futuro" # Default
        if e == "Niño": clave = "seguridad_07_victima_menor"
        elif e == "Anciano": clave = "seguridad_18_victima_anciana"
        elif "Llanto" in s: clave = "contencion_52_llanto_sin_calma"
        elif "Agresividad" in s: clave = "seguridad_10_agresion_verbal_inicial"
        elif "Temblor" in s: clave = "contencion_54_temblor_extremo"
        
        res = motor_pap.consultar(clave)
        self.res.text = f"PROTOCOLO: {clave}\n\nACCIÓN:\n{res}"

class MapScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation='vertical')
        
        # Header
        h = BoxLayout(size_hint_y=0.1, padding=10)
        b = Button(text="⬅ Inicio", size_hint_x=0.3, background_color=(0,0,0,0))
        b.bind(on_press=lambda x: setattr(self.manager, 'current', 'dashboard'))
        h.add_widget(b)
        h.add_widget(Label(text="Mapa Táctico", font_size='18sp', bold=True))
        layout.add_widget(h)

        # Mapa
        if MAPA_DISPONIBLE:
            self.mapa = MapView(zoom=15, lat=19.43, lon=-99.13)
            layout.add_widget(self.mapa)
        else:
            layout.add_widget(Label(text="Mapa no disponible en entorno de prueba"))

        # Botón GPS
        btn_gps = Button(text="📍 Mi Ubicación", size_hint_y=0.1, background_normal='', background_color=C_ACCENT)
        btn_gps.bind(on_press=self.ubicar)
        layout.add_widget(btn_gps)

        self.add_widget(layout)

    def ubicar(self, i):
        # Lógica GPS Android
        try:
            from plyer import gps
            # Configurar GPS nativo aquí
            print("Buscando señal GPS...")
        except:
            pass

# --- APP ---
class GestionEmergenciasApp(App):
    def build(self):
        sm = ScreenManager()
        sm.add_widget(DashboardScreen(name='dashboard'))
        sm.add_widget(CategoryScreen(name='category_screen'))
        sm.add_widget(PapScreen(name='pap_screen'))
        sm.add_widget(MapScreen(name='map_screen'))
        return sm

if __name__ == '__main__':
    GestionEmergenciasApp().run()