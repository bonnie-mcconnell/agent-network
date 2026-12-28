"""Commands for the person in charge: python -m network.console <command>"""

import sys

from agents.cleaner import REGIONS
from network import control


def main(arguments):
    command, *rest = arguments or ["help"]
    settings = control.read_settings()
    if command == "timeline":
        for e in control.read_log():
            print(f"{e['time'][11:19]}  {e['event']:9} {e['agent']:12} {e['reason']}")
    elif command == "stop":
        control.STOP_FILE.touch()
        print("Network stopped")
    elif command == "start":
        control.STOP_FILE.unlink(missing_ok=True)
        print("Network can run again")
    elif command in ("suspend", "resume") and len(rest) == 1:
        suspended = set(settings["suspended"])
        if command == "suspend":
            suspended.add(rest[0])
        else:
            suspended.discard(rest[0])
        settings["suspended"] = sorted(suspended)
        control.save_settings(settings)
        control.log(command, rest[0], "decided by a person")
        print(f"Suspended agents: {settings['suspended']}")
    elif command == "approve" and len(rest) == 2:
        text, region = rest[0].strip().lower(), rest[1].strip().title()
        if region not in REGIONS:
            print(f"Not a region: {rest[1]}. Choose from {', '.join(REGIONS)}")
            return
        settings["aliases"][text] = region
        control.save_settings(settings)
        control.log("approve", "human", f"'{rest[0]}' means {region}")
        print("Approved. It applies from the next run.")
    elif command == "verify-log":
        print("Log intact" if control.log_is_intact() else "LOG HAS BEEN EDITED")
    else:
        print(
            "Commands: timeline, stop, start, suspend NAME, resume NAME, "
            "approve TEXT REGION, verify-log"
        )


if __name__ == "__main__":
    main(sys.argv[1:])
