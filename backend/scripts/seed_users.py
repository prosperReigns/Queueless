"""Seed default login users for admin, merchant, and customer roles.

Usage:
    python scripts/seed_users.py

Optional environment overrides:
    SEED_ADMIN_EMAIL
    SEED_ADMIN_PASSWORD
    SEED_MERCHANT_EMAIL
    SEED_MERCHANT_PASSWORD
    SEED_CUSTOMER_EMAIL
    SEED_CUSTOMER_PASSWORD
"""

from __future__ import annotations

import os
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import List, Tuple

from sqlalchemy import select

# Ensure project root is importable when running `python scripts/seed_users.py`.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Import all models to populate SQLAlchemy's class registry for string relationships.
import app.db.models  # noqa: F401
from app.core.security import get_password_hash
from app.db.session import SessionLocal
from app.models.user import User, UserRole


@dataclass
class SeedUser:
    email: str
    password: str
    role: UserRole
    is_active: bool = True


def _env_or_default(name: str, default: str) -> str:
    value = os.getenv(name, default)
    normalized = value.strip()
    return normalized or default


def _seed_defaults() -> List[SeedUser]:
    return [
        SeedUser(
            email=_env_or_default("SEED_ADMIN_EMAIL", "admin@example.com"),
            password=_env_or_default("SEED_ADMIN_PASSWORD", "Admin123"),
            role=UserRole.ADMIN,
        ),
        SeedUser(
            email=_env_or_default("SEED_MERCHANT_EMAIL", "merchant@example.com"),
            password=_env_or_default("SEED_MERCHANT_PASSWORD", "Merchant123"),
            role=UserRole.MERCHANT,
        ),
        SeedUser(
            email=_env_or_default("SEED_CUSTOMER_EMAIL", "customer@example.com"),
            password=_env_or_default("SEED_CUSTOMER_PASSWORD", "Customer123"),
            role=UserRole.CUSTOMER,
        ),
    ]


def _upsert_user(seed_user: SeedUser) -> Tuple[User, str]:
    email = seed_user.email.lower()

    with SessionLocal() as db:
        existing = db.scalar(select(User).where(User.email == email))
        password_hash = get_password_hash(seed_user.password)

        if existing is None:
            user = User(
                email=email,
                password_hash=password_hash,
                role=seed_user.role,
                is_active=seed_user.is_active,
            )
            db.add(user)
            db.commit()
            db.refresh(user)
            return user, "created"

        existing.password_hash = password_hash
        existing.role = seed_user.role
        existing.is_active = seed_user.is_active
        db.add(existing)
        db.commit()
        db.refresh(existing)
        return existing, "updated"


def main() -> None:
    seed_users = _seed_defaults()

    print("Seeding login users...")
    for seed_user in seed_users:
        user, action = _upsert_user(seed_user)
        print(
            f"- {action}: role={user.role.value} email={user.email} active={user.is_active} "
            f"password={seed_user.password}"
        )

    print("Done.")


if __name__ == "__main__":
    main()
