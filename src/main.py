import flet as ft

from login import login_screen
from register import register_screen
from inicioUsuario import inicio_usuario_screen
from taskStatistics import task_statistics_screen
from addTask import add_task_screen
from task_details_screen import task_details_screen
from task_delete_screen import task_delete_screen
from inicioAdmin import inicio_admin_screen
from task_statistics_screen_admin import task_statistics_screen_admin
from change_password_screen import change_password_screen
from tareasCompletada import completed_tasks_screen
from admin_tickets_screen import admin_tickets_screen   # <- NUEVO


def main(page: ft.Page):
    page.title = "Gestor de Tickets"
    page.bgcolor = ft.Colors.GREY_900
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

    def route_change(route):
        print("DEBUG ROUTE:", page.route)

        if page.route == "/":
            page.views.clear()
            page.views.append(
                ft.View(
                    "/",
                    controls=[login_screen(page)],
                    padding=0,
                    bgcolor=ft.Colors.GREY_200,
                )
            )

        elif page.route == "/register":
            page.views.append(
                ft.View(
                    "/register",
                    controls=[register_screen(page)],
                    padding=0,
                    bgcolor=ft.Colors.GREY_200,
                )
            )

        elif page.route == "/inicioUsuario":
            page.views.append(inicio_usuario_screen(page))

        elif page.route == "/addTask":
            page.views.append(add_task_screen(page))

        elif page.route == "/taskStatistics":
            page.views.append(task_statistics_screen(page))

        elif page.route.startswith("/taskDetails"):
            page.views.append(task_details_screen(page))

        elif page.route.startswith("/deleteTask"):
            page.views.append(task_delete_screen(page))

        elif page.route == "/inicioAdmin":
            page.views.append(inicio_admin_screen(page))

        elif page.route == "/adminTickets":          # <- RUTA NUEVA
            page.views.append(admin_tickets_screen(page))

        elif page.route.startswith("/taskStatisticsAdmin"):
            page.views.append(task_statistics_screen_admin(page))

        elif page.route == "/changePassword":
            page.views.append(change_password_screen(page))

        elif page.route == "/completedTasks":
            page.views.append(completed_tasks_screen(page))

        page.update()

    def view_pop(view):
        page.views.pop()
        if page.views:
            page.go(page.views[-1].route)

    page.on_route_change = route_change
    page.on_view_pop = view_pop

    page.go(page.route)


if __name__ == "__main__":
    ft.app(target=main)
