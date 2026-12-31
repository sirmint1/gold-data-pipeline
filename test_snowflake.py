
# import os
# import getpass
# import snowflake.connector
# from dotenv import load_dotenv

# load_dotenv()

# # Request MFA code
# passcode = input("Enter your Snowflake MFA code: ")

# # Connect to Snowflake
# conn = snowflake.connector.connect(
#     account=os.getenv("SNOWFLAKE_ACCOUNT"),
#     user=os.getenv("SNOWFLAKE_USER"),
#     password=os.getenv("SNOWFLAKE_PASSWORD"),
#     passcode=passcode,
#     warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
#     database=os.getenv("SNOWFLAKE_DATABASE"),
#     schema=os.getenv("SNOWFLAKE_SCHEMA"),
#     role=os.getenv("SNOWFLAKE_ROLE")
# )

# print("Successfully connected to Snowflake!")

# conn.close()

from pathlib import Path
import yaml
import snowflake.connector

# Read credentials from dbt profile
profile_path = Path.home() / ".dbt" / "profiles.yml"

with open(profile_path, "r") as file:
    profiles = yaml.safe_load(file)

config = profiles["gold_analytics"]["outputs"]["dev"]

mfa_code = input("Enter your current 6-digit MFA code: ").strip()

conn = snowflake.connector.connect(
    account=config["account"],
    user=config["user"],
    password=config["password"],
    authenticator="username_password_mfa",
    passcode=mfa_code,
    role=config["role"],
    warehouse=config["warehouse"],
    database=config["database"],
    schema=config["schema"],
)

print("Successfully connected to Snowflake!")
conn.close()