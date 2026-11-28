import argparse
import getpass
import keyring
from keyring.errors import PasswordDeleteError

SERVICE = "SyriaFromSpace-LAADS"
USERNAME = "EDL_BEARER_TOKEN"

parser = argparse.ArgumentParser(description="Store/check/remove the NASA Earthdata bearer token in Windows Credential Manager.")
group = parser.add_mutually_exclusive_group()
group.add_argument("--status", action="store_true", help="Check whether a token is stored; never display it.")
group.add_argument("--delete", action="store_true", help="Delete the stored token.")
args = parser.parse_args()

if args.status:
    present = keyring.get_password(SERVICE, USERNAME) is not None
    print("LAADS_EDL_TOKEN_CONFIGURED" if present else "LAADS_EDL_TOKEN_NOT_CONFIGURED")
elif args.delete:
    try:
        keyring.delete_password(SERVICE, USERNAME)
        print("LAADS_EDL_TOKEN_DELETED")
    except PasswordDeleteError:
        print("LAADS_EDL_TOKEN_NOT_FOUND")
else:
    token = getpass.getpass("Paste the NASA Earthdata Download Token (input hidden): ").strip()
    if len(token) < 20:
        raise SystemExit("Token looks too short; nothing was stored.")
    keyring.set_password(SERVICE, USERNAME, token)
    check = keyring.get_password(SERVICE, USERNAME)
    if check != token:
        raise SystemExit("Credential-store verification failed.")
    print("LAADS_EDL_TOKEN_STORED_IN_WINDOWS_CREDENTIAL_MANAGER")
    print("The token was not printed or written to any project file.")
