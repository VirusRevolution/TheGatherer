from constants.misc    import POST, GET
from database.user_api import UserDB
from fastapi           import APIRouter, Depends, HTTPException, status
from model.base        import UserId
from model.errors      import MissingUserException
from model.requests    import AddUserRequest, UserUpdateRequest
from model.user        import SessionData, User
from session.manager   import SessionManager
from typing            import Annotated

class UserAPI(APIRouter):
    def __init__(self, session_manager: SessionManager, user_db: UserDB):
        super().__init__()
        self._session_manager = session_manager
        self._user_db = user_db

        def add_user(user: AddUserRequest, session: Annotated[SessionData, Depends(self._session_manager)]) -> User:
            if not session.user.is_admin:
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only administrators can create users.")
            return user_db.create_user(user)

        def find_users(key: str, session: Annotated[SessionData, Depends(self._session_manager)]) -> list[User]:
            return self.find_users(key)

        def get_user(user_id: UserId, session: Annotated[SessionData, Depends(self._session_manager)]) -> User:
            return self.get_user(user_id)

        def list_users(session: Annotated[SessionData, Depends(self._session_manager)]) -> list[User]:
            return self.list_users()

        def update_user(user_id: UserId, req: UserUpdateRequest, session: Annotated[SessionData, Depends(self._session_manager)]) -> None:
            if not (session.user.is_admin or user_id == session.user.id):
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You are not allowed to edit accounts of other people!")
            self._user_db.update(user_id, req.id, req.name)
            return self.get_user(req.id)

        self.add_api_route("/find/{key}", endpoint=find_users, methods=[GET])
        self.add_api_route("/{user_id}", endpoint=get_user, methods=[GET])
        self.add_api_route("/{user_id}", endpoint=update_user, methods=[POST])
        self.add_api_route("", endpoint=list_users, methods=[GET])
        self.add_api_route("", endpoint=add_user, methods=[POST])

    def find_users(self, key: str) -> list[User]:
        return self._user_db.find_users(key)

    def get_user(self, user_id: UserId) -> User | None:
        user = self._user_db.get_user(user_id)
        if user is None:
            raise MissingUserException(user_id)
        return user

    def list_users(self):
        return self._user_db.list_users()
