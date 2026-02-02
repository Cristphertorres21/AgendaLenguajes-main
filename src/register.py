import flet as ft
import mysql.connector
import re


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



def register_screen(page: ft.Page) -> ft.Control:
    title = ft.Text(
        "Gestor de Tickets ITIL",
        size=40,
        weight=ft.FontWeight.BOLD,
        text_align=ft.TextAlign.CENTER,
    )

    lbl_name = ft.Text("Nombre", weight=ft.FontWeight.BOLD)
    name_input = ft.TextField()

    lbl_email = ft.Text("Correo", weight=ft.FontWeight.BOLD)
    email_input = ft.TextField(hint_text="Ej. usuario@dominio.com")

    lbl_pw = ft.Text("Contraseña", weight=ft.FontWeight.BOLD)
    pw_input = ft.TextField(password=True, can_reveal_password=True)

    lbl_pw2 = ft.Text("Confirmar contraseña", weight=ft.FontWeight.BOLD)
    pw2_input = ft.TextField(password=True, can_reveal_password=True)

    msg = ft.Text(size=14, color=ft.Colors.RED)

    def validate_email(email):
        pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
        return re.match(pattern, email) is not None

    def do_register(_):
        name = name_input.value.strip()
        email = email_input.value.strip()
        pw = pw_input.value.strip()
        pw2 = pw2_input.value.strip()

        if not name or not email or not pw or not pw2:
            msg.value = "Todos los campos son obligatorios."
            msg.color = ft.Colors.RED
            page.update()
            return

        if not validate_email(email):
            msg.value = "Correo no tiene un formato válido."
            msg.color = ft.Colors.RED
            page.update()
            return

        if pw != pw2:
            msg.value = "Las contraseñas no coinciden."
            msg.color = ft.Colors.RED
            page.update()
            return

        conn = connect_db()
        if not conn:
            msg.value = "No se pudo conectar a la base de datos."
            msg.color = ft.Colors.RED
            page.update()
            return

        try:
            cur = conn.cursor()
            cur.execute(
                "SELECT id FROM usuarios WHERE correo=%s",
                (email,),
            )
            if cur.fetchone():
                msg.value = "El correo ya está registrado."
                msg.color = ft.Colors.RED
            else:
                cur.execute(
                    """
                    INSERT INTO usuarios (nombre, correo, contraseña, rol)
                    VALUES (%s, %s, SHA2(%s,256), 'user')
                    """,
                    (name, email, pw),
                )
                conn.commit()
                msg.value = "Usuario registrado. Ahora puedes iniciar sesión."
                msg.color = ft.Colors.GREEN
        except mysql.connector.Error as err:
            msg.value = f"Error BD: {err}"
            msg.color = ft.Colors.RED
        finally:
            cur.close()
            conn.close()
            page.update()

    register_btn = ft.ElevatedButton(
        "Registrar",
        on_click=do_register,
        bgcolor=ft.Colors.BLACK,
        color=ft.Colors.WHITE,
    )

    back_btn = ft.TextButton(
        "Volver al inicio de sesión",
        on_click=lambda _: page.go("/"),
    )

    form = ft.Column(
        [
            title,
            lbl_name,
            name_input,
            lbl_email,
            email_input,
            lbl_pw,
            pw_input,
            lbl_pw2,
            pw2_input,
            msg,
            register_btn,
            back_btn,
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
