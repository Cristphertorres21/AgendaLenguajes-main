import flet as ft


def inicio_admin_screen(page: ft.Page) -> ft.View:
    def logout(_):
        page.user_data = {}
        page.go("/")

    appbar = ft.AppBar(
        leading=ft.IconButton(
            icon=ft.Icons.LOGOUT,
            tooltip="Cerrar sesión",
            on_click=logout,
        ),
        title=ft.Text("Panel de administración de tickets"),
        center_title=True,
        bgcolor=ft.Colors.WHITE,
    )

    def option_row(label: str, btn_text: str, on_click, danger=False):
        btn_color = ft.Colors.RED if danger else ft.Colors.BLUE
        return ft.Row(
            [
                ft.Text(label, expand=True, color=ft.Colors.WHITE),
                ft.ElevatedButton(
                    btn_text,
                    bgcolor=btn_color,
                    color=ft.Colors.WHITE,
                    on_click=on_click,
                ),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=20,
        )

    content = ft.Column(
        [
            ft.Text(
                "Opciones",
                size=22,
                weight=ft.FontWeight.BOLD,
                color=ft.Colors.WHITE,
            ),

            option_row(
                "Listado de todos los tickets (ver y gestionar estados)",
                "Abrir",
                lambda _: page.go("/adminTickets"),
            ),

            ft.Container(height=30),

            ft.Text(
                "Área de peligro",
                size=22,
                weight=ft.FontWeight.BOLD,
                color=ft.Colors.WHITE,
            ),

            option_row(
                "Modificar contraseña de un usuario",
                "Abrir",
                lambda _: page.go("/changePassword"),
                danger=True,
            ),
        ],
        spacing=25,
        expand=True,
    )

    return ft.View(
        route="/inicioAdmin",
        appbar=appbar,
        controls=[content],
        padding=20,
        scroll=ft.ScrollMode.AUTO,
        horizontal_alignment=ft.CrossAxisAlignment.START,
        vertical_alignment=ft.MainAxisAlignment.START,
        bgcolor=ft.Colors.BLACK,
    )
