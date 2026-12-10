import time
import logging
from helpers import *

device_ips: list[str] = [
    "<IP>",
    "<IP>",
    "<IP>"
]
approved_apps: dict[str, str] = {
    "retro_app": "890375", # RIP
    "disney_plus": "123456",
    "prime_video": "123456",
    "home": "562859", # Required
    "netflix": "12"
}
up_devices: list[str] = []
block_tv = True # Roku's live tv - Doesn't use an app ID
block_settings = True # Add settings to redirects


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

        for ip in up_devices: # Return home if app or tv isn't approved
            try:
                current_app_id = get_app_id(ip)
                if current_app_id not in approved_apps.values():
                    print(f"Device {ip} is on an unapproved app, returning home")
                    return_home(ip)
                elif current_app_id == approved_apps["home"] and block_tv:
                    print(f"Device with {ip} is at home")
                    print(f"Checking if tv is playing")
                    tv_status = get_tv_status(ip)
                    if tv_status:
                        print("Roku TV is playing, returning home")
                        return_home(ip)
                else:
                    print(f"Device with {ip} is on an approved app")
            except requests.exceptions.RequestException as e:
                logging.error("Request failed: %s", e)
                if ip in up_devices:
                    up_devices.remove(ip)

        elapsed = time.monotonic() - start
        
        time.sleep(max(0, interval - elapsed)) # complete interval


if __name__ == '__main__':
    main()
