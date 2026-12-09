import time
import logging
from helpers import *

device_ips: list[str] = [
    "<IP>",
    "<IP>",
    "<IP>"
]
up_devices: list[str] = []
approved_apps: dict = {
    "retro_app": "890375",
    "disney_plus": "123456",
    "prime_video": "123456",
    "home": "562859", # Required
    "Netflix": "12"
}

def return_home(ip: str):
    requests.post(f"http://{ip}:8060/keypress/home")


def return_to_approved_app( ip: str, app_id: int): # When I wanna lock it to a specific application
    requests.post(
        f"http://{ip}:8060/launch/{app_id}",
        timeout=3
    )


def main():
    logging.basicConfig(level=logging.INFO)

    interval = 12

    while True:
        start = time.monotonic()

        for ip in device_ips: #  Get up devices
            try:
                is_up = get_device_status(ip)

                if is_up and ip not in up_devices:
                    up_devices.append(ip)
                    print(f"live {ip} address added to up devices")
       
                elif ip in up_devices and not is_up:
                    print(f"Device with {ip} did not respond")
                    up_devices.remove(ip)
            except requests.exceptions.RequestException as e:
                logging.error("Request failed: %s", e)

                if ip in up_devices:
                    up_devices.remove(ip)

        for ip in up_devices: # Return home if app isn't approved
            try:
                current_app_id = get_app_id(ip)
                if current_app_id in approved_apps.values():
                    print(f"Device with {ip} is already on an approved app")
                else:
                    print(f"Device {ip} is on an unapproved app, returning home")
                    return_home(ip)
            except requests.exceptions.RequestException as e:
                logging.error("Request failed: %s", e)

                if ip in up_devices:
                    up_devices.remove(ip)

        elapsed = time.monotonic() - start
        
        time.sleep(max(0, interval - elapsed)) # complete interval


if __name__ == '__main__':
    main()
