"""User roles — the permission level of an account."""


class UserRole:
    ADMIN = "admin"    # full access, incl. any admin-only features you add
    MEMBER = "member"  # standard user

    ALL = (ADMIN, MEMBER)
