"""Application state with Supabase cloud sync and local JSON fallback."""

from __future__ import annotations

import copy
import json
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from i18n import DEFAULT_WORKERS
from supabase_client import SupabaseClient

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
WORKERS_FILE = DATA_DIR / "workers.json"


@dataclass
class AppState:
    lang: str = "en"
    current_user_id: str = ""
    current_user_email: str = ""
    current_user_name: str = ""
    selected_role: str = "worker"  # "worker" or "dashboard"
    status_filter: str = "all"  # "all", "available", "unavailable"
    search_query: str = ""
    selected_worker_id: str | None = None
    workers: list[dict] = field(default_factory=list)
    db: SupabaseClient = field(default_factory=SupabaseClient)
    last_sync_source: str = "local"
    notifications: list[str] = field(
        default_factory=lambda: [
            "Ramesh Kumar is now Available in Brodipet, Guntur.",
            "Venkatesh Rao received a 4.9★ rating on AC Service.",
            "Welcome to Work Connect Live Radar!",
        ]
    )
    navigate: Callable[[str], None] | None = None

    @property
    def is_cloud_enabled(self) -> bool:
        return self.db.is_configured

    def sign_in(self, email: str, password: str) -> tuple[bool, str]:
        """Authenticate via Supabase if configured, else local demo mode."""
        if not self.is_cloud_enabled:
            self.current_user_email = email or "demo@workconnect.in"
            self.current_user_name = self.current_user_email.split("@")[0].title()
            return True, "Signed in (Local Demo Mode — add .env for Supabase)"

        ok, res = self.db.sign_in(email, password)
        if not ok:
            return False, str(res)
        user = res.get("user") or {}
        meta = user.get("user_metadata") or {}
        self.current_user_id = str(user.get("id", ""))
        self.current_user_email = user.get("email") or email
        self.current_user_name = meta.get("full_name") or email.split("@")[0].title()
        return True, f"Welcome back, {self.current_user_name}!"

    def sign_up(self, full_name: str, email: str, password: str) -> tuple[bool, str]:
        """Register user via Supabase Auth if configured, else local demo mode."""
        if not self.is_cloud_enabled:
            self.current_user_name = full_name
            self.current_user_email = email
            return True, f"Account created for {full_name} (Local Demo Mode)"

        ok, res = self.db.sign_up(full_name, email, password)
        if not ok:
            return False, str(res)
        user = res.get("user") or {}
        self.current_user_id = str(user.get("id", ""))
        self.current_user_email = user.get("email") or email
        self.current_user_name = full_name
        if not res.get("access_token"):
            return True, f"Account created! Check {email} to confirm, then continue."
        return True, f"Account created for {full_name}!"

    def reset_password(self, email: str) -> tuple[bool, str]:
        """Send password recovery email via Supabase if configured."""
        if not self.is_cloud_enabled:
            return True, f"5-digit verification code sent to {email} (Demo Mode)."
        return self.db.send_password_reset(email)

    def load_workers(self) -> None:
        """Fetch workers from Supabase if configured, falling back to local JSON cache."""
        if self.is_cloud_enabled:
            ok, result = self.db.fetch_workers()
            if ok and isinstance(result, list) and result:
                self.workers = result
                self.last_sync_source = "supabase"
                self.save_workers()
                return

        if WORKERS_FILE.exists():
            try:
                loaded = json.loads(WORKERS_FILE.read_text(encoding="utf-8"))
                if isinstance(loaded, list) and loaded:
                    self.workers = loaded
                    self.last_sync_source = "local"
                    return
            except (json.JSONDecodeError, OSError):
                pass
        self.workers = copy.deepcopy(DEFAULT_WORKERS)
        self.last_sync_source = "local"
        self.save_workers()

    def save_workers(self) -> None:
        """Persist worker profiles to local JSON cache."""
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        WORKERS_FILE.write_text(
            json.dumps(self.workers, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    def add_worker(
        self,
        *,
        name: str,
        phone: str,
        alt_phone: str,
        category: str,
        skills: list[str],
        experience: int,
        hourly_rate: int,
        locality: str,
        radius_km: int,
        available: bool,
        bio: str,
        id_uploaded: bool,
        avatar_path: str = "",
        id_proof_path: str = "",
    ) -> dict:
        """Save worker to Supabase (plus Storage uploads) when configured, and local cache."""
        clean_name = name.strip()
        clean_loc = locality.strip()
        clean_bio = bio.strip() or (
            f"Certified {category.lower()} with {experience} years of experience in {clean_loc}."
        )
        skill_list = skills or [category]
        trade_text = f"{category} • {experience} yrs exp"

        if self.is_cloud_enabled:
            slug = uuid.uuid4().hex[:10]
            avatar_url = (
                self.db.upload_file("worker-docs", f"avatars/{slug}_{Path(avatar_path).name}", avatar_path)
                if avatar_path
                else ""
            )
            id_proof_url = (
                self.db.upload_file("worker-docs", f"ids/{slug}_{Path(id_proof_path).name}", id_proof_path)
                if id_proof_path
                else ""
            )
            payload: dict = {
                "name": clean_name,
                "trade": trade_text,
                "category": category,
                "experience": experience,
                "hourly_rate": hourly_rate,
                "location": clean_loc,
                "radius_km": radius_km,
                "available": available,
                "rating": 5.0,
                "jobs_completed": 1,
                "phone": phone.strip(),
                "alt_phone": alt_phone.strip(),
                "skills": skill_list,
                "verified": id_uploaded or bool(id_proof_url),
                "bio": clean_bio,
                "avatar_url": avatar_url,
                "id_proof_url": id_proof_url,
            }
            if self.current_user_id:
                payload["user_id"] = self.current_user_id
            ok, saved = self.db.insert_worker(payload)
            if ok and isinstance(saved, dict):
                self.workers.insert(0, saved)
                self.last_sync_source = "supabase"
                self.save_workers()
                self.notifications.insert(
                    0, f"New worker registered: {clean_name} ({category}) in {clean_loc}."
                )
                return saved

        worker = {
            "id": f"w{len(self.workers) + 1}",
            "name": clean_name,
            "trade": trade_text,
            "location": clean_loc,
            "category": category,
            "experience": experience,
            "hourly_rate": hourly_rate,
            "rating": 5.0,
            "jobs_completed": 1,
            "available": available,
            "phone": phone.strip(),
            "alt_phone": alt_phone.strip(),
            "radius_km": radius_km,
            "skills": skill_list,
            "verified": id_uploaded,
            "avatar_path": avatar_path,
            "id_proof_path": id_proof_path,
            "bio": clean_bio,
        }
        self.workers.insert(0, worker)
        self.save_workers()
        self.notifications.insert(
            0, f"New worker registered: {clean_name} ({category}) in {clean_loc}."
        )
        return worker

    def get_worker(self, worker_id: str | None) -> dict | None:
        """Find worker by ID."""
        if not worker_id:
            return None
        for worker in self.workers:
            if worker.get("id") == worker_id:
                return worker
        return None
