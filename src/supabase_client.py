"""Lightweight Supabase REST client built on httpx (mobile-friendly, zero extra native deps)."""

from __future__ import annotations

import mimetypes
import os
from pathlib import Path
from typing import Any

import httpx

ROOT_DIR = Path(__file__).resolve().parent.parent


def _load_dotenv() -> dict[str, str]:
    """Read key=value pairs from project `.env` if present."""
    env_file = ROOT_DIR / ".env"
    values: dict[str, str] = {}
    if not env_file.exists():
        return values
    for raw_line in env_file.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        values[key.strip()] = val.strip().strip('"').strip("'")
    return values


class SupabaseClient:
    """Thin wrapper over Supabase Auth, PostgREST, and Storage APIs."""

    def __init__(self) -> None:
        dotenv = _load_dotenv()
        self.url = (os.getenv("SUPABASE_URL") or dotenv.get("SUPABASE_URL") or "").rstrip("/")
        self.anon_key = os.getenv("SUPABASE_ANON_KEY") or dotenv.get("SUPABASE_ANON_KEY") or ""
        self.access_token: str = ""
        self._http = httpx.Client(timeout=12.0)

    @property
    def is_configured(self) -> bool:
        return (
            bool(self.url)
            and bool(self.anon_key)
            and "YOUR-PROJECT-REF" not in self.url
            and "YOUR_SUPABASE_ANON_KEY" not in self.anon_key
        )

    def _headers(self, *, use_user_token: bool = True, extra: dict[str, str] | None = None) -> dict[str, str]:
        bearer = self.access_token if (use_user_token and self.access_token) else self.anon_key
        headers = {
            "apikey": self.anon_key,
            "Authorization": f"Bearer {bearer}",
            "Content-Type": "application/json",
        }
        if extra:
            headers.update(extra)
        return headers

    @staticmethod
    def _error_msg(resp: httpx.Response) -> str:
        try:
            body = resp.json()
            return (
                body.get("msg")
                or body.get("error_description")
                or body.get("message")
                or body.get("error")
                or f"HTTP {resp.status_code}"
            )
        except Exception:
            return f"HTTP {resp.status_code}"

    # ── Auth ────────────────────────────────────────────────────────────────
    def sign_in(self, email: str, password: str) -> tuple[bool, dict[str, Any] | str]:
        try:
            resp = self._http.post(
                f"{self.url}/auth/v1/token?grant_type=password",
                headers=self._headers(use_user_token=False),
                json={"email": email, "password": password},
            )
            if resp.status_code >= 400:
                return False, self._error_msg(resp)
            data = resp.json()
            self.access_token = data.get("access_token", "")
            return True, data
        except httpx.HTTPError as exc:
            return False, f"Network error: {exc}"

    def sign_up(self, full_name: str, email: str, password: str) -> tuple[bool, dict[str, Any] | str]:
        try:
            resp = self._http.post(
                f"{self.url}/auth/v1/signup",
                headers=self._headers(use_user_token=False),
                json={"email": email, "password": password, "data": {"full_name": full_name}},
            )
            if resp.status_code >= 400:
                return False, self._error_msg(resp)
            data = resp.json()
            self.access_token = data.get("access_token", "")
            return True, data
        except httpx.HTTPError as exc:
            return False, f"Network error: {exc}"

    def send_password_reset(self, email: str) -> tuple[bool, str]:
        try:
            resp = self._http.post(
                f"{self.url}/auth/v1/recover",
                headers=self._headers(use_user_token=False),
                json={"email": email},
            )
            if resp.status_code >= 400:
                return False, self._error_msg(resp)
            return True, f"Password reset email sent to {email}."
        except httpx.HTTPError as exc:
            return False, f"Network error: {exc}"

    # ── Workers Table ───────────────────────────────────────────────────────
    def fetch_workers(self) -> tuple[bool, list[dict[str, Any]] | str]:
        try:
            resp = self._http.get(
                f"{self.url}/rest/v1/workers?select=*&order=created_at.desc",
                headers=self._headers(),
            )
            if resp.status_code >= 400:
                return False, self._error_msg(resp)
            rows = resp.json()
            return True, [self._normalize_row(r) for r in rows]
        except httpx.HTTPError as exc:
            return False, f"Network error: {exc}"

    def insert_worker(self, payload: dict[str, Any]) -> tuple[bool, dict[str, Any] | str]:
        try:
            resp = self._http.post(
                f"{self.url}/rest/v1/workers",
                headers=self._headers(extra={"Prefer": "return=representation"}),
                json=payload,
            )
            if resp.status_code >= 400:
                return False, self._error_msg(resp)
            rows = resp.json()
            if isinstance(rows, list) and rows:
                return True, self._normalize_row(rows[0])
            return True, self._normalize_row(payload)
        except httpx.HTTPError as exc:
            return False, f"Network error: {exc}"

    # ── Storage ─────────────────────────────────────────────────────────────
    def upload_file(self, bucket: str, remote_path: str, local_path: str) -> str:
        """Upload a local file to Supabase Storage and return its public URL (or empty string)."""
        src = Path(local_path)
        if not self.is_configured or not src.is_file():
            return ""
        mime, _ = mimetypes.guess_type(src.name)
        headers = {
            "apikey": self.anon_key,
            "Authorization": f"Bearer {self.access_token or self.anon_key}",
            "Content-Type": mime or "application/octet-stream",
            "x-upsert": "true",
        }
        try:
            resp = self._http.post(
                f"{self.url}/storage/v1/object/{bucket}/{remote_path}",
                headers=headers,
                content=src.read_bytes(),
            )
            if resp.status_code < 400:
                return f"{self.url}/storage/v1/object/public/{bucket}/{remote_path}"
        except httpx.HTTPError:
            pass
        return ""

    @staticmethod
    def _normalize_row(row: dict[str, Any]) -> dict[str, Any]:
        """Convert Supabase DB row to the app's unified worker dictionary format."""
        name_i18n = row.get("name_i18n") or {}
        trade_i18n = row.get("trade_i18n") or {}
        loc_i18n = row.get("location_i18n") or {}
        return {
            "id": str(row.get("id", "")),
            "name": name_i18n if name_i18n else row.get("name", ""),
            "trade": trade_i18n if trade_i18n else row.get("trade", ""),
            "location": loc_i18n if loc_i18n else row.get("location", ""),
            "category": row.get("category", "Electrician"),
            "experience": int(row.get("experience", 1)),
            "hourly_rate": int(row.get("hourly_rate", 300)),
            "rating": float(row.get("rating", 5.0)),
            "jobs_completed": int(row.get("jobs_completed", 1)),
            "available": bool(row.get("available", True)),
            "phone": row.get("phone", ""),
            "alt_phone": row.get("alt_phone", ""),
            "radius_km": int(row.get("radius_km", 10)),
            "skills": row.get("skills") or [],
            "verified": bool(row.get("verified", False)),
            "bio": row.get("bio", ""),
            "avatar_url": row.get("avatar_url", ""),
            "id_proof_url": row.get("id_proof_url", ""),
        }
