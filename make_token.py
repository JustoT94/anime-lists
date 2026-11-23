from datetime import datetime, timedelta, timezone
import jwt
from anime_lists import create_app  # <-- if your __init__.py with create_app lives in a package named 'app'

app = create_app()

with app.app_context():
    secret = app.config["JWT_SECRET"]
    exp_minutes = app.config.get("JWT_EXPIRATION_MINUTES", 60)

    payload = {
        "sub": "1",  # use an existing user id as a string
        "role": "user",
        "exp": int(
            (datetime.now(timezone.utc) + timedelta(minutes=exp_minutes)).timestamp()
        ),
    }

    token = jwt.encode(payload, secret, algorithm="HS256")
    print(token)