"""Role / Option selection screen matching activity_role_selection.xml."""

from __future__ import annotations

import flet as ft

from i18n import t
from state import AppState
from theme import (
    ACCENT_LIME,
    BG_DARK,
    CARD_BORDER,
    CARD_DARK,
    CARD_SELECTED_LIME,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    circle_icon_button,
    lime_cta_button,
)


def build_role_selection_screen(page: ft.Page, state: AppState) -> ft.Control:
    """Build the Role Selection screen with Worker Registration vs Continue to Dashboard."""
    lang = state.lang

    def select_role(role: str):
        def _handler(_):
            state.selected_role = role
            state.navigate("/role")

        return _handler

    def option_card(
        *,
        role_key: str,
        icon: ft.IconData,
        title: str,
        desc: str,
    ) -> ft.Container:
        selected = state.selected_role == role_key
        return ft.Container(
            bgcolor=CARD_SELECTED_LIME if selected else CARD_DARK,
            border=ft.Border.all(2 if selected else 1, ACCENT_LIME if selected else CARD_BORDER),
            border_radius=18,
            padding=20,
            ink=True,
            on_click=select_role(role_key),
            content=ft.Column(
                spacing=0,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Icon(icon, color=ACCENT_LIME, size=34),
                            ft.Icon(
                                ft.Icons.CHECK_CIRCLE,
                                color=ACCENT_LIME,
                                size=24,
                                visible=selected,
                            ),
                        ],
                    ),
                    ft.Container(height=14),
                    ft.Text(title, color=TEXT_PRIMARY, size=18, weight=ft.FontWeight.BOLD),
                    ft.Container(height=6),
                    ft.Text(desc, color=TEXT_SECONDARY, size=13),
                ],
            ),
        )

    def handle_proceed(_):
        if state.selected_role == "worker":
            state.navigate("/worker-form")
        else:
            state.navigate("/dashboard")

    return ft.Container(
        expand=True,
        bgcolor=BG_DARK,
        padding=ft.Padding.symmetric(horizontal=24, vertical=16),
        content=ft.Column(
            scroll=ft.ScrollMode.AUTO,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            spacing=0,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        circle_icon_button(
                            ft.Icons.ARROW_BACK, "Back", on_click=lambda _: state.navigate("/")
                        ),
                        circle_icon_button(
                            ft.Icons.DASHBOARD_OUTLINED,
                            "Dashboard",
                            on_click=lambda _: state.navigate("/dashboard"),
                        ),
                    ],
                ),
                ft.Container(height=12),
                ft.Container(
                    alignment=ft.Alignment.CENTER,
                    content=ft.Image(src="orb_logo.svg", width=104, height=104),
                ),
                ft.Container(height=18),
                ft.Text(
                    t(lang, "option_selection_title"),
                    color=TEXT_PRIMARY,
                    size=24,
                    weight=ft.FontWeight.BOLD,
                    text_align=ft.TextAlign.CENTER,
                ),
                ft.Container(height=8),
                ft.Text(
                    t(lang, "option_selection_subtitle"),
                    color=TEXT_SECONDARY,
                    size=14,
                    text_align=ft.TextAlign.CENTER,
                ),
                ft.Container(height=26),
                option_card(
                    role_key="worker",
                    icon=ft.Icons.CONSTRUCTION,
                    title=t(lang, "worker_reg_title"),
                    desc=t(lang, "worker_reg_desc"),
                ),
                ft.Container(height=16),
                option_card(
                    role_key="dashboard",
                    icon=ft.Icons.PERSON_SEARCH,
                    title=t(lang, "continue_app_title"),
                    desc=t(lang, "continue_app_desc"),
                ),
                ft.Container(height=28),
                lime_cta_button(t(lang, "continue_button"), on_click=handle_proceed),
                ft.Container(height=16),
            ],
        ),
    )
