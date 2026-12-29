from flask import Blueprint

dashboard_bp = Blueprint(
    "dashboard",
    __name__
)

from . import routes
from . import profile
from . import notifications
from . import share
from . import security
from . import library
from . import assistant
from . import settings
