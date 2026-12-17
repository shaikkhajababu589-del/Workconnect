"""Sign In, Register, and Forgot Password screens for Work Connect."""

from __future__ import annotations

import flet as ft

from i18n import t
from state import AppState
from theme import (
    ACCENT_LIME,
    BG_DARK,
    DIVIDER_COLOR,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    circle_icon_button,
    lime_cta_button,
    show_toast,
    social_auth_button,
    styled_text_field,
)


def _auth_top_bar(page: ft.Page, state: AppState, back_route: str | None) -> ft.Row:
    def on_back(_):
        if back_route:
            state.navigate(back_route)
        else:
            state.navigate("/dashboard")

    def on_lang_cycle(_):
        order = ["en", "te", "hi"]
        state.lang = order[(order.index(state.lang) + 1) % len(order)]
        state.navigate(page.route or "/")

    return ft.Row(
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        controls=[
            circle_icon_button(ft.Icons.ARROW_BACK, "Back", on_click=on_back),
            circle_icon_button(
                ft.Icons.TRANSLATE,
                f"Language ({state.lang.upper()})",
                on_click=on_lang_cycle,
            ),
        ],
    )


def _divider_row(label: str) -> ft.Row:
    return ft.Row(
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        controls=[
            ft.Container(expand=True, height=1, bgcolor=DIVIDER_COLOR),
            ft.Container(
                padding=ft.Padding.symmetric(horizontal=14),
                content=ft.Text(label, color=TEXT_SECONDARY, size=13),
            ),
            ft.Container(expand=True, height=1, bgcolor=DIVIDER_COLOR),
        ],
    )


def _field_label(text: str) -> ft.Text:
    return ft.Text(text, color=TEXT_PRIMARY, size=14, weight=ft.FontWeight.W_500)


def build_signin_screen(page: ft.Page, state: AppState) -> ft.Control:
    """Build the Sign In screen matching activity_main.xml."""
    lang = state.lang
    email_field = styled_text_field(
        t(lang, "email_hint"),
        value=state.current_user_email,
        keyboard_type=ft.KeyboardType.EMAIL,
    )
    password_field = styled_text_field(
        t(lang, "password_hint"),
        password=True,
        can_reveal_password=True,
    )
    remember_cb = ft.Checkbox(
        label=t(lang, "remember_me"),
        value=True,
        active_color=ACCENT_LIME,
        check_color=BG_DARK,
        label_style=ft.TextStyle(color=TEXT_SECONDARY, size=14),
    )

    def handle_signin(_):
        email = (email_field.value or "").strip()
        pwd = (password_field.value or "").strip()
        if email and "@" not in email:
            show_toast(page, "Please enter a valid email address.", is_error=True)
            return
        if not pwd:
            show_toast(page, "Please enter your password (or use Google/Apple).", is_error=True)
            return
        ok, msg = state.sign_in(email or "demo@workconnect.in", pwd)
        if not ok:
            show_toast(page, msg, is_error=True)
            return
        show_toast(page, msg)
        state.navigate("/role")

    def handle_social(provider: str):
        def _handler(_):
            state.current_user_email = f"{provider.lower()}@workconnect.in"
            state.current_user_name = f"{provider} User"
            show_toast(page, f"Signed in with {provider}")
            state.navigate("/role")

        return _handler

    return ft.Container(
        expand=True,
        bgcolor=BG_DARK,
        padding=ft.Padding.symmetric(horizontal=24, vertical=16),
        content=ft.Column(
            scroll=ft.ScrollMode.AUTO,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            spacing=0,
            controls=[
                _auth_top_bar(page, state, back_route=None),
                ft.Container(height=16),
                ft.Container(
                    alignment=ft.Alignment.CENTER,
                    content=ft.Image(src="orb_logo.svg", width=104, height=104),
                ),
                ft.Container(height=18),
                ft.Text(
                    t(lang, "welcome_back"),
                    color=TEXT_PRIMARY,
                    size=26,
                    weight=ft.FontWeight.BOLD,
                    text_align=ft.TextAlign.CENTER,
                ),
                ft.Container(height=8),
                ft.Text(
                    t(lang, "welcome_subtitle"),
                    color=TEXT_SECONDARY,
                    size=14,
                    text_align=ft.TextAlign.CENTER,
                ),
                ft.Container(height=26),
                _field_label(t(lang, "email_label")),
                ft.Container(height=8),
                email_field,
                ft.Container(height=16),
                _field_label(t(lang, "password_label")),
                ft.Container(height=8),
                password_field,
                ft.Container(height=10),
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        remember_cb,
                        ft.Container(
                            ink=True,
                            on_click=lambda _: state.navigate("/forgot-password"),
                            content=ft.Text(
                                t(lang, "forgot_password_link"),
                                color=TEXT_SECONDARY,
                                size=14,
                                weight=ft.FontWeight.W_500,
                            ),
                        ),
                    ],
                ),
                ft.Container(height=22),
                lime_cta_button(t(lang, "sign_in"), on_click=handle_signin),
                ft.Container(height=24),
                _divider_row(t(lang, "or_continue_with")),
                ft.Container(height=18),
                ft.Row(
                    spacing=12,
                    controls=[
                        social_auth_button("google_logo.svg", t(lang, "google"), handle_social("Google")),
                        social_auth_button("apple_logo.svg", t(lang, "apple"), handle_social("Apple")),
                    ],
                ),
                ft.Container(height=26),
                ft.Row(
                    alignment=ft.MainAxisAlignment.CENTER,
                    controls=[
                        ft.Text(t(lang, "dont_have_account"), color=TEXT_SECONDARY, size=14),
                        ft.Container(
                            ink=True,
                            on_click=lambda _: state.navigate("/register"),
                            content=ft.Text(
                                t(lang, "sign_up_link"),
                                color=ACCENT_LIME,
                                size=14,
                                weight=ft.FontWeight.BOLD,
                            ),
                        ),
                    ],
                ),
                ft.Container(height=12),
            ],
        ),
    )


