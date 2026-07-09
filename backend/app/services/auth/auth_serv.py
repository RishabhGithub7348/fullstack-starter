"""Auth business logic. Controllers stay thin; all rules live here.

Note the `from app.providers.interface import providers` inside methods: it
avoids a circular import at module load (providers imports this service) while
still giving every method the global registry.
"""

from app.constants.auth_providers import AuthProviderCodes
from app.constants.user_status import UserStatus
from app.entities.auth_providers import AuthProviders
from app.entities.users import Users
from app.helpers.otp import generate_otp
from app.helpers.password import hash_password, verify_password
from app.models.error import AccountSuspendedError, AccountUsesOAuth, AuthenticationError, ValidationError
from app.services.auth.auth_serv_interface import AuthInterface
from sqlalchemy.ext.asyncio import AsyncSession


class AuthService(AuthInterface):
    async def signup_with_email(
        self, db: AsyncSession, email: str, password: str, first_name: str, last_name: str
    ) -> Users:
        from app.providers.interface import providers

        existing = await providers.UsersRepo.get_by_email(db, email)
        if existing:
            raise ValidationError("Email already registered")

        user = Users(
            provider_user_id=f"email_{email}",
            email=email,
            email_verified=False,
            full_name=f"{first_name} {last_name}".strip(),
            auth_provider=AuthProviderCodes.EMAIL,
            password_hash=hash_password(password),
        )
        user = await providers.UsersRepo.create(db, user)

        await providers.AuthProvidersRepo.create(db, AuthProviders(
            user_id=user.id,
            provider=AuthProviderCodes.EMAIL,
            provider_user_id=f"email_{email}",
            provider_email=email,
        ))
        return user

    async def send_verification_otp(self, db: AsyncSession, email: str) -> str:
        from app.providers.interface import providers
        code = generate_otp()
        await providers.EmailVerificationsRepo.create(db, email, code)
        return code

    async def verify_email_otp(self, db: AsyncSession, email: str, code: str) -> Users:
        from app.providers.interface import providers
        verification = await providers.EmailVerificationsRepo.get_valid(db, email, code)
        if not verification:
            raise AuthenticationError("Invalid or expired verification code")
        await providers.EmailVerificationsRepo.mark_used(db, verification.id)

        user = await providers.UsersRepo.get_by_email(db, email)
        if not user:
            raise AuthenticationError("User not found")
        await providers.UsersRepo.update(db, user.id, {"email_verified": True})
        return await providers.UsersRepo.get_by_id(db, user.id)

    async def login_with_email(self, db: AsyncSession, email: str, password: str) -> Users:
        from app.providers.interface import providers

        user = await providers.UsersRepo.get_by_email(db, email)
        if not user:
            raise AuthenticationError("Invalid email or password")
        if not user.password_hash:
            raise AccountUsesOAuth()
        if not verify_password(password, user.password_hash):
            raise AuthenticationError("Invalid email or password")
        if not self.is_user_active(user):
            raise AccountSuspendedError()
        return user

    async def check_email_state(self, db: AsyncSession, email: str) -> str:
        """Drives the multi-step login UI:
          not_found (register) | verify (exists, unverified) | password (verified)."""
        from app.providers.interface import providers
        user = await providers.UsersRepo.get_by_email(db, email)
        if not user or user.status == UserStatus.DELETED:
            return "not_found"
        if not user.email_verified:
            return "verify"
        return "password"

    async def resend_verification_otp(self, db: AsyncSession, email: str) -> None:
        """Send a fresh OTP only for an unverified email user. Silent no-op if the
        email is unknown OR already verified — so it can't enumerate accounts or
        spam verified users."""
        from app.providers.interface import providers
        from app.services.email.email_serv import send_otp_email

        user = await providers.UsersRepo.get_by_email(db, email)
        if not user or user.email_verified:
            return
        code = generate_otp()
        await providers.EmailVerificationsRepo.create(db, email, code)
        await send_otp_email(email, code)

    async def get_user_by_pid(self, db: AsyncSession, user_pid: str) -> Users | None:
        from app.providers.interface import providers
        return await providers.UsersRepo.get_by_pid(db, user_pid)

    def is_user_active(self, user: Users) -> bool:
        return user.status == UserStatus.ACTIVE
