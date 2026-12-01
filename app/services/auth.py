import asyncio
from datetime import timedelta

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.core.exceptions import EmailAlreadyRegisteredError, InvalidCredentialsError
from app.core.security import (
    create_access_token,
    hash_password,
    verify_password,
)
from app.db.models import User, UserRole
from app.repositories.user import UserRepository


class AuthService:
    def __init__(self, session: AsyncSession, settings: Settings) -> None:
        self._users = UserRepository(session)
        self._session = session
        self._settings = settings

    async def register(self, email: str, password: str) -> User:
        password_hash = await asyncio.to_thread(hash_password, password)
        try:
            async with self._session.begin_nested():
                return await self._users.create(
                    email=_normalize_email(email),
                    password_hash=password_hash,
                    role=UserRole.CUSTOMER,
                )
        except IntegrityError as exc:
            raise EmailAlreadyRegisteredError from exc

    async def authenticate(self, email: str, password: str) -> User:
        user = await self._users.get_by_email(_normalize_email(email))
        valid = await asyncio.to_thread(
            verify_password, password, user.password_hash if user else None
        )
        if user is None or not valid:
            raise InvalidCredentialsError
        return user

    async def login(self, email: str, password: str) -> str:
        user = await self.authenticate(email=email, password=password)
        return create_access_token(
            user.id,
            secret_key=self._settings.jwt_secret_key.get_secret_value(),
            algorithm=self._settings.jwt_algorithm,
            expires_delta=timedelta(minutes=self._settings.access_token_expire_minutes),
        )


def _normalize_email(email: str) -> str:
    return email.strip().lower()
