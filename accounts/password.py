from importlib.util import find_spec


def _get_bcrypt():
    if not find_spec("bcrypt"):
        raise RuntimeError("bcrypt package is required for password verification and hashing.")
    import bcrypt

    return bcrypt


def hash_password(raw_password: str) -> str:
    """Hash password with bcrypt ($2b$10$...) compatible with Next.js bcryptjs."""
    bcrypt = _get_bcrypt()
    hashed = bcrypt.hashpw(raw_password.encode("utf-8"), bcrypt.gensalt(rounds=10))
    return hashed.decode("utf-8")


def verify_password(raw_password: str, stored_hash: str) -> bool:
    """Verify raw password against bcrypt ($2a$/$2b$/$2y$) hashes stored in public.users."""
    if not raw_password or not stored_hash:
        return False
    bcrypt = _get_bcrypt()
    try:
        return bcrypt.checkpw(raw_password.encode("utf-8"), stored_hash.encode("utf-8"))
    except ValueError:
        return False
