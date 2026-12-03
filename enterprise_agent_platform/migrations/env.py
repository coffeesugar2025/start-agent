from app.core import config
from app.core.config import settings
from app.database.base import Base
from app.database import models
from app.database.base import Base
from app.database import models

target_metadata = Base.metadata

config.set_main_option(
    "sqlalchemy.url",
    settings.database_url.replace("%", "%%"),
)

target_metadata = Base.metadata