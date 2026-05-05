import os

# ✅ GLOBALS (THIS FIXES YOUR ERROR)
OUI_DICT = {}
LOADED = False


def load_oui():
    global OUI_DICT, LOADED

    if LOADED:
        return OUI_DICT

    base_dir = os.path.dirname(os.path.abspath(__file__))
    file_path = os.path.join(base_dir, "data", "oui.txt")

    print("\n[DEBUG] ===== OUI LOADING START =====")
    print("[DEBUG] File path:", file_path)

    if not os.path.exists(file_path):
        print("[ERROR] OUI file NOT FOUND")
        print("[DEBUG] ===== OUI LOADING END =====\n")
        return {}

    count = 0

    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            if "(hex)" in line:
                try:
                    parts = line.strip().split("(hex)")
                    prefix = parts[0].strip().replace("-", "").upper()
                    vendor = parts[1].strip()

                    prefix = prefix[:6]

                    OUI_DICT[prefix] = vendor
                    count += 1
                except:
                    continue

    print(f"[DEBUG] Loaded entries: {count}")
    print("[DEBUG] ===== OUI LOADING END =====\n")

    LOADED = True
    return OUI_DICT


def normalize_mac(mac):
    if not mac:
        return None

    mac = mac.upper()
    mac = mac.replace(":", "").replace("-", "").replace(".", "")

    return mac


def get_vendor(mac):
    if not mac:
        return "Unknown"

    mac = normalize_mac(mac)

    if not mac or len(mac) < 6:
        return "Unknown"

    oui = mac[:6]

    vendors = load_oui()

    vendor = vendors.get(oui)

    if not vendor:
        print(f"[MISS] OUI {oui} not found")

    return vendor if vendor else "Unknown"
