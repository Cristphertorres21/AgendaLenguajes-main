import flet as ft
import mysql.connector
from datetime import date
from models import Ticket

def connect_db():
    try:
        return mysql.connector.connect(host="localhost", user="root", password="", database="gestor_tickets")
    except mysql.connector.Error:
        return None

def add_task_screen(page: ft.Page) -> ft.View:
    user_id = page.user_data.get("user_id")
    hoy = date.today().isoformat()

    txt_asunto = ft.TextField(label="Asunto del ticket", max_length=Ticket.MAX_TITULO, border_color=ft.Colors.GREY_400)
    txt_descripcion = ft.TextField(label="Descripción detallada", multiline=True, max_length=Ticket.MAX_DESC, border_color=ft.Colors.GREY_400)
    dd_tipo = ft.Dropdown(label="Tipo", options=[ft.dropdown.Option("Problema"), ft.dropdown.Option("Incidencia")], width=400)
    dd_prioridad = ft.Dropdown(label="Prioridad", options=[ft.dropdown.Option("Alta"), ft.dropdown.Option("Media")], width=400)
    lbl_mensaje = ft.Text(size=16, weight=ft.FontWeight.BOLD)

    def crear_ticket(e):
        lbl_mensaje.value = ""
        page.update()

        try:
            nuevo_ticket = Ticket(
                txt_asunto.value,
                txt_descripcion.value,
                dd_tipo.value,
                dd_prioridad.value
            )

            nuevo_ticket.validar()

            conn = connect_db()
            if not conn: raise Exception("Sin conexión a BD")

            cursor = conn.cursor()
            sql = """
                INSERT INTO tareas
                (user_id, titulo, detalles, fecha_inicio, categoria, prioridad, completada, estado, pendiente_confirmacion)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            val = (
                user_id, nuevo_ticket.titulo, nuevo_ticket.descripcion, hoy, 
                nuevo_ticket.tipo, nuevo_ticket.prioridad, 
                Ticket.INITIAL_COMPLETED, Ticket.STATUS_DEFAULT, Ticket.INITIAL_PENDING
            )
            cursor.execute(sql, val)
            conn.commit()

            txt_asunto.value = ""
            txt_descripcion.value = ""
            dd_tipo.value = None
            dd_prioridad.value = None
            
            lbl_mensaje.value = "✅ Ticket creado"
            lbl_mensaje.color = ft.Colors.GREEN_700
            
            cursor.close()
            conn.close()

        except ValueError as error_validacion: # Rename 'e' -> 'error_validacion'
            lbl_mensaje.value = f"❌ Validación: {str(error_validacion)}"
            lbl_mensaje.color = ft.Colors.RED
        except Exception as error_sistema: # Rename 'e' -> 'error_sistema'
            lbl_mensaje.value = f"❌ Error: {str(error_sistema)}"
            lbl_mensaje.color = ft.Colors.RED
        
        page.update()

    btn_guardar = ft.ElevatedButton("Guardar Ticket", icon=ft.Icons.SAVE, on_click=crear_ticket, bgcolor=ft.Colors.BLACK, color=ft.Colors.WHITE)
    appbar = ft.AppBar(leading=ft.IconButton(ft.Icons.ARROW_BACK, on_click=lambda _: page.go("/inicioUsuario")), title=ft.Text("Gestión de Incidencias"))

    return ft.View(
        "/addTask",
        appbar=appbar,
        controls=[
            ft.Container(
                content=ft.Column([
                    ft.Text("Nuevo Ticket", size=20, weight="bold"),
                    txt_asunto, txt_descripcion, dd_tipo, dd_prioridad, lbl_mensaje, btn_guardar
                ], spacing=15),
                padding=20, bgcolor=ft.Colors.WHITE, border_radius=10
            )
        ],
        bgcolor=ft.Colors.BLUE_GREY_50
    )