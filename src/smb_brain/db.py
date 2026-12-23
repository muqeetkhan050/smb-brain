from sqlalchemy import create_engine

from smb_brain.config import settings

engine = create_engine(settings.database_url)