def build_register_screen(page: ft.Page, state: AppState) -> ft.Control:
    """Build the Register screen matching activity_register.xml."""
    lang = state.lang
    name_field = styled_text_field(t(lang, "name_hint"))
    email_field = styled_text_field(t(lang, "email_hint"), keyboard_type=ft.KeyboardType.EMAIL)
    password_field = styled_text_field(
        t(lang, "password_hint"),
        password=True,
        can_reveal_password=True,
    )

    def handle_register(_):
        name = (name_field.value or "").strip()
        email = (email_field.value or "").strip()
        pwd = (password_field.value or "").strip()
        if not name or "@" not in email or len(pwd) < 6:
            show_toast(page, "Enter full name, valid email, and password (6+ chars).", is_error=True)
            return
        ok, msg = state.sign_up(name, email, pwd)
        if not ok:
            show_toast(page, msg, is_error=True)
            return
        show_toast(page, msg)
        state.navigate("/role")

    def handle_social(provider: str):
        def _handler(_):
            state.current_user_email = f"{provider.lower()}@workconnect.in"
            state.current_user_name = f"{provider} User"
            state.navigate("/role")

        return _handler

    return ft.Container(
        expand=True,
        bgcolor=BG_DARK,
        padding=ft.Padding.symmetric(horizontal=24, vertical=16),
        content=ft.Column(
            scroll=ft.ScrollMode.AUTO,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            spacing=0,
            controls=[
                _auth_top_bar(page, state, back_route="/"),
                ft.Container(height=12),
                ft.Container(
                    alignment=ft.Alignment.CENTER,
                    content=ft.Image(src="orb_logo.svg", width=104, height=104),
                ),
                ft.Container(height=18),
                ft.Text(
                    t(lang, "create_account_title"),
                    color=TEXT_PRIMARY,
                    size=25,
                    weight=ft.FontWeight.BOLD,
                    text_align=ft.TextAlign.CENTER,
                ),
                ft.Container(height=8),
                ft.Text(
                    t(lang, "create_account_subtitle"),
                    color=TEXT_SECONDARY,
                    size=14,
                    text_align=ft.TextAlign.CENTER,
                ),
                ft.Container(height=22),
                _field_label(t(lang, "full_name_label")),
                ft.Container(height=8),
                name_field,
                ft.Container(height=14),
                _field_label(t(lang, "email_label")),
                ft.Container(height=8),
                email_field,
                ft.Container(height=14),
                _field_label(t(lang, "password_label")),
                ft.Container(height=8),
                password_field,
                ft.Container(height=22),
                lime_cta_button(t(lang, "register"), on_click=handle_register),
                ft.Container(height=22),
                _divider_row(t(lang, "or_continue_with")),
                ft.Container(height=16),
                ft.Row(
                    spacing=12,
                    controls=[
                        social_auth_button("google_logo.svg", t(lang, "google"), handle_social("Google")),
                        social_auth_button("apple_logo.svg", t(lang, "apple"), handle_social("Apple")),
                    ],
                ),
                ft.Container(height=22),
                ft.Row(
                    alignment=ft.MainAxisAlignment.CENTER,
                    controls=[
                        ft.Text(t(lang, "already_have_account"), color=TEXT_SECONDARY, size=14),
                        ft.Container(
                            ink=True,
                            on_click=lambda _: state.navigate("/"),
                            content=ft.Text(
                                t(lang, "sign_in_link"),
                                color=ACCENT_LIME,
                                size=14,
                                weight=ft.FontWeight.BOLD,
                            ),
                        ),
                    ],
                ),
                ft.Container(height=12),
            ],
        ),
    )


