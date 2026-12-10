import requests
from main import approved_apps
import xml.etree.ElementTree as ET

def get_device_status(ip: str) -> bool: # Make sure it is on
    r = requests.get(
        f"http://{ip}:8060/query/device-info",
        timeout=2
    )
    if r.status_code != 200:
        print(f"Device: {ip} is down")
        return False
    print(f"Device: {ip} is up")
    return True


def get_app_id(ip: str) -> str: # Get the current app ID
    r = requests.get(
        f"http://{ip}:8060/query/active-app",
        timeout=2
    )
    root = ET.fromstring(r.text)
    app_id = root.find("app").get("id")

    if app_id in approved_apps.values():
        return app_id
    return ""


def get_tv_status(ip: str)-> bool: # Check whether tv app is playing
    r = requests.get(              # Call after confirming home ID
        f"http://{ip}:8060/query/media-player",
        timeout=2
    )
    root = ET.fromstringlist(r.text)
    tv_state = root.get("state")
    print(tv_state)
    if tv_state == "play":
        return True
    return False


# Unused helper
# Originally used for single app, think kiosk mode
def get_app_state(ip: str, app_id: int, app_name: str) -> bool:
    r = requests.get(
        f"http://{ip}:8060/query/app-state/{app_id}",
        timeout=2
    )
    if "background" or "inactive" or "FAILED" in r.text:
        print(f"{app_name} is not on.")
        return False
    return True