import flet as ft
import mysql.connector
from datetime import date, timedelta
from urllib.parse import urlparse, parse_qs


def connect_db():
    try:
        return mysql.connector.connect(
            host="localhost",
            user="root",
            password="",             # en XAMPP normalmente root no tiene contraseña
            database="gestor_tickets",
        )
    except mysql.connector.Error as err:
        print(f"Error de conexión a la base de datos: {err}")
        return None



def get_all_users():
    conn = connect_db()
    if not conn:
        return []
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT id, nombre FROM usuarios")
    data = list(cur.fetchall())
    cur.close()
    conn.close()
    return data


def get_category_counts(user_id=None):
    conn = connect_db()
    if not conn:
        return []
    cur = conn.cursor(dictionary=True)
    if user_id:
        cur.execute(
            """
            SELECT categoria, COUNT(*) total
              FROM tareas
             WHERE user_id=%s
             GROUP BY categoria
            """,
            (user_id,),
        )
    else:
        cur.execute(
            """
            SELECT categoria, COUNT(*) total
              FROM tareas
             GROUP BY categoria
            """
        )
    data = list(cur.fetchall())
    cur.close()
    conn.close()
    return data


def get_period_counts(user_id=None):
    conn = connect_db()
    if not conn:
        return None
    cur = conn.cursor()
    today = date.today()
    week_ago = today - timedelta(days=7)
    month_ago = today - timedelta(days=30)

    if user_id:
        cur.execute(
            """
            SELECT
                SUM(CASE WHEN fecha_inicio >= %s THEN 1 ELSE 0 END) AS semana,
                SUM(CASE WHEN fecha_inicio >= %s THEN 1 ELSE 0 END) AS mes
            FROM tareas
            WHERE user_id=%s
            """,
            (week_ago, month_ago, user_id),
        )
    else:
        cur.execute(
            """
            SELECT
                SUM(CASE WHEN fecha_inicio >= %s THEN 1 ELSE 0 END) AS semana,
                SUM(CASE WHEN fecha_inicio >= %s THEN 1 ELSE 0 END) AS mes
            FROM tareas
            """,
            (week_ago, month_ago),
        )

    row = cur.fetchone()
    cur.close()
    conn.close()
    return row


def task_statistics_screen_admin(page: ft.Page) -> ft.View:
    qs = parse_qs(urlparse(page.route).query)
    stat_type = qs.get("type", ["all"])[0]
    selected_user_id = None

    selection_container = ft.Container()
    selected_text = ft.Text("")

    def show_category_chart(user_id=None):
        data = get_category_counts(user_id)
        if not data:
            selection_container.content = ft.Text("No hay tickets registrados.")
            page.update()
            return

        rows = []
        for r in data:
            cat = r["categoria"] or "Sin tipo"
            total = r["total"]
            rows.append(
                ft.Row(
                    [
                        ft.Text(cat, width=130),
                        ft.Container(
                            width=total * 30,
                            height=18,
                            bgcolor=ft.Colors.BLUE_300,
                        ),
                        ft.Text(str(total)),
                    ],
                    spacing=10,
                )
            )

        selection_container.content = ft.Column(
            [ft.Text("Tickets por tipo", size=18, weight=ft.FontWeight.BOLD)] + rows,
            spacing=10,
        )
        page.update()

    def show_period_chart(user_id=None):
        row = get_period_counts(user_id)
        if not row:
            selection_container.content = ft.Text("No hay información disponible.")
            page.update()
            return

        semanas = row[0] or 0
        meses = row[1] or 0

        selection_container.content = ft.Column(
            [
                ft.Text(
                    "Tickets creados por periodo",
                    size=18,
                    weight=ft.FontWeight.BOLD,
                ),
                ft.Row(
                    [
                        ft.Text("Últimos 7 días:"),
                        ft.Text(str(semanas)),
                    ]
                ),
                ft.Row(
                    [
                        ft.Text("Últimos 30 días:"),
                        ft.Text(str(meses)),
                    ]
                ),
            ],
            spacing=10,
        )
        page.update()

    def load_for_all(_=None):
        nonlocal selected_user_id
        selected_user_id = None
        selected_text.value = "Mostrando estadísticas de todos los usuarios."
        show_category_chart(None)

    def load_for_single(user_id: int):
        nonlocal selected_user_id
        selected_user_id = user_id
        selected_text.value = f"Mostrando estadísticas del usuario {user_id}."
        show_category_chart(user_id)

    btn_all = ft.ElevatedButton(
        "Tickets por tipo (todos)",
        on_click=load_for_all,
    )

    users = get_all_users()
    user_dd = ft.Dropdown(
        hint_text="Selecciona un usuario",
        options=[ft.dropdown.Option(str(u["id"]), u["nombre"]) for u in users],
    )

    def on_user_change(e):
        if user_dd.value:
            load_for_single(int(user_dd.value))

    user_dd.on_change = on_user_change

    header_row = ft.Column(
        [
            ft.Text(
                "Estadísticas de tickets (Admin)",
                size=22,
                weight=ft.FontWeight.BOLD,
            ),
            ft.Row(
                [
                    btn_all,
                    user_dd,
                ],
                spacing=10,
            ),
        ],
        spacing=10,
    )

    wrapper = ft.Column(
        [
            header_row,
            selected_text,
            selection_container,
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
        title=ft.Text("Estadísticas de tickets (Admin)"),
        center_title=True,
        bgcolor=ft.Colors.WHITE,
    )

    return ft.View(
        route="/taskStatisticsAdmin",
        appbar=appbar,
        controls=[wrapper],
        scroll=ft.ScrollMode.AUTO,
        horizontal_alignment=ft.CrossAxisAlignment.START,
        vertical_alignment=ft.MainAxisAlignment.START,
    )
