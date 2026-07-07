from app.aws_connection import ec2


def check_security_group(group_id):

    response = ec2.describe_security_groups(
        GroupIds=[group_id]
    )

    ssh_open = False
    rdp_open = False

    permissions = response["SecurityGroups"][0]["IpPermissions"]

    for permission in permissions:

        from_port = permission.get("FromPort")
        ip_ranges = permission.get("IpRanges", [])

        for ip in ip_ranges:

            if ip.get("CidrIp") == "0.0.0.0/0":

                if from_port == 22:
                    ssh_open = True

                if from_port == 3389:
                    rdp_open = True

    return ssh_open, rdp_open


def calculate_ec2_risk(public_ip, ssh_open, rdp_open):

    score = 100

    recommendations = []

    if public_ip != "N/A":

        score -= 20

        recommendations.append(
            "Avoid assigning a Public IP unless necessary."
        )

    if ssh_open:

        score -= 40

        recommendations.append(
            "Restrict SSH (22) access."
        )

    if rdp_open:

        score -= 40

        recommendations.append(
            "Restrict RDP (3389) access."
        )

    if score >= 80:
        severity = "LOW"

    elif score >= 50:
        severity = "MEDIUM"

    else:
        severity = "HIGH"

    return score, severity, recommendations


def get_ec2_data():

    instances_data = []

    response = ec2.describe_instances()

    reservations = response["Reservations"]

    for reservation in reservations:

        for instance in reservation["Instances"]:

            instance_name = "N/A"

            if "Tags" in instance:

                for tag in instance["Tags"]:

                    if tag["Key"] == "Name":
                        instance_name = tag["Value"]

            instance_id = instance["InstanceId"]

            state = instance["State"]["Name"]

            instance_type = instance["InstanceType"]

            public_ip = instance.get(
                "PublicIpAddress",
                "N/A"
            )

            private_ip = instance.get(
                "PrivateIpAddress",
                "N/A"
            )

            security_groups = []

            ssh_open = False

            rdp_open = False

            for sg in instance["SecurityGroups"]:

                security_groups.append(
                    sg["GroupName"]
                )

                ssh, rdp = check_security_group(
                    sg["GroupId"]
                )

                if ssh:
                    ssh_open = True

                if rdp:
                    rdp_open = True

            score, severity, recommendations = calculate_ec2_risk(
                public_ip,
                ssh_open,
                rdp_open
            )

            instances_data.append({

                "name": instance_name,

                "instance_id": instance_id,

                "state": state,

                "instance_type": instance_type,

                "public_ip": public_ip,

                "private_ip": private_ip,

                "security_groups": security_groups,

                "ssh_open": ssh_open,

                "rdp_open": rdp_open,

                "score": score,

                "severity": severity,

                "recommendations": recommendations

            })

    return instances_data