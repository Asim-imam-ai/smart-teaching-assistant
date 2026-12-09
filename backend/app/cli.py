"""Operator-only CLI; these privileged actions are intentionally not public APIs."""
import argparse
import asyncio
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

from app.core.config import BACKEND_ROOT, get_settings
from app.db.repositories.user_repository import UserRepository
from app.db.session import get_session_factory


def generate_keys(force: bool = False) -> None:
    config = get_settings()
    private_path = Path(config.jwt_private_key_path)
    public_path = Path(config.jwt_public_key_path)
    if not private_path.is_absolute():
        private_path = BACKEND_ROOT / private_path
    if not public_path.is_absolute():
        public_path = BACKEND_ROOT / public_path
    if not force and (private_path.exists() or public_path.exists()):
        raise SystemExit("Key files exist. Refusing overwrite (rotation invalidates current tokens).")
    private_path.parent.mkdir(parents=True, exist_ok=True)
    public_path.parent.mkdir(parents=True, exist_ok=True)
    key = rsa.generate_private_key(public_exponent=65537, key_size=3072)
    private_path.write_bytes(key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    ))
    public_path.write_bytes(key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    ))
    try:
        private_path.chmod(0o600)
    except OSError:
        pass
    print(f"Generated {private_path} and {public_path}; never commit the private key.")


async def promote_admin(email: str) -> None:
    async with get_session_factory()() as session:
        user = await UserRepository(session).get_by_email(email.lower())
        if user is None:
            raise SystemExit("Account not found. Register before promoting.")
        user.platform_role = "admin"
        await session.commit()
        print(f"Promoted {email.lower()} to platform administrator.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Local operator administration")
    sub = parser.add_subparsers(dest="action", required=True)
    generate = sub.add_parser("generate-keys")
    generate.add_argument("--force", action="store_true", help="Rotate keys; invalidates all existing access tokens")
    promote = sub.add_parser("promote-admin")
    promote.add_argument("--email", required=True)
    args = parser.parse_args()
    if args.action == "generate-keys":
        generate_keys(force=args.force)
    elif args.action == "promote-admin":
        asyncio.run(promote_admin(args.email))


if __name__ == "__main__":
    main()
