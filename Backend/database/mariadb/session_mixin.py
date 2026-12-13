import traceback
from database.constants    import *
from database.user_api     import UserDB
from fastapi               import HTTPException, status
from logging               import getLogger

from model.errors          import MissingUserException
from model.user            import User, SessionData
from pymysql.cursors       import DictCursor
from session.constants     import SESSION_DURATION
from uuid                  import uuid4

LOG            = getLogger("MariaDB/Session")

class SessionMixin(UserDB):

    def _create_table_sessions(self):
        connection = self.connection()
        with connection.cursor() as cursor:
            sql = f"""
            CREATE TABLE IF NOT EXISTS {TABLE_SESSIONS} (
                {USER_ID} VARCHAR(255),
                {SESSION_ID}    VARCHAR(255),
                {EXPIRATION} TIMESTAMP NOT NULL DEFAULT (CURRENT_TIMESTAMP + INTERVAL {SESSION_DURATION} SECOND)
            )"""
            cursor.execute(sql)
            connection.commit()
        LOG.debug(f"{TABLE_SESSIONS} table created or already exists")


    def create_otp_for(self, user_id: UserId) -> str:
        user = self.get_user(user_id)
        if user is None:
            raise MissingUserException(user_id)
        otp = str(uuid4())
        connection = self.connection()
        with connection.cursor() as cursor:
            # TODO: currently the {TABLE_SESSIONS} is also used to store one-time passwords. In the future, they should go to a separate table
            cursor.execute(f"INSERT INTO {TABLE_SESSIONS} ({USER_ID}, {SESSION_ID}) VALUES (%s, %s)", (user_id, otp))
            connection.commit()
        return str(otp)

    def create_session_for(self, user: User) -> SessionData:
        session_id = str(uuid4())
        connection = self.connection()
        with connection.cursor() as cursor:
            cursor.execute(f"INSERT INTO {TABLE_SESSIONS} ({USER_ID}, {SESSION_ID}) VALUES (%s, %s)", (user.id, session_id))
            connection.commit()

        return SessionData(session_id=session_id, user=user)


    def get_user_by_otp(self, otp: str) -> User | None:
        # Step 1: Look up the OTP in the sessions table to get the email
        connection = self.connection()
        with connection.cursor(cursor=DictCursor) as cursor:
            cursor.execute(f"SELECT *, NOW() AS NOW FROM {TABLE_SESSIONS} WHERE {SESSION_ID} = %s", (otp,))
            row = cursor.fetchone()
            if row is None:
                return None

            cursor.execute(f"DELETE FROM {TABLE_SESSIONS} WHERE {SESSION_ID} = %s",(otp, )) # drop one-time password
            connection.commit()

            expiration = row[EXPIRATION]
            now        = row['NOW']
            if expiration < now:
                return None

            return self.get_user(row[USER_ID])


    def get_session(self, session_id: str) -> SessionData | None:
        try:
            connection = self.connection()
            with connection.cursor(cursor=DictCursor) as cursor:
                cursor.execute(f"SELECT *, NOW() AS NOW FROM {TABLE_SESSIONS} WHERE {SESSION_ID} = %s", (session_id,))
                row = cursor.fetchone()
                if row is None:
                    return None

                expiration = row[EXPIRATION]
                now        = row['NOW']
                if expiration < now: # drop expired session
                    cursor.execute(f"DELETE FROM {TABLE_SESSIONS} WHERE {SESSION_ID} = %s",(session_id, )) # drop one-time password
                    connection.commit()
                    LOG.debug(f"Dropped session {session_id}.")
                    return None
                else:
                    try:
                        cursor.execute(f"UPDATE {TABLE_SESSIONS} SET {EXPIRATION} = (CURRENT_TIMESTAMP + INTERVAL %s SECOND) WHERE {SESSION_ID} = %s", (SESSION_DURATION, session_id,)) # extend
                        connection.commit()
                        LOG.debug(f"Extended session {session_id}.")
                    except Exception:
                        pass

                user = self.get_user(row[USER_ID])
                if user is None:
                    return None
                return SessionData(session_id=session_id, expiration=expiration, user=user)
        except Exception:
            LOG.error(f"Failed to get session:")
            traceback.print_exc()
            return None
