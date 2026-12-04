from config.config         import config
from database.constants    import *
from database.user_api      import UserDB
from logging               import getLogger
from model.user            import User, SessionData
from pymysql.cursors       import DictCursor

LOG            = getLogger("MariaDB/User")

class UserMixin(UserDB):

    def _create_table_users(self):
        with self.connection.cursor() as cursor:
            sql = f"""
            CREATE TABLE IF NOT EXISTS {TABLE_USERS} (
                {USER_ID} VARCHAR(255) PRIMARY KEY,
                {NAME}    VARCHAR(255),
                {INSTITUTION}   INT REFERENCES {TABLE_INSTITUTIONS}({ID}) ON UPDATE CASCADE,
                {CREATION_TIME}
            )"""
            cursor.execute(sql)
            self.connection.commit()
        LOG.debug(f"{TABLE_USERS} table created or already exists")

    def get_user(self, email: str) -> User|None:
        # Look up the user by email in the users table
        is_admin = email in config.admin_users

        with self.connection.cursor(cursor=DictCursor) as cursor:
            cursor.execute(
                f"SELECT * FROM {TABLE_USERS} WHERE {USER_ID} = %s",
                (email,)
            )
            row = cursor.fetchone()
            if row is None:
                if is_admin:
                    return User(email=email, name=email, projects=[], is_admin=True)
                return None

            name = row[NAME]

            return User(email=email, name=name, projects=[], is_admin=is_admin)

