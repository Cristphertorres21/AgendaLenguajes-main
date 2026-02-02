import flet as ft
import mysql.connector
from urllib.parse import urlparse, parse_qs


def connect_db():
    try:
        return mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="gestor_tickets",
        )
    except mysql.connector.Error as err:
        print(f"Error BD: {err}")
        return None


def task_details_screen(page: ft.Page) -> ft.View:
    qs = parse_qs(urlparse(page.route).query)

    if "id" not in qs:
        return ft.View("/", controls=[ft.Text("No se especificó el ticket.")])
    task_id = int(qs["id"][0])

    conn = connect_db()
    if conn is None:
        return ft.View("/", controls=[ft.Text("Error al conectar con la base de datos.")])

    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            """
            SELECT titulo, detalles, fecha_inicio,
                   fecha_fin, categoria, completada,
                   estado, pendiente_confirmacion, prioridad
              FROM tareas
             WHERE id=%s
            """,
            (task_id,),
        )
        row = cur.fetchone()
    finally:
        cur.close()
        conn.close()

    if not row:
        return ft.View("/", controls=[ft.Text("El ticket no existe o fue eliminado.")])

    titulo = row["titulo"]
    detalles = row["detalles"] or "—"
    fecha_ini = str(row["fecha_inicio"]) if row["fecha_inicio"] else "N/A"
    categoria = row["categoria"] or "Sin tipo de ticket"
    estado_actual = row.get("estado") or "En espera"
    prioridad = row.get("prioridad") or "Media"

    rol = page.user_data.get("rol", "user")

    # ------------------ Estado del ticket (admin puede cambiar) -----------------------
    estado_text = ft.Text(f"Estado actual: {estado_actual}")

    estado_dd = ft.Dropdown(
        value=estado_actual,
        options=[
            ft.dropdown.Option("En espera"),
            ft.dropdown.Option("En revisión"),
            ft.dropdown.Option("Problema resuelto"),
        ],
        width=250,
    )

    feedback = ft.Text(size=13)

    def actualizar_estado(_):
        nuevo_estado = estado_dd.value
        conn2 = connect_db()
        if not conn2:
            feedback.value = "Error BD al actualizar estado."
            feedback.color = ft.Colors.RED
            page.update()
            return
        try:
            cur2 = conn2.cursor()

            if nuevo_estado == "Problema resuelto":
                nueva_comp = 0
                pendiente = 1
            else:
                nueva_comp = 0
                pendiente = 0

            cur2.execute(
                """
                UPDATE tareas
                   SET estado=%s,
                       completada=%s,
                       pendiente_confirmacion=%s
                 WHERE id=%s
                """,
                (nuevo_estado, nueva_comp, pendiente, task_id),
            )
            conn2.commit()
            feedback.value = (
                "Estado actualizado correctamente.\n"
                "Si marcaste 'Problema resuelto', el cliente deberá confirmar."
            )
            feedback.color = ft.Colors.GREEN
        finally:
            cur2.close()
            conn2.close()
            page.update()

    if rol == "admin":
        estado_control = ft.Column(
            [
                ft.Text("Estado del ticket", weight=ft.FontWeight.BOLD),
                estado_dd,
                ft.ElevatedButton(
                    "Guardar estado",
                    icon=ft.Icons.SAVE,
                    on_click=actualizar_estado,
                ),
                feedback,
            ],
            spacing=8,
        )
    else:
        estado_control = ft.Column(
            [
                ft.Text("Estado del ticket", weight=ft.FontWeight.BOLD),
                estado_text,
            ],
            spacing=4,
        )

    # ------------------ Resto de info -----------------------
    def info_row(label, value):
        return ft.Row(
            [
                ft.Text(label + ":", weight=ft.FontWeight.BOLD),
                ft.Text(value),
            ],
            alignment=ft.MainAxisAlignment.START,
            spacing=10,
            expand=True,
        )

    info_controls = [
        info_row("Asunto del ticket", titulo),
        info_row("Descripción", detalles),
        info_row("Fecha de generación", fecha_ini),
        info_row("Tipo de ticket", categoria),
    ]

    # Prioridad: especialmente útil para el admin
    info_controls.append(info_row("Prioridad", prioridad))

    info_controls.append(estado_control)

    info_column = ft.Column(
        info_controls,
        spacing=20,
        expand=True,
    )

    wrapper = ft.Container(content=info_column, alignment=ft.alignment.top_left)

    def resize(_=None):
        wrapper.width = min(900, int(page.width * 0.9))
        page.update()

    page.on_resize = resize
    resize()

    appbar = ft.AppBar(
        leading=ft.IconButton(
            icon=ft.Icons.ARROW_BACK,
            tooltip="Volver",
            on_click=lambda _: page.go("/inicioAdmin" if rol == "admin" else "/inicioUsuario"),
        ),
        title=ft.Text("Detalles del ticket"),
        center_title=True,
        bgcolor=ft.Colors.WHITE,
    )

    return ft.View(
        route="/taskDetails",
        appbar=appbar,
        controls=[wrapper],
        scroll=ft.ScrollMode.AUTO,
        horizontal_alignment=ft.CrossAxisAlignment.START,
        vertical_alignment=ft.MainAxisAlignment.START,
    )
