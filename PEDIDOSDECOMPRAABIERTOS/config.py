import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


ENV_FILE = (
    Path(__file__).resolve().parent.parent
    / "APUNTAR"
    / ".env"
)
load_dotenv(dotenv_path=ENV_FILE)


@dataclass(frozen=True)
class Settings:
    sql_server: str = os.getenv("SQL_SERVER", "").strip()
    sql_port: str = os.getenv("SQL_PORT", "").strip()
    sql_database: str = os.getenv("SQL_DATABASE", "").strip()
    sql_user: str = os.getenv("SQL_USER", "").strip()
    sql_password: str = os.getenv("SQL_PASSWORD", "").strip()
    sql_server_local: str = os.getenv("SQL_SERVER_LOCAL", "").strip()
    sql_port_local: str = os.getenv("SQL_PORT_LOCAL", "").strip()
    sql_database_local: str = os.getenv("SQL_DATABASE_LOCAL", "").strip()
    sql_user_local: str = os.getenv("SQL_USER_LOCAL", "").strip()
    sql_password_local: str = os.getenv("SQL_PASSWORD_LOCAL", "").strip()
    odbc_driver: str = os.getenv(
        "ODBC_DRIVER", "ODBC Driver 18 for SQL Server"
    ).strip()
    odbc_encrypt: str = os.getenv("ODBC_ENCRYPT", "yes").strip()
    odbc_trust_server_certificate: str = os.getenv(
        "ODBC_TRUST_SERVER_CERTIFICATE", "yes"
    ).strip()


settings = Settings()
