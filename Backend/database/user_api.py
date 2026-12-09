from database.constants import not_implemented
from model.base         import UserId
from model.requests     import AddUserRequest
from model.user         import User, SessionData

class UserDB:
    """
	This class is an INTERFACE that abstracts methods required for user management.

	Methods we want to use in our application logic are defined here.
	The actual implementations are in the DB-specific implementations, e.g. mariadb.py
	"""

    def create_user(self, user: AddUserRequest) -> User:
        """
        create a new user in the database
        :param user:
        :return:
        """
        not_implemented()

    def find_users(self, key: str) -> list[User]:
        """
        find users containing the key
        :param email:
        :return:
        """
        not_implemented()

    def get_user(self, id: UserId) -> User|None:
        """
        get a user out of the database
        :param id:
        :return:
        """
        not_implemented()

    def list_users(self) -> list[User]:
        not_implemented()

    def update(self, old_id: UserId, new_id: UserId, name: str) -> User:
        """
        Update the email and name of the user identified by old_id.
        :param old_id: The current email of the user to be updated.
        :param new_id: The new email for the user.
        :param name: The new name for the user.
        """
        not_implemented()

    def create_otp_for(self, user: UserId) -> str:
        """
        create a one-time password for the user, assign verfallsdatum
        :param user:
        :return:
        """
        not_implemented()

    def get_user_by_otp(self, otp: str) -> User | None:
        not_implemented()

    def get_session(self, session_id: str) -> SessionData | None:
        """
        if the session id is valid: load and return user
        otherwise: return None

        if session entry exists in database, but is expired: drop it
        :param session_id:
        :return:
        """
        not_implemented()

    def create_session_for(self, user: User) -> SessionData:
        """
        create a session, return session id
        """
        not_implemented()

