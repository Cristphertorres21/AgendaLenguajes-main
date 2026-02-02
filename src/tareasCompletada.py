import flet as ft
import mysql.connector


def connect_db():
    try:
        return mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="gestor_tickets",
        )
    except mysql.connector.Error as err:
        print(f"Error de conexión a la BD: {err}")
        return None


def completed_tasks_screen(page: ft.Page) -> ft.View:
    user_id = page.user_data.get("user_id")
    username = page.user_data.get("username", "Usuario")

    tasks_container = ft.Column(spacing=10)

    def estado_chip(estado: str) -> ft.Container:
        color_map = {
            "En espera": ft.Colors.AMBER_700,
            "En revisión": ft.Colors.BLUE_700,
            "Problema resuelto": ft.Colors.GREEN_700,
        }
        bg_map = {
            "En espera": ft.Colors.AMBER_50,
            "En revisión": ft.Colors.BLUE_50,
            "Problema resuelto": ft.Colors.GREEN_50,
        }
        c = color_map.get(estado, ft.Colors.GREY_700)
        bg = bg_map.get(estado, ft.Colors.GREY_200)
        return ft.Container(
            content=ft.Text(estado, size=11, weight=ft.FontWeight.BOLD, color=c),
            padding=ft.padding.symmetric(horizontal=8, vertical=4),
            border_radius=999,
            bgcolor=bg,
        )

    def load_completed():
        tasks_container.controls.clear()
        conn = connect_db()
        if not conn:
            tasks_container.controls.append(
                ft.Text("Error al conectar con la base de datos.", color=ft.Colors.RED)
            )
            page.update()
            return

        try:
            cur = conn.cursor(dictionary=True)
            cur.execute(
                """
                SELECT id, titulo, detalles, fecha_inicio, estado
                  FROM tareas
                 WHERE user_id=%s AND completada=1
                 ORDER BY fecha_inicio DESC, id DESC
                """,
                (user_id,),
            )
            rows = cur.fetchall()
            if not rows:
                tasks_container.controls.append(
                    ft.Text("Aún no tienes tickets cerrados.", italic=True)
                )
            else:
                for r in rows:
                    tasks_container.controls.append(build_completed_row(r))
        finally:
            cur.close()
            conn.close()
            page.update()

    def build_completed_row(task: dict) -> ft.Container:
        titulo = task["titulo"]
        detalles = task["detalles"] or ""
        fecha_ini = str(task["fecha_inicio"]) if task["fecha_inicio"] else "N/A"
        estado = task.get("estado") or "Problema resuelto"

        header = ft.Row(
            [
                ft.Text(titulo, weight=ft.FontWeight.BOLD),
                estado_chip(estado),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        )

        body = ft.Text(
            detalles,
            size=12,
            color=ft.Colors.BLACK87,
            max_lines=3,
            overflow=ft.TextOverflow.ELLIPSIS,
        )

        fecha_text = ft.Text(
            f"Fecha de generación: {fecha_ini}",
            size=11,
            color=ft.Colors.BLACK54,
        )

        box = ft.Container(
            content=ft.Column(
                [
                    header,
                    fecha_text,
                    body,
                ],
                spacing=4,
            ),
            bgcolor=ft.Colors.WHITE,
            padding=10,
            border_radius=8,
        )
        return box

    appbar = ft.AppBar(
        leading=ft.IconButton(
            icon=ft.Icons.ARROW_BACK,
            tooltip="Volver",
            on_click=lambda _: page.go("/inicioUsuario"),
        ),
        title=ft.Text("Tickets cerrados"),
        center_title=True,
        bgcolor=ft.Colors.WHITE,
    )

    view = ft.View(
        "/completedTasks",
        appbar=appbar,
        controls=[
            ft.Text(
                f"Estos son tus tickets cerrados, {username}:",
                size=18,
            ),
            tasks_container,
        ],
        padding=15,
        vertical_alignment=ft.MainAxisAlignment.START,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
    )

    load_completed()
    return view
