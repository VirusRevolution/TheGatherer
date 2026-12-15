from config.config      import config
from database.constants import *
from database.user_api  import UserDB
from logging            import getLogger
from model.base         import UserId
from model.user         import User
from model.requests     import AddUserRequest
from pymysql.cursors    import DictCursor

LOG            = getLogger("MariaDB/User")

class UserMixin(UserDB):

    def _create_table_users(self):
        connection = self.connection()
        with connection.cursor() as cursor:
            sql = f"""
            CREATE TABLE IF NOT EXISTS {TABLE_USERS} (
                {ID} VARCHAR(255) PRIMARY KEY,
                {NAME}    VARCHAR(255),
                {INSTITUTION}   INT REFERENCES {TABLE_INSTITUTIONS}({ID}) ON UPDATE CASCADE,
                {CREATION_TIME_COLUMN}
            )"""
            cursor.execute(sql)
            connection.commit()
        LOG.debug(f"{TABLE_USERS} table created or already exists")

    def create_user(self, user: AddUserRequest) -> User:
        connection = self.connection()
        with connection.cursor(cursor=DictCursor) as cursor:
            cursor.execute(f"INSERT INTO {TABLE_USERS} ({ID}, {NAME}) VALUES (%s, %s)", (user.id, user.name))
            connection.commit()
            return User(id=user.id, name=user.name, projects=[], is_admin=False)

    def find_users(self, key: str) -> list[User]:
        key = f"%{key}%"
        connection = self.connection()
        with connection.cursor(cursor=DictCursor) as cursor:
            cursor.execute(f"SELECT * FROM {TABLE_USERS} WHERE {ID} LIKE %s OR {NAME} LIKE %s",(key,key,))
            result = []
            for row in cursor.fetchall():
               result.append(self._row_to_user(row))
            return result


    def get_user(self, id: UserId) -> User | None:
        # Look up the user by email in the users table
        is_admin = id in config.admin_users

        connection = self.connection()
        with connection.cursor(cursor=DictCursor) as cursor:
            cursor.execute(f"SELECT * FROM {TABLE_USERS} WHERE {ID} = %s", (id,))
            row = cursor.fetchone()
            if row is None:
                if is_admin:
                    # make sure there is an entry in the user table, as it may be referenced by other tables
                    cursor.execute(f"INSERT INTO {TABLE_USERS} ({ID}, {NAME}) VALUES (%s, %s) " f"ON DUPLICATE KEY UPDATE {ID} = {ID}", (id, id), )
                    connection.commit()
                    return User(id=id, name=id, projects=[], is_admin=True)
                return None

            name = row[NAME]

            return User(id=id, name=name, projects=[], is_admin=is_admin)

    def list_users(self) -> list[User]:
        connection = self.connection()
        with connection.cursor(cursor=DictCursor) as cursor:
            cursor.execute(f"SELECT * FROM {TABLE_USERS}")
            result = []
            for row in cursor.fetchall():
                result.append(self._row_to_user(row))
            return result

    def _row_to_user(self, row) -> User:
        id = row[ID]
        return User(id=id, name=row[NAME], projects=[], is_admin=id in config.admin_users)

    def update(self, old_id: UserId, new_id: UserId, name: str) -> User:
        email_changed = old_id != new_id
        if email_changed and new_id in config.admin_users:
            raise ValueError("This email is reserved for a configured admin.")

        connection = self.connection()
        try:
            with connection.cursor() as cursor:
                cursor.execute(f"SELECT 1 FROM {TABLE_USERS} WHERE {ID} = %s FOR UPDATE", (old_id,))
                if cursor.fetchone() is None:
                    if old_id not in config.admin_users:
                        raise LookupError("Unknown user")
                    cursor.execute(f"INSERT INTO {TABLE_USERS} ({ID}, {NAME}) VALUES (%s, %s)", (new_id, name))
                else:
                    cursor.execute(f"UPDATE {TABLE_USERS} SET {ID} = %s, {NAME} = %s WHERE {ID} = %s", (new_id, name, old_id))

                if email_changed:
                    cursor.execute(f"DELETE FROM {TABLE_SESSIONS} WHERE {USER_ID} = %s", (old_id,))

            connection.commit()
        except Exception as ex:
            LOG.warning(f"Failed to update user: ",ex)
            connection.rollback()
            raise

