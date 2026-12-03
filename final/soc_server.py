from mcp.server.fastmcp import FastMCP
from collections import Counter
from pathlib import Path
import json

mcp = FastMCP("SOC Security Agent")

LOG_FILE = Path(__file__).parent / "security_logs.json"

def load_logs():
    return json.loads(LOG_FILE.read_text())

@mcp.tool()
def detect_brute_force(threshold: int = 5) -> dict:
    """Detect source IP addresses with repeated failed login attempts."""
    logs = load_logs()
    failures = Counter(
        log["ip"] for log in logs
        if log["status"] == "failed"
    )

    threats = [
        {"ip": ip, "failed_attempts": count,
         "severity": "HIGH"}
        for ip, count in failures.items()
        if count >= threshold
    ]

    return {"brute_force_alerts": threats}

@mcp.tool()
def detect_suspicious_logins() -> dict:
    """Identify successful logins following repeated failures for the same IP and account."""
    failures = Counter()
    alerts = []

    for log in load_logs():
        key = (log["ip"], log["user"])

        if log["status"] == "failed":
            failures[key] += 1

        elif log["status"] == "success":
            if failures[key] >= 5:
                alerts.append({
                    "ip": log["ip"],
                    "user": log["user"],
                    "previous_failures": failures[key],
                    "severity": "CRITICAL"
                })
            failures[key] = 0

    return {"suspicious_logins": alerts}

@mcp.tool()
def recommend_response(severity: str) -> dict:
    """Recommend defensive incident response actions based on threat severity."""
    actions = {
        "CRITICAL": [
            "Escalate to incident response team",
            "Investigate potentially compromised account",
            "Revoke suspicious sessions after approval",
            "Preserve security logs"
        ],
        "HIGH": [
            "Investigate source IP",
            "Review authentication activity",
            "Consider temporary IP blocking",
            "Enforce multifactor authentication"
        ],
        "MEDIUM": [
            "Increase monitoring",
            "Review related security alerts"
        ],
        "LOW": [
            "Document activity",
            "Continue routine monitoring"
        ]
    }

    return {
        "severity": severity.upper(),
        "recommended_actions": actions.get(
            severity.upper(), ["Manual review required"]
        )
    }

if __name__ == "__main__":
    mcp.run(transport="stdio")
