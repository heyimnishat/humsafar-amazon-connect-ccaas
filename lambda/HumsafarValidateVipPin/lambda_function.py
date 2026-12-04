VALID_VIP_PINS = {"1111", "0007", "2468"}

def lambda_handler(event, context):
    params = event.get("Details", {}).get("Parameters", {})
    pin = str(params.get("input_pin", "")).strip()

    is_vip = "true" if pin and pin in VALID_VIP_PINS else "false"
    tier = "VIP_Gold" if is_vip == "true" else "Standard"

    return {
        "is_vip": is_vip,
        "vip_tier": tier
    }
