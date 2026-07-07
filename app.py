from flask import (
    Flask,
    render_template,
    redirect,
    url_for,
    send_from_directory
)

import os

from app.scanners.s3_scanner import get_s3_data
from app.scanners.ec2_scanner import get_ec2_data
from app.scanners.iam_scanner import get_iam_users

app = Flask(__name__)


def load_dashboard_data():

    # ---------------- S3 ----------------

    buckets = get_s3_data()

    total_buckets = len(buckets)

    secure_buckets = sum(
        1 for bucket in buckets
        if bucket["score"] == 100
    )

    risky_buckets = total_buckets - secure_buckets

    if total_buckets:

        overall_score = (
            sum(bucket["score"] for bucket in buckets)
            // total_buckets
        )

    else:

        overall_score = 0

    # ---------------- EC2 ----------------

    instances = get_ec2_data()

    total_instances = len(instances)

    # ---------------- IAM ----------------

    users = get_iam_users()

    total_users = len(users)

    return {

        "buckets": buckets,

        "total_buckets": total_buckets,

        "secure_buckets": secure_buckets,

        "risky_buckets": risky_buckets,

        "overall_score": overall_score,

        "total_instances": total_instances,

        "total_users": total_users

    }


@app.route("/")
def home():

    data = load_dashboard_data()

    return render_template(
        "index.html",
        **data
    )


@app.route("/scan")
def run_scan():

    return redirect(
        url_for("home")
    )


@app.route("/s3")
def s3_page():

    buckets = get_s3_data()

    return render_template(
        "s3.html",
        buckets=buckets
    )


@app.route("/iam")
def iam_page():

    users = get_iam_users()

    return render_template(
        "iam.html",
        users=users
    )


@app.route("/ec2")
def ec2_page():

    instances = get_ec2_data()

    total_instances = len(instances)

    running_instances = sum(
        1 for instance in instances
        if instance["state"] == "running"
    )

    stopped_instances = sum(
        1 for instance in instances
        if instance["state"] == "stopped"
    )

    public_instances = sum(
        1 for instance in instances
        if instance["public_ip"] != "N/A"
    )

    return render_template(

        "ec2.html",

        instances=instances,

        total_instances=total_instances,

        running_instances=running_instances,

        stopped_instances=stopped_instances,

        public_instances=public_instances

    )


@app.route("/download/pdf")
def download_pdf():

    reports_folder = "reports"

    pdf_files = [

        file

        for file in os.listdir(reports_folder)

        if file.endswith(".pdf")

    ]

    if not pdf_files:

        return "No PDF report found."

    latest_pdf = max(

        pdf_files,

        key=lambda file: os.path.getctime(
            os.path.join(
                reports_folder,
                file
            )
        )

    )

    return send_from_directory(

        reports_folder,

        latest_pdf,

        as_attachment=True

    )


@app.route("/download/json")
def download_json():

    reports_folder = "reports"

    json_files = [

        file

        for file in os.listdir(reports_folder)

        if file.endswith(".json")

    ]

    if not json_files:

        return "No JSON report found."

    latest_json = max(

        json_files,

        key=lambda file: os.path.getctime(
            os.path.join(
                reports_folder,
                file
            )
        )

    )

    return send_from_directory(

        reports_folder,

        latest_json,

        as_attachment=True

    )


if __name__ == "__main__":

    app.run(debug=True)