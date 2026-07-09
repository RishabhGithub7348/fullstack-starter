"""Global service + repository registry. Controllers access everything through
`providers` — a single import, no per-request wiring.

To add a feature: create its repo + service, then register both here. Nothing
else in the app imports concrete repos/services directly.
"""

from app.repositories.auth_providers.auth_providers_repo import AuthProvidersRepo
from app.repositories.email_verifications.email_verifications_repo import EmailVerificationsRepo
from app.repositories.sessions.sessions_repo import SessionsRepo
from app.repositories.users.users_repo import UsersRepo
from app.services.auth.auth_serv import AuthService
from app.services.jwt.jwt_serv import JwtService
from app.services.session.session_serv import SessionService


class _Providers:
    # Repositories
    UsersRepo = UsersRepo()
    SessionsRepo = SessionsRepo()
    AuthProvidersRepo = AuthProvidersRepo()
    EmailVerificationsRepo = EmailVerificationsRepo()

    # Services
    Auth = AuthService()
    Jwt = JwtService()
    Sessions = SessionService()


providers = _Providers()
