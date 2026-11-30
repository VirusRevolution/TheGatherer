This module allows to "decorate" endpoints with a session requirement:

In [api.py], there is the `/user` endpoint, which is only accessible for logged-in users.
This is achieved by adding `session: Annotated[SessionData, Depends(session_manager)]` to the parameters of the called method `user_info`.

Use this pattern to protect endpoints from "guest" access.

[api.py]: api.py