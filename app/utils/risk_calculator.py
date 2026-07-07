def calculate_risk(public_access, encryption, versioning, logging):
    score = 0
    recommendations = []

    if not public_access:
        score += 40
        recommendations.append(
            "Enable S3 Public Access Block."
        )

    if not encryption:
        score += 30
        recommendations.append(
            "Enable Server-Side Encryption."
        )

    if not versioning:
        score += 20
        recommendations.append(
            "Enable S3 Versioning."
        )

    if not logging:
        score += 10
        recommendations.append(
            "Enable S3 Server Access Logging."
        )

    if score <= 20:
        severity = "LOW"
    elif score <= 50:
        severity = "MEDIUM"
    else:
        severity = "HIGH"

    return score, severity, recommendations