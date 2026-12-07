from database.top_level_api import TopLevelDB
from model.top_levels       import Batch
from config.config         import config
from database.constants    import *
from database.user_api      import UserDB
from logging               import getLogger
from model.user            import User, SessionData
from pymysql.cursors       import DictCursor

LOG            = getLogger("MariaDB/TopLevel")

class TopLevelMixin(TopLevelDB):


    """
    implements the methods defined in TopLevelDB
    """
    def list_batches(self) -> list[Batch]:
        with self.connection.cursor(cursor=DictCursor) as cursor:
            query = f"SELECT * FROM {TABLE_BATCHES}"
            cursor.execute(query)
            for row in cursor.fetchall():
                LOG.debug(f"{row}")
