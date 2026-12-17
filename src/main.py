"""Work Connect - Flutter mobile app built with Python & Flet."""

from __future__ import annotations

import sys
from pathlib import Path

import flet as ft

# Ensure local `src/` imports work whether launched via `python src/main.py` or `flet run`
SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from screens.auth import (  # noqa: E402
    build_forgot_password_screen,
    build_register_screen,
    build_signin_screen,
)
from screens.dashboard import build_dashboard_screen  # noqa: E402
from screens.role_selection import build_role_selection_screen  # noqa: E402
from screens.worker_details import build_worker_details_screen  # noqa: E402
from screens.worker_form import build_worker_form_screen  # noqa: E402
from state import AppState  # noqa: E402
from theme import BG_DARK  # noqa: E402


def main(page: ft.Page) -> None:
    """Initialize Work Connect Flet application."""
    page.title = "Work Connect"
    page.bgcolor = BG_DARK
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 0
    page.window.width = 412
    page.window.height = 860

    url_launcher = ft.UrlLauncher()
    file_picker = ft.FilePicker()
    page.services.extend([url_launcher, file_picker])

    state = AppState()
    state.load_workers()

    root_host = ft.Container(expand=True, bgcolor=BG_DARK)
    page.add(root_host)

    routes = {
        "/": lambda: build_signin_screen(page, state),
        "/register": lambda: build_register_screen(page, state),
        "/forgot-password": lambda: build_forgot_password_screen(page, state),
        "/role": lambda: build_role_selection_screen(page, state),
        "/worker-form": lambda: build_worker_form_screen(page, state, file_picker),
        "/dashboard": lambda: build_dashboard_screen(page, state, url_launcher),
        "/worker-details": lambda: build_worker_details_screen(page, state, url_launcher),
    }

    def navigate(route: str) -> None:
        page.route = route
        builder = routes.get(route, routes["/"])
        root_host.content = builder()
        page.update()

    state.navigate = navigate
    navigate("/")


if __name__ == "__main__":
    assets_path = str(Path(__file__).resolve().parent.parent / "assets")
    ft.run(main, assets_dir=assets_path)
