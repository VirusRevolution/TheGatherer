from database.user_db   import UserDB

class UserPart(UserDB):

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


    def create_otp_for(self, email: str) -> str:
        user = self.get_user(email)
        if user is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Unknown user")
        otp = str(uuid4())
        with self.connection.cursor() as cursor:
            # TODO: currently the {TABLE_SESSIONS} is also used to store one-time passwords. In the future, they should go to a separate table
            cursor.execute(f"INSERT INTO {TABLE_SESSIONS} ({USER_ID}, {SESSION_ID}) VALUES (%s, %s)", (email, otp))
            self.connection.commit()
        return str(otp)


    def create_session_for(self, user: User) -> SessionData:
        session_id = str(uuid4())
        with self.connection.cursor() as cursor:
            cursor.execute(f"INSERT INTO {TABLE_SESSIONS} ({USER_ID}, {SESSION_ID}) VALUES (%s, %s)", (user.email, session_id))
            self.connection.commit()

        return SessionData(session_id=session_id, user=user)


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


    def get_user_by_otp(self, otp: str) -> User | None:
        # Step 1: Look up the OTP in the sessions table to get the email
        with self.connection.cursor(cursor=DictCursor) as cursor:
            cursor.execute(f"SELECT *, NOW() AS NOW FROM {TABLE_SESSIONS} WHERE {SESSION_ID} = %s", (otp,))
            row = cursor.fetchone()
            if row is None:
                return None

            cursor.execute(f"DELETE FROM {TABLE_SESSIONS} WHERE {SESSION_ID} = %s",(otp, )) # drop one-time password
            self.connection.commit()

            expiration = row[EXPIRATION]
            now        = row['NOW']
            if expiration < now:
                return None

            return self.get_user(row[USER_ID])



    def get_session(self, session_id: str) -> SessionData | None:
        with self.connection.cursor(cursor=DictCursor) as cursor:
            cursor.execute(f"SELECT *, NOW() AS NOW FROM {TABLE_SESSIONS} WHERE {SESSION_ID} = %s", (session_id,))
            row = cursor.fetchone()
            if row is None:
                return None

            expiration = row[EXPIRATION]
            now        = row['NOW']
            if expiration < now: # drop expired session
                cursor.execute(f"DELETE FROM {TABLE_SESSIONS} WHERE {SESSION_ID} = %s",(session_id, )) # drop one-time password
                self.connection.commit()
                LOG.debug(f"Dropped session {session_id}.")
                return None
            else:
                cursor.execute(f"UPDATE {TABLE_SESSIONS} SET {EXPIRATION} = (CURRENT_TIMESTAMP + INTERVAL %s SECOND) WHERE {SESSION_ID} = %s", (SESSION_DURATION, session_id,)) # extend
                self.connection.commit()
                LOG.debug(f"Extended session {session_id}.")

            user = self.get_user(row[USER_ID])
            if user is None:
                return None
            return SessionData(session_id=session_id, expiration=expiration, user=user)
