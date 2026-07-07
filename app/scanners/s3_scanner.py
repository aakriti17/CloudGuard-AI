from app.aws_connection import s3
from app.utils.risk_calculator import calculate_risk
from app.utils.report_generator import save_report
from app.utils.pdf_report import generate_pdf
from botocore.exceptions import ClientError


# -----------------------------
# Security Check Functions
# -----------------------------

def check_public_access(bucket_name):
    try:
        s3.get_public_access_block(Bucket=bucket_name)
        return True
    except ClientError:
        return False


def check_encryption(bucket_name):
    try:
        s3.get_bucket_encryption(Bucket=bucket_name)
        return True
    except ClientError:
        return False


def check_versioning(bucket_name):
    try:
        response = s3.get_bucket_versioning(Bucket=bucket_name)
        return response.get("Status") == "Enabled"
    except ClientError:
        return False


def check_logging(bucket_name):
    try:
        response = s3.get_bucket_logging(Bucket=bucket_name)
        return "LoggingEnabled" in response
    except ClientError:
        return False


# -----------------------------
# Terminal Scanner
# -----------------------------

def list_buckets():
    try:
        response = s3.list_buckets()

        print("\n========== S3 BUCKETS ==========")

        buckets = response["Buckets"]

        if not buckets:
            print("No S3 buckets found.")
            return

        all_reports = []

        for bucket in buckets:

            bucket_name = bucket["Name"]

            print(f"\nBucket Name : {bucket_name}")

            # Security Checks
            public_access = check_public_access(bucket_name)
            encryption = check_encryption(bucket_name)
            versioning = check_versioning(bucket_name)
            logging = check_logging(bucket_name)

            # Display Results
            print(f"Public Access Block : {'Enabled ✅' if public_access else 'Disabled ❌'}")
            print(f"Encryption         : {'Enabled ✅' if encryption else 'Disabled ❌'}")
            print(f"Versioning         : {'Enabled ✅' if versioning else 'Disabled ❌'}")
            print(f"Logging            : {'Enabled ✅' if logging else 'Disabled ❌'}")

            # Risk Assessment
            score, severity, recommendations = calculate_risk(
                public_access,
                encryption,
                versioning,
                logging
            )

            print("\n========== Risk Assessment ==========")
            print(f"Risk Score : {score}/100")
            print(f"Severity   : {severity}")

            print("\nRecommendations:")

            if recommendations:
                for recommendation in recommendations:
                    print(f"• {recommendation}")
            else:
                print("• No security issues found.")

            print("=====================================")

            bucket_report = {
                "bucket_name": bucket_name,
                "public_access": public_access,
                "encryption": encryption,
                "versioning": versioning,
                "logging": logging,
                "risk_score": score,
                "severity": severity,
                "recommendations": recommendations
            }

            all_reports.append(bucket_report)

        # Save Reports
        save_report(all_reports)
        generate_pdf(all_reports)

    except Exception as e:
        print("Error:", e)


# -----------------------------
# Flask Dashboard Data
# -----------------------------

def get_s3_data():
    try:
        response = s3.list_buckets()

        buckets_data = []

        for bucket in response["Buckets"]:

            bucket_name = bucket["Name"]

            public_access = check_public_access(bucket_name)
            encryption = check_encryption(bucket_name)
            versioning = check_versioning(bucket_name)
            logging = check_logging(bucket_name)

            score, severity, recommendations = calculate_risk(
                public_access,
                encryption,
                versioning,
                logging
            )

            buckets_data.append({
                "name": bucket_name,
                "public_access": public_access,
                "encryption": encryption,
                "versioning": versioning,
                "logging": logging,
                "score": score,
                "severity": severity,
                "recommendations": recommendations
            })

        return buckets_data

    except Exception as e:
        print("Error:", e)
        return []