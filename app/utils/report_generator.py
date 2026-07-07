import json
import os
from datetime import datetime


def save_report(report_data):

    # Create reports folder if it doesn't exist
    os.makedirs("reports", exist_ok=True)

    # Generate timestamp
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

    # Create unique filename
    file_path = f"reports/report_{timestamp}.json"

    # Save report
    with open(file_path, "w") as file:
        json.dump(report_data, file, indent=4)

    print(f"\n✅ Report saved successfully: {file_path}")