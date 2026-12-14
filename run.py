"""Run Flask, initialize local storage, manage counselor accounts, or smoke-test."""
import argparse
import secrets
from getpass import getpass
from pathlib import Path
from tempfile import TemporaryDirectory

from werkzeug.security import generate_password_hash

from app import create_app
from app.config import ROOT, server_port
from app.database import init_db, upsert_counselor


def setup():
    instance = ROOT / "instance"
    instance.mkdir(exist_ok=True)
    secret = instance / "secret.key"
    if not secret.exists():
        with secret.open("x", encoding="utf-8") as stream:
            stream.write(secrets.token_hex(32))
        secret.chmod(0o600)
    with create_app().app_context():
        init_db()
    print("Mindly siap. Jalankan python run.py; screening memerlukan artefak model tepercaya.")


def create_counselor():
    setup()
    username = input("Username konselor: ").strip()
    if not username:
        print("Gagal: Username tidak boleh kosong.")
        return
    password = getpass("Password konselor (minimal 8 karakter): ")
    if len(password) < 8:
        print("Gagal: Password minimal 8 karakter.")
        return
    confirm = getpass("Ulangi password: ")
    if password != confirm:
        print("Gagal: Konfirmasi password tidak cocok.")
        return

    with create_app().app_context():
        upsert_counselor(username, generate_password_hash(password))
    print(f"Berhasil! Akun konselor '{username}' siap digunakan untuk login.")


def smoke_test():
    with TemporaryDirectory() as directory:
        app = create_app(
            {
                "TESTING": True,
                "SECRET_KEY": "smoke-only-secret",
                "DATABASE": str(Path(directory) / "smoke.sqlite"),
            }
        )
        with app.app_context():
            init_db()
        client = app.test_client()
        for route in ("/", "/screening", "/login", "/health"):
            assert client.get(route).status_code == 200, route
        assert client.get("/prioritas").status_code == 401
        assert client.post("/screening", json={}).status_code == 400
        print("Smoke PASS: startup, empat rute publik, otorisasi, penolakan tanpa CSRF.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Mindly local tools")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--setup", action="store_true")
    mode.add_argument("--create-counselor", action="store_true")
    mode.add_argument("--smoke-test", action="store_true")
    args = parser.parse_args()
    if args.setup:
        setup()
    elif args.create_counselor:
        create_counselor()
    elif args.smoke_test:
        smoke_test()
    else:
        app = create_app()
        try:
            port = server_port()
        except ValueError as error:
            parser.error(str(error))
        app.run(host="127.0.0.1", port=port, debug=False)
else:
    app = create_app()
