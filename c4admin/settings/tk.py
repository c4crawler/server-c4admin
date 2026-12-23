from .config import *


LOGGING["handlers"]["console"]["formatter"] = "text"


# Database

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql_psycopg2',
        'HOST': "127.0.0.1",
        'PORT': 5432,
        'NAME': "c4auth",
        'USER': "pg-user",
        'PASSWORD': "pg-pass",
    }
}
