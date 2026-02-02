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



def get_user_category_counts(user_id: int):
    conn = connect_db()
    if not conn:
        return []
    cur = conn.cursor(dictionary=True)
    cur.execute(
        """
        SELECT categoria, COUNT(*) total
          FROM tareas
         WHERE user_id=%s
         GROUP BY categoria
        """,
        (user_id,),
    )
    data = list(cur.fetchall())
    cur.close()
    conn.close()
    return data


def get_user_week_month_counts(user_id: int):
    conn = connect_db()
    if not conn:
        return []
    cur = conn.cursor(dictionary=True)

    today = date.today()
    week_ago = today - timedelta(days=7)
    month_ago = today - timedelta(days=30)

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
    row = cur.fetchone()
    cur.close()
    conn.close()
    return row


def task_statistics_screen(page: ft.Page) -> ft.View:
    qs = parse_qs(urlparse(page.route).query)
    user_id = page.user_data.get("user_id")
    username = page.user_data.get("username", "Usuario")

    selection_container = ft.Container()
    selected_text = ft.Text("")

    def show_category_chart(_=None):
        data = get_user_category_counts(user_id)
        if not data:
            selection_container.content = ft.Text("No hay tickets registrados.")
            page.update()
            return

        bars = []
        for r in data:
            cat = r["categoria"] or "Sin tipo"
            total = r["total"]
            bars.append(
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
            [ft.Text("Tickets por tipo", size=18, weight=ft.FontWeight.BOLD)] + bars,
            spacing=10,
        )
        selected_text.value = ""
        page.update()

    def show_week_month(_=None):
        row = get_user_week_month_counts(user_id)
        if not row:
            selection_container.content = ft.Text("No hay información disponible.")
            page.update()
            return

        semanas = row[0] or 0
        meses = row[1] or 0

        selection_container.content = ft.Column(
            [
                ft.Text("Tickets creados por periodo", size=18, weight=ft.FontWeight.BOLD),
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
        selected_text.value = ""
        page.update()

    btn_cat = ft.ElevatedButton("Tickets por tipo", on_click=show_category_chart)
    btn_period = ft.ElevatedButton("Tickets por periodo", on_click=show_week_month)

    header_row = ft.Row(
        [
            ft.Text(
                f"Estadísticas de {username}",
                size=22,
                weight=ft.FontWeight.BOLD,
            ),
            ft.Container(expand=True),
            btn_cat,
            btn_period,
        ],
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
    )

    appbar = ft.AppBar(
        leading=ft.IconButton(
            icon=ft.Icons.ARROW_BACK,
            tooltip="Volver",
            on_click=lambda _: page.go("/inicioUsuario"),
        ),
        title=ft.Text("Estadísticas de tickets"),
        center_title=True,
        bgcolor=ft.Colors.WHITE,
    )

    view = ft.View(
        "/taskStatistics",
        appbar=appbar,
        controls=[header_row, selected_text, selection_container],
        scroll=ft.ScrollMode.AUTO,
        horizontal_alignment=ft.CrossAxisAlignment.START,
        vertical_alignment=ft.MainAxisAlignment.START,
    )

    return view
