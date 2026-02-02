import flet as ft
import mysql.connector
import re


# ----------- CONEXIÓN A BD LOCAL -----------------
def connect_db():
    try:
        print("DEBUG: conectando a MySQL local gestor_tickets...")
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="gestor_tickets",
        )
        print("✔ Conexión a la base de datos establecida.")
        return conn
    except mysql.connector.Error as err:
        print(f"Error al conectar a la base de datos: {err}")
        return None


# ----------- PANTALLA DE LOGIN -------------------
def login_screen(page: ft.Page) -> ft.Control:
    title = ft.Text(
        "Gestor de Tickets",
        size=40,
        weight=ft.FontWeight.BOLD,
        text_align=ft.TextAlign.CENTER,
        color=ft.Colors.BLACK,
    )

    lbl_email = ft.Text(
        "Correo",
        weight=ft.FontWeight.BOLD,
        color=ft.Colors.BLACK,
    )
    email_input = ft.TextField(
        hint_text="Ej. usuario@dominio.com",
        color=ft.Colors.BLACK,  # texto que escribes
    )

    lbl_pw = ft.Text(
        "Contraseña",
        weight=ft.FontWeight.BOLD,
        color=ft.Colors.BLACK,
    )
    pw_input = ft.TextField(
        password=True,
        can_reveal_password=True,
        color=ft.Colors.BLACK,  # texto que escribes
    )

    msg = ft.Text(size=14, color=ft.Colors.RED)

    def validate_email(email: str) -> bool:
        pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
        return re.match(pattern, email) is not None

    def do_login(_):
        email = email_input.value.strip()
        pw = pw_input.value.strip()

        print("DEBUG LOGIN:", repr(email), repr(pw))

        if not email or not pw:
            msg.value = "Debes ingresar correo y contraseña."
            msg.color = ft.Colors.RED
            page.update()
            return

        if not validate_email(email):
            msg.value = "Correo no tiene un formato válido."
            msg.color = ft.Colors.RED
            page.update()
            return

        conn = connect_db()
        if not conn:
            msg.value = "Error al conectar con la base de datos."
            msg.color = ft.Colors.RED
            page.update()
            return

        try:
            cur = conn.cursor(dictionary=True)
            cur.execute(
                """
                SELECT id, nombre, rol
                  FROM usuarios
                 WHERE correo=%s AND contraseña=SHA2(%s,256)
                """,
                (email, pw),
            )
            row = cur.fetchone()
            print("DEBUG RESULT:", row)

            if row:
                page.user_data = {
                    "user_id": row["id"],
                    "username": row["nombre"],
                    "rol": row["rol"],
                }
                msg.value = ""
                if row["rol"] == "admin":
                    page.go("/inicioAdmin")
                else:
                    page.go("/inicioUsuario")
            else:
                msg.value = "Credenciales incorrectas."
                msg.color = ft.Colors.RED
        except mysql.connector.Error as err:
            msg.value = f"Error BD: {err}"
            msg.color = ft.Colors.RED
        finally:
            cur.close()
            conn.close()
            page.update()

    login_btn = ft.ElevatedButton(
        "Entrar",
        on_click=do_login,
        bgcolor=ft.Colors.BLACK,
        color=ft.Colors.WHITE,
    )

    register_link = ft.TextButton(
        "Crear cuenta",
        on_click=lambda _: page.go("/register"),
    )

    form = ft.Column(
        [
            title,
            lbl_email,
            email_input,
            lbl_pw,
            pw_input,
            msg,
            login_btn,
            register_link,
        ],
        alignment=ft.MainAxisAlignment.CENTER,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=15,
    )

    return ft.Container(
        content=form,
        padding=20,
        expand=True,
        alignment=ft.alignment.center,
    )
