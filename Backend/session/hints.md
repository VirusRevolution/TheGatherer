Diese Konversation wurde mit Duck.ai (https://duck.ai) unter Verwendung des GPT-6 Luna-Modells von OpenAI generiert. KI-Chats zeigen möglicherweise falsche oder anstößige Informationen an (weitere Informationen siehe https://duckduckgo.com/duckai/privacy-terms).

-----

# Benutzereingabe 1 von 2 - 27.11.2026, 14:31:30:
i want to use fastapi in python with the following pattern:

```server.py
    app = FastAPI()
    app.include_router(API(), prefix="/api")
    LOG.info("Starting webserver…")

    uvicorn.run(app, **options)
```

API looks something like this:

```api.py
class API(APIRouter):
    def __init__(self):
        super().__init__()
        self.add_api_route(path="/hello", endpoint=self._foo, methods=[GET], tags=["API", "hello world"])
        self.add_api_route(path="/world", endpoint=self._bar, methods=[GET], tags=["API", "hello world"])

    def _foo(self):
        return {"message": "Hello World!"}

    def _bar(self):
        return {"message": "Hello World!"}

```

now i have the following requirements:

* some of the endpoints shall _require_ that an API key is passed as bearer in the Auth header
* in the corresponding methods, a user object shall be made available by processing the corresponding header
* this shall be done in a kind of decoration to the methods, so it can easily added to any method that requires it

# GPT-6 Luna:
<!-- **Clarifying coding security**

I need to provide a clear answer regarding coding security, especially with the bearer authentication header, Authorization. I’m considering whether to use a FastAPI dependency decorator; however, it might cause signature issues if I wrap it with Depends. The simplest dependency injection seems to be using Annotated User Depends(get_current_user) for the endpoint, but there are challenges with user availability at the router level.

I'll also explain the HTTPBearer auth scheme, focusing on credentials validation and header processes, alongside the API key user mapping. If I need real-world product facts, a web search for FastAPI products might be useful, along with checking the official documentation. -->
Use a **FastAPI dependency** rather than a Python decorator. It can validate the bearer token and return a user object; declare that dependency only on endpoints that need authentication. FastAPI also includes the bearer scheme in its OpenAPI docs. [1,2]

```python
# auth.py
from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

bearer = HTTPBearer()


@dataclass
class User:
    id: str
    name: str


def user_for_api_key(api_key: str) -> User | None:
    # Replace this with a database or secure key-lookup service.
    if api_key == "example-key":
        return User(id="123", name="Alice")
    return None


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(bearer)],
) -> User:
    user = user_for_api_key(credentials.credentials)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]
```

Then use the alias on any protected method:

```python
# api.py
from typing import Annotated

from fastapi import APIRouter, Depends
from auth import CurrentUser, get_current_user


class API(APIRouter):
    def __init__(self):
        super().__init__()
        self.add_api_route("/hello", self._foo, methods=["GET"])
        self.add_api_route("/world", self._bar, methods=["GET"])

    def _foo(self):
        return {"message": "Hello World!"}

    def _bar(self, user: CurrentUser):
        return {"message": f"Hello, {user.name}!"}
```

Call the protected endpoint with:

```http
Authorization: Bearer example-key
```

You can also attach the dependency when registering a route if you only need to enforce authentication and **don’t** need the user object inside the handler:

```python
self.add_api_route(
    "/private",
    self._private,
    methods=["GET"],
    dependencies=[Depends(get_current_user)],
)
```

For production, replace the example lookup with a proper key store; don’t hard-code real API keys in source code. Keep the key comparison/lookup server-side and serve the API over HTTPS.

Mehr erfahren
[1] Security Tools - FastAPI — https://fastapi.tiangolo.com/reference/security/
[2] Dependencies — https://fastapi.tiangolo.com/tutorial/dependencies/

--------------------

# Benutzereingabe 2 von 2 - 27.11.2026, 14:35:03:
what if the get_current_user requires access to a class, that is bound a field self._database of the API class? how can i serve this to the get_current_user method?

# GPT-6 Luna:
<!--  -->
Give the dependency access to the database when you construct `API`, then register that configured dependency on the protected endpoint. A callable dependency instance works well here: FastAPI calls it per request and injects the result into the endpoint. [1,2]

```python
# auth.py
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

bearer = HTTPBearer()


class CurrentUserFromKey:
    def __init__(self, database):
        self.database = database

    def __call__(
        self,
        credentials: Annotated[HTTPAuthorizationCredentials, Depends(bearer)],
    ):
        # Adapt this to your database API.
        user = self.database.get_user_for_api_key(credentials.credentials)

        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid API key",
                headers={"WWW-Authenticate": "Bearer"},
            )

        return user
```

```python
# api.py
from typing import Annotated

from fastapi import APIRouter, Depends


class API(APIRouter):
    def __init__(self, database):
        super().__init__()
        self._database = database

        # Create the dependency instance with this API's database.
        self._current_user = CurrentUserFromKey(self._database)

        self.add_api_route("/hello", self._hello, methods=["GET"])
        self.add_api_route("/private", self._private, methods=["GET"])

    def _hello(self):
        return {"message": "Hello World!"}

    def _private(
        self,
        user: Annotated[User, Depends(self._current_user)],
    ):
        return {"message": f"Hello, {user.name}!"}
```

Then pass the database when you create the router:

```python
app = FastAPI()
app.include_router(API(database), prefix="/api")
```

The dependency instance holds the database reference, while its `__call__` method runs for each request. If the database is request-scoped (for example, each request needs its own session), use a separate `get_database` dependency instead and make the authentication dependency depend on that; avoid storing a single session on the router.

Mehr erfahren
[1] Classes as Dependencies — https://fastapi.tiangolo.com/tutorial/dependencies/classes-as-dependencies/
[2] Advanced Dependencies — https://fastapi.tiangolo.com/advanced/advanced-dependencies/