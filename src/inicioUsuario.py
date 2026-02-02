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
        print(f"Error BD: {err}")
        return None


def inicio_usuario_screen(page: ft.Page) -> ft.View:
    user_id = page.user_data.get("user_id")
    username = page.user_data.get("username", "Usuario")

    tasks_container = ft.Column(spacing=10)

    completed_btn_row = ft.Row(
        [
            ft.ElevatedButton(
                "Ver mis tickets cerrados",
                icon=ft.Icons.DONE_ALL,
                bgcolor=ft.Colors.GREEN_300,
                color=ft.Colors.WHITE,
                on_click=lambda _: page.go("/completedTasks"),
            )
        ],
        alignment=ft.MainAxisAlignment.END,
    )

    no_tasks_container = ft.Container(
        ft.Column(
            [
                ft.Text(
                    "No has registrado ningún ticket aún, o puede que ya estén cerrados.\n\n"
                    "Presiona + para crear tickets o usa “Ver mis tickets cerrados”.",
                    text_align=ft.TextAlign.CENTER,
                )
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        padding=20,
        border_radius=8,
        border=ft.border.all(1, ft.Colors.BLACK12),
    )

    def resize_no_tasks():
        no_tasks_container.width = min(700, int(page.width * 0.9))

    def show_snack(text: str, success=True):
        page.snack_bar = ft.SnackBar(
            content=ft.Text(text),
            bgcolor=ft.Colors.GREEN_600 if success else ft.Colors.RED_600,
        )
        page.snack_bar.open = True
        page.update()

    # ----------------- ESTADO VISUAL -----------------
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

    # ----------------- ACCIONES BD -----------------
    def load_tasks():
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
                SELECT id, titulo, detalles, estado, pendiente_confirmacion
                  FROM tareas
                 WHERE user_id=%s AND completada=0
                 ORDER BY id DESC
                """,
                (user_id,),
            )
            rows = cur.fetchall()
            if not rows:
                resize_no_tasks()
                tasks_container.controls.append(no_tasks_container)
            else:
                for row in rows:
                    tasks_container.controls.append(build_task_row(row))
        finally:
            cur.close()
            conn.close()
            page.update()

    def mark_completed(task_id: int):
        """El propio usuario marca como resuelto manualmente -> pasa a cerrados."""
        conn = connect_db()
        if not conn:
            show_snack("Error de conexión a la base de datos.", success=False)
            return
        try:
            cur = conn.cursor()
            cur.execute(
                """
                UPDATE tareas
                   SET completada = 1,
                       estado = 'Problema resuelto',
                       pendiente_confirmacion = 0
                 WHERE id=%s AND user_id=%s
                """,
                (task_id, user_id),
            )
            conn.commit()
            show_snack("Ticket marcado como resuelto (cerrado).", success=True)
        finally:
            cur.close()
            conn.close()
            load_tasks()

    def confirm_solution(task_id: int):
        """
        El usuario confirma que la solución del admin sí resolvió el problema.
        Pasa a 'cerrado' para verlo en 'Ver mis tickets cerrados'.
        """
        conn = connect_db()
        if not conn:
            show_snack("Error de conexión a la base de datos.", success=False)
            return
        try:
            cur = conn.cursor()
            cur.execute(
                """
                UPDATE tareas
                   SET completada = 1,
                       estado = 'Problema resuelto',
                       pendiente_confirmacion = 0
                 WHERE id=%s AND user_id=%s
                """,
                (task_id, user_id),
            )
            conn.commit()
            show_snack("Ticket movido a 'tickets cerrados'.", success=True)
        finally:
            cur.close()
            conn.close()
            load_tasks()

    def reject_solution(task_id: int):
        """El usuario indica que NO está resuelto -> regresa a 'En revisión'."""
        conn = connect_db()
        if not conn:
            show_snack("Error de conexión a la base de datos.", success=False)
            return
        try:
            cur = conn.cursor()
            cur.execute(
                """
                UPDATE tareas
                   SET estado = 'En revisión',
                       pendiente_confirmacion = 0
                 WHERE id=%s AND user_id=%s
                """,
                (task_id, user_id),
            )
            conn.commit()
            show_snack("Se ha indicado que el ticket sigue pendiente.", success=True)
        finally:
            cur.close()
            conn.close()
            load_tasks()

    # ----------------- UI DE CADA TICKET -----------------
    def build_task_row(task: dict) -> ft.Container:
        task_id = task["id"]
        titulo = task["titulo"]
        detalles = task["detalles"] or ""
        estado = task.get("estado") or "En espera"
        pendiente = task.get("pendiente_confirmacion", 0)

        def go_details(_):
            page.go(f"/taskDetails?id={task_id}")

        btn_details = ft.TextButton(
            "Ver detalles",
            on_click=go_details,
        )

        btn_complete = ft.IconButton(
            icon=ft.Icons.CHECK_CIRCLE_OUTLINE,
            icon_color=ft.Colors.GREEN,
            tooltip="Marcar ticket como resuelto",
            on_click=lambda _: mark_completed(task_id),
        )

        title_text = ft.Text(titulo, weight=ft.FontWeight.BOLD)
        detail_text = ft.Text(
            detalles,
            size=12,
            color=ft.Colors.BLACK54,
            max_lines=2,
            overflow=ft.TextOverflow.ELLIPSIS,
        )

        if estado == "Problema resuelto" and pendiente == 1:
            info_msg = ft.Text(
                "El administrador marcó este ticket como 'Problema resuelto'. "
                "Confirma si realmente quedó solucionado.",
                size=11,
                color=ft.Colors.BLUE_700,
            )

            confirm_btn = ft.ElevatedButton(
                "Confirmar solución",
                icon=ft.Icons.CHECK,
                bgcolor=ft.Colors.GREEN,
                color=ft.Colors.WHITE,
                on_click=lambda _: confirm_solution(task_id),
            )

            reject_btn = ft.OutlinedButton(
                "No está resuelto",
                icon=ft.Icons.REPLAY,
                on_click=lambda _: reject_solution(task_id),
            )

            actions_row = ft.Column(
                [
                    info_msg,
                    ft.Row(
                        [confirm_btn, reject_btn],
                        spacing=10,
                    ),
                ],
                spacing=6,
            )

            left_icon = ft.Icon(
                ft.Icons.INFO,
                color=ft.Colors.BLUE_400,
            )
        else:
            actions_row = ft.Row(
                [
                    btn_details,
                ],
                alignment=ft.MainAxisAlignment.START,
            )
            left_icon = btn_complete

        header_row = ft.Row(
            [
                title_text,
                estado_chip(estado),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        )

        column = ft.Column(
            [
                header_row,
                detail_text,
                actions_row,
            ],
            spacing=4,
            expand=True,
        )

        box = ft.Container(
            content=ft.Row(
                [left_icon, column],
                spacing=10,
                alignment=ft.MainAxisAlignment.START,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            bgcolor=ft.Colors.WHITE,
            padding=10,
            border_radius=8,
        )
        return box

    fab = ft.FloatingActionButton(
        icon=ft.Icons.ADD,
        bgcolor=ft.Colors.BLACK,
        on_click=lambda _: page.go("/addTask"),
        tooltip="Crear ticket",
    )

    content_column = ft.Column(
        [
            completed_btn_row,
            tasks_container,
        ],
        spacing=15,
        expand=True,
    )

    appbar = ft.AppBar(
        leading=ft.IconButton(
            icon=ft.Icons.LOGOUT,
            tooltip="Cerrar sesión",
            on_click=lambda _: (page.user_data.clear(), page.go("/")),
        ),
        title=ft.Text(f"Hola, {username}"),
        center_title=False,
        bgcolor=ft.Colors.WHITE,
    )

    view = ft.View(
        "/inicioUsuario",
        appbar=appbar,
        controls=[content_column],
        floating_action_button=fab,
        padding=15,
        vertical_alignment=ft.MainAxisAlignment.START,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
    )

    load_tasks()
    return view