def build_forgot_password_screen(page: ft.Page, state: AppState) -> ft.Control:
    """Build the Forgot Password screen matching activity_forgot_password.xml."""
    lang = state.lang
    email_field = styled_text_field(t(lang, "email_hint"), keyboard_type=ft.KeyboardType.EMAIL)

    def handle_send_code(_):
        email = (email_field.value or "").strip()
        if "@" not in email:
            show_toast(page, "Please enter a valid email address.", is_error=True)
            return
        ok, msg = state.reset_password(email)
        show_toast(page, msg, is_error=not ok)
        if ok:
            state.navigate("/")

    return ft.Container(
        expand=True,
        bgcolor=BG_DARK,
        padding=ft.Padding.symmetric(horizontal=24, vertical=16),
        content=ft.Column(
            scroll=ft.ScrollMode.AUTO,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            spacing=0,
            controls=[
                _auth_top_bar(page, state, back_route="/"),
                ft.Container(height=18),
                ft.Container(
                    alignment=ft.Alignment.CENTER,
                    content=ft.Image(src="orb_logo.svg", width=110, height=110),
                ),
                ft.Container(height=24),
                ft.Text(
                    t(lang, "forgot_password_title"),
                    color=TEXT_PRIMARY,
                    size=26,
                    weight=ft.FontWeight.BOLD,
                    text_align=ft.TextAlign.CENTER,
                ),
                ft.Container(height=8),
                ft.Text(
                    t(lang, "forgot_password_subtitle"),
                    color=TEXT_SECONDARY,
                    size=14,
                    text_align=ft.TextAlign.CENTER,
                ),
                ft.Container(height=32),
                _field_label(t(lang, "email_label")),
                ft.Container(height=8),
                email_field,
                ft.Container(height=28),
                lime_cta_button(t(lang, "send_code"), on_click=handle_send_code),
                ft.Container(height=80),
                ft.Row(
                    alignment=ft.MainAxisAlignment.CENTER,
                    controls=[
                        ft.Text(t(lang, "already_have_account"), color=TEXT_SECONDARY, size=14),
                        ft.Container(
                            ink=True,
                            on_click=lambda _: state.navigate("/"),
                            content=ft.Text(
                                t(lang, "sign_in_link"),
                                color=ACCENT_LIME,
                                size=14,
                                weight=ft.FontWeight.BOLD,
                            ),
                        ),
                    ],
                ),
            ],
        ),
    )
