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
            cursor.execute(f"SELECT * FROM {TABLE_USERS} WHERE {USER_ID} = %s",(email,))
            row = cursor.fetchone()
            if row is None:
                if is_admin:
                    return User(email=email, name=email, projects=[], is_admin=True)
                return None

            name = row[NAME]

            return User(email=email, name=name, projects=[], is_admin=is_admin)

    def update(self, old_id: str, new_id: str, name: str) -> None:
        email_changed = old_id != new_id
        if email_changed and (old_id in config.admin_users or new_id in config.admin_users):
            raise ValueError("Configured admin emails cannot be changed through profile updates")

        try:
            with self.connection.cursor() as cursor:
                cursor.execute(
                    f"SELECT 1 FROM {TABLE_USERS} WHERE {USER_ID} = %s FOR UPDATE",
                    (old_id,),
                )
                if cursor.fetchone() is None:
                    raise LookupError("Unknown user")

                cursor.execute(
                    f"UPDATE {TABLE_USERS} SET {USER_ID} = %s, {NAME} = %s WHERE {USER_ID} = %s",
                    (new_id, name, old_id),
                )

                if email_changed:
                    cursor.execute(
                        f"DELETE FROM {TABLE_SESSIONS} WHERE {USER_ID} = %s",
                        (old_id,),
                    )

            self.connection.commit()
        except Exception:
            self.connection.rollback()
            raise

