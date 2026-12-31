import snowflake.connector
from dbt.cli.main import dbtRunner
from dotenv import load_dotenv

load_dotenv()

original_connect = snowflake.connector.connect

mfa_code = None
mfa_code_used = False


def connect_with_mfa(*args, **kwargs):
    global mfa_code, mfa_code_used

    if kwargs.get("authenticator") == "username_password_mfa":

        if not mfa_code_used:
            mfa_code = input(
                "Enter your current 6-digit MFA code: "
            ).strip()

            mfa_code_used = True

        kwargs["password"] = kwargs.get("password")
        kwargs["passcode"] = mfa_code
        kwargs["passcode_in_password"] = False
        kwargs["client_store_temporary_credential"] = True

    return original_connect(*args, **kwargs)


snowflake.connector.connect = connect_with_mfa

try:
    dbt = dbtRunner()

    result = dbt.invoke([
        "build",
        "--project-dir",
        "gold_analytics",
        "--select",
        "+gold_analytics.marts.mart_gold_analytics"
    ])

    if result.success:
        print("\nGold analytics models built successfully!")
    else:
        print("\ndbt build failed. Check the output above.")
        raise SystemExit(1)

finally:
    snowflake.connector.connect = original_connect