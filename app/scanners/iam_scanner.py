from app.aws_connection import iam
from datetime import datetime, timezone
from botocore.exceptions import ClientError


def check_mfa(username):
    try:
        response = iam.list_mfa_devices(UserName=username)
        return len(response["MFADevices"]) > 0
    except Exception:
        return False


def check_access_keys(username):
    try:
        response = iam.list_access_keys(UserName=username)
        return response["AccessKeyMetadata"]
    except Exception:
        return []


def check_password_policy():
    try:
        response = iam.get_account_password_policy()

        policy = response["PasswordPolicy"]

        print("\n========== PASSWORD POLICY ==========")
        print(f"Minimum Length      : {policy['MinimumPasswordLength']}")
        print(f"Require Uppercase   : {policy['RequireUppercaseCharacters']}")
        print(f"Require Lowercase   : {policy['RequireLowercaseCharacters']}")
        print(f"Require Numbers     : {policy['RequireNumbers']}")
        print(f"Require Symbols     : {policy['RequireSymbols']}")

    except ClientError:
        print("\n========== PASSWORD POLICY ==========")
        print("No Password Policy Configured ❌")


def get_iam_users():
    """
    Returns all IAM users.
    Used by the Flask dashboard.
    """
    try:
        response = iam.list_users()
        return response["Users"]
    except Exception:
        return []


def get_iam_data():
    """
    Returns IAM user information for the web dashboard.
    """

    users = get_iam_users()

    iam_data = []

    for user in users:

        username = user["UserName"]

        mfa_enabled = check_mfa(username)

        keys = check_access_keys(username)

        key_count = len(keys)

        key_age = None
        key_rotation = "N/A"

        if keys:

            age = (
                datetime.now(timezone.utc)
                - keys[0]["CreateDate"]
            ).days

            key_age = age

            if age > 90:
                key_rotation = "Required"
            else:
                key_rotation = "OK"

        iam_data.append({

            "username": username,

            "mfa_enabled": mfa_enabled,

            "access_keys": key_count,

            "key_age": key_age,

            "key_rotation": key_rotation

        })

    return iam_data


def list_iam_users():

    try:

        users = get_iam_users()

        print("\n========== IAM USERS ==========")

        if not users:
            print("No IAM users found.")
            return

        for user in users:

            username = user["UserName"]

            print(f"\nUser Name : {username}")

            if check_mfa(username):
                print("MFA Enabled : Yes ✅")
            else:
                print("MFA Enabled : No ❌")

            keys = check_access_keys(username)

            print(f"Access Keys : {len(keys)}")

            if keys:

                for key in keys:

                    age = (
                        datetime.now(timezone.utc)
                        - key["CreateDate"]
                    ).days

                    print(f"Key Age : {age} days")

                    if age > 90:
                        print("Key Rotation : Required ❌")
                    else:
                        print("Key Rotation : OK ✅")

        check_password_policy()

    except Exception as e:

        print("Error:", e)