import sys
from app.auth.security import hash_password
if len(sys.argv)<2:
    print('Usage: python app/scripts/hash_password.py "password"')
    raise SystemExit(2)
print(hash_password(sys.argv[1]))
