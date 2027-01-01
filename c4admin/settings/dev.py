from .base import *

LOGGING["handlers"]["console"]["formatter"] = "text"


# Database

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "HOST": "127.0.0.1",
        "PORT": 5432,
        "NAME": "c4auth",
        "USER": "pg-user",
        "PASSWORD": "pg-pass",
    },
    "c4conf": {
        "ENGINE": "django.db.backends.postgresql",
        "HOST": "127.0.0.1",
        "PORT": 5432,
        "NAME": "c4conf",
        "USER": "pg-user",
        "PASSWORD": "pg-pass",
    },
}

REDIS = {
    "default": {
        "mode": "standalone",
        "init": {
            "host": "127.0.0.1",
            "port": 6379,
            "db": 0,
            "password": "redis-pass",
            "decode_responses": True,
        },
    },
}
