import os
import re
import boto3

sns = boto3.client("sns", region_name=os.environ.get("AWS_REGION", "ap-southeast-1"))


def normalize_e164(raw_value):
    if not raw_value:
        return ""
    cleaned = re.sub(r"[^\d+]", "", str(raw_value).strip())
    if not cleaned:
        return ""
    if not cleaned.startswith("+"):
        cleaned = "+" + cleaned
    if re.fullmatch(r"\+\d{7,15}", cleaned):
        return cleaned
    return ""


def lambda_handler(event, context):
    params = event.get("Details", {}).get("Parameters", {})
    webrtc_phone = normalize_e164(params.get("webrtc_phone"))
    caller_phone = normalize_e164(params.get("customer_phone"))

    # Use the number entered by a WebRTC caller if available; otherwise use the caller's phone number
    phone = webrtc_phone or caller_phone

    if not phone:
        raise ValueError("No valid E.164 phone number found from caller or WebRTC input.")

    linkedin_url = os.environ.get(
        "LINKEDIN_URL", "https://www.linkedin.com/in/your-profile"
    ).strip()
    s3_website_url = os.environ.get(
        "S3_WEBSITE_URL",
        "http://your-humsafar-bucket.s3-website-ap-southeast-1.amazonaws.com",
    ).strip()

    message = (
        "Please reset password using below URL:\n"
        f"Website: {s3_website_url}\n"
        f"LinkedIn: {linkedin_url}"
    )

    response = sns.publish(
        PhoneNumber=phone,
        Message=message,
    )

    return {
        "status": "sent",
        "phone_used": phone,
        "message_id": str(response.get("MessageId", "")),
    }
