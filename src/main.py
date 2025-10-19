from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.lang import Builder
from services.neon_integration import get_client, upsert_client, list_attachments, save_attachment, get_attachment_data
from services.notifications import schedule_notifications
from services.media import pick_image_or_file, take_photo_and_bytes
from services.ui_toast import toast_ok
from auth.auth import login as auth_login

Builder.load_file('ui/main.kv')

class Root(ScreenManager):
    pass

class MainApp(App):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.session = {"username": None, "can_edit": False}
        self.login_message = ""
        self.current_has_images = False

    @property
    def can_edit(self) -> bool:
        return bool(self.session.get("can_edit"))

    def build(self):
        self.title = "Recordatorio"
        sm = Root()
        sm.add_widget(Screen(name="login"))
        sm.add_widget(Screen(name="main"))
        sm.current = "login"
        return sm

    def do_login(self, user, password):
        auth = auth_login(user.strip(), password.strip())
        if not auth:
            self.login_message = "Usuario/contraseña inválidos"
            return
        self.session.update(auth)
        self.login_message = "OK"
        self.root.current = "main"
        schedule_notifications()

    def search_phone(self, phone: str):
        phone = phone.strip()
        if not phone:
            return
        row = get_client(phone)
        ids = self.root.get_screen("main").ids
        ids.ti_phone.text = phone
        if row:
            ids.ti_name.text = row.get("name") or ""
            ids.ti_addr.text = row.get("address") or ""
            ids.ti_loc.text  = row.get("location") or ""
            ids.ti_equ.text  = row.get("equipment") or ""
            ids.ti_exec.text = row.get("exec_at").strftime("%Y-%m-%d %H:%M") if row.get("exec_at") else ""
            self.current_has_images = bool(row.get("has_images"))
            ids.lbl_img.text = "Sí" if self.current_has_images else "No"
        else:
            ids.ti_name.text = ""; ids.ti_addr.text = ""; ids.ti_loc.text = ""
            ids.ti_equ.text  = ""; ids.ti_exec.text = ""
            self.current_has_images = False
            ids.lbl_img.text = "No"

    def save_client(self):
        if not self.can_edit: return
        ids = self.root.get_screen("main").ids
        payload = {
            "phone": ids.ti_phone.text.strip(),
            "name": ids.ti_name.text.strip(),
            "address": ids.ti_addr.text.strip(),
            "location": ids.ti_loc.text.strip(),
            "equipment": ids.ti_equ.text.strip(),
            "exec_at": ids.ti_exec.text.strip() or None,
            "has_images": self.current_has_images,
        }
        if not payload["phone"]:
            self.login_message = "Falta teléfono"
            return
        upsert_client(payload)
        toast_ok("Guardado correctamente")

    def take_photo(self):
        if not self.can_edit: return
        ids = self.root.get_screen("main").ids
        phone = ids.ti_phone.text.strip()
        if not phone: return
        blob, filename, mime_type = take_photo_and_bytes()
        if blob:
            save_attachment(phone, filename, mime_type, blob)
            self.current_has_images = True
            ids.lbl_img.text = "Sí"
            toast_ok("Imagen cargada")

    def upload_file(self):
        if not self.can_edit: return
        ids = self.root.get_screen("main").ids
        phone = ids.ti_phone.text.strip()
        if not phone: return
        blob, filename, mime_type = pick_image_or_file()
        if blob:
            save_attachment(phone, filename, mime_type, blob)
            self.current_has_images = True
            ids.lbl_img.text = "Sí"
            toast_ok("Archivo subido")

    def download_selected(self):
        ids = self.root.get_screen("main").ids
        phone = ids.ti_phone.text.strip()
        atts = list_attachments(phone)
        if not atts:
            toast_ok("Sin adjuntos")
            return
        att_id, filename, mime = atts[0]
        data = get_attachment_data(att_id)
        if not data:
            toast_ok("No se pudo descargar")
            return
        toast_ok(f"Descargado: {filename}")

if __name__ == "__main__":
    MainApp().run()
