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


def admin_tickets_screen(page: ft.Page) -> ft.View:
    tickets_container = ft.Column(spacing=10, expand=True)

    # ----- Contadores de estado -----
    waiting_count = ft.Text("0", size=26, weight=ft.FontWeight.BOLD)
    review_count = ft.Text("0", size=26, weight=ft.FontWeight.BOLD)
    resolved_count = ft.Text("0", size=26, weight=ft.FontWeight.BOLD)

    def build_stat_card(title: str, value_ctrl: ft.Text, color_bg, color_fg):
        return ft.Container(
            content=ft.Column(
                [
                    ft.Text(title, size=12, color=color_fg),
                    value_ctrl,
                ],
                spacing=4,
                horizontal_alignment=ft.CrossAxisAlignment.START,
            ),
            padding=10,
            border_radius=10,
            bgcolor=color_bg,
            width=170,
        )

    stats_row = ft.Row(
        [
            build_stat_card(
                "En espera",
                waiting_count,
                ft.Colors.AMBER_50,
                ft.Colors.AMBER_900,
            ),
            build_stat_card(
                "En revisión",
                review_count,
                ft.Colors.BLUE_50,
                ft.Colors.BLUE_900,
            ),
            build_stat_card(
                "Problema resuelto",
                resolved_count,
                ft.Colors.GREEN_50,
                ft.Colors.GREEN_900,
            ),
        ],
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        spacing=10,
    )

    # ----- Filtro por estado -----
    filtro_dd = ft.Dropdown(
        label="Filtrar por estado",
        value="Todos",
        options=[
            ft.dropdown.Option("Todos"),
            ft.dropdown.Option("En espera"),
            ft.dropdown.Option("En revisión"),
            ft.dropdown.Option("Problema resuelto"),
        ],
        width=250,
    )

    # ----- Helpers visuales -----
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

    # ----- Tarjeta de un ticket -----
    def build_ticket_row(t: dict) -> ft.Container:
        task_id = t["id"]
        titulo = t["titulo"]
        detalles = t["detalles"] or ""
        usuario = t["usuario"]
        correo = t["correo"]
        estado = t.get("estado") or "En espera"
        fecha_ini = str(t["fecha_inicio"]) if t["fecha_inicio"] else "N/A"

        def ver_detalles(_):
            page.go(f"/taskDetails?id={task_id}")

        header = ft.Row(
            [
                ft.Text(titulo, weight=ft.FontWeight.BOLD),
                estado_chip(estado),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        )

        user_line = ft.Text(
            f"Reportado por: {usuario} <{correo}>",
            size=11,
            color=ft.Colors.BLACK54,
        )
        fecha_line = ft.Text(
            f"Fecha de generación: {fecha_ini}",
            size=11,
            color=ft.Colors.BLACK54,
        )

        body = ft.Text(
            detalles,
            size=12,
            color=ft.Colors.BLACK87,
            max_lines=3,
            overflow=ft.TextOverflow.ELLIPSIS,
        )

        btn_detalles = ft.ElevatedButton(
            "Ver detalles / cambiar estado",
            icon=ft.Icons.OPEN_IN_NEW,
            on_click=ver_detalles,
        )

        card = ft.Container(
            content=ft.Column(
                [
                    header,
                    user_line,
                    fecha_line,
                    body,
                    btn_detalles,
                ],
                spacing=6,
            ),
            bgcolor=ft.Colors.WHITE,
            padding=12,
            border_radius=8,
        )
        return card

    # ----- Cargar tickets + contadores -----
    def cargar_tickets(_=None):
        tickets_container.controls.clear()
        conn = connect_db()
        if not conn:
            tickets_container.controls.append(
                ft.Text("Error al conectar con la base de datos.", color=ft.Colors.RED)
            )
            page.update()
            return

        estado_filtro = filtro_dd.value

        try:
            # 1) Contadores globales por estado
            cur_stats = conn.cursor(dictionary=True)
            cur_stats.execute(
                """
                SELECT estado, COUNT(*) AS total
                  FROM tareas
                 GROUP BY estado
                """
            )
            wait = rev = res = 0
            for r in cur_stats.fetchall():
                est = r["estado"] or "En espera"
                if est == "En espera":
                    wait = r["total"]
                elif est == "En revisión":
                    rev = r["total"]
                elif est == "Problema resuelto":
                    res = r["total"]
            cur_stats.close()

            waiting_count.value = str(wait)
            review_count.value = str(rev)
            resolved_count.value = str(res)

            # 2) Listado de tickets (con filtro)
            cur = conn.cursor(dictionary=True)

            sql = """
                SELECT t.id, t.titulo, t.detalles, t.fecha_inicio,
                       t.estado, u.nombre AS usuario, u.correo
                  FROM tareas t
                  JOIN usuarios u ON t.user_id = u.id
                 ORDER BY t.id DESC
            """
            params = ()

            if estado_filtro != "Todos":
                sql = """
                    SELECT t.id, t.titulo, t.detalles, t.fecha_inicio,
                           t.estado, u.nombre AS usuario, u.correo
                      FROM tareas t
                      JOIN usuarios u ON t.user_id = u.id
                     WHERE t.estado = %s
                     ORDER BY t.id DESC
                """
                params = (estado_filtro,)

            cur.execute(sql, params)
            rows = cur.fetchall()

            if not rows:
                tickets_container.controls.append(
                    ft.Text("No hay tickets con ese filtro.", italic=True)
                )
            else:
                for r in rows:
                    tickets_container.controls.append(build_ticket_row(r))

        finally:
            cur.close()
            conn.close()
            page.update()

    filtro_dd.on_change = cargar_tickets

    top_row = ft.Row(
        [
            filtro_dd,
        ],
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
    )

    content = ft.Column(
        [
            stats_row,
            ft.Container(height=10),
            top_row,
            tickets_container,
        ],
        spacing=15,
        expand=True,
    )

    appbar = ft.AppBar(
        leading=ft.IconButton(
            icon=ft.Icons.ARROW_BACK,
            tooltip="Volver",
            on_click=lambda _: page.go("/inicioAdmin"),
        ),
        title=ft.Text("Tickets (vista administrador)"),
        center_title=True,
        bgcolor=ft.Colors.WHITE,
    )

    view = ft.View(
        "/adminTickets",
        appbar=appbar,
        controls=[content],
        padding=15,
        vertical_alignment=ft.MainAxisAlignment.START,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        bgcolor=ft.Colors.GREY_900,
        scroll=ft.ScrollMode.AUTO,   # ← para poder scrollear
    )

    cargar_tickets()
    return view    # ←←← IMPORTANTE
