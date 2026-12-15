from model.base import File

class FileAlreadyUploaded(Exception):
    def __init__(self, existing_copy: File):
        super().__init__(f"File with hash {existing_copy.id} has already been uploaded at {existing_copy.date}")
        self.existing_copy = existing_copy

class InvalidMimeRequested(Exception):
    def __init__(self, requested_mime: str):
        super().__init__(f"Client requested invalid mime type ({requested_mime})")

class MissingConfigError(Exception):
    def __init__(self, missing_key: str):
        super().__init__(f"Configuration is missing a value for the key '{missing_key}'")

class NameFieldMissing(Exception):
    def __init__(self, origin: str):
        super().__init__(f"No …_name field found in {origin}!")

class MissingUserException(Exception):
    def __init__(self, user_id: str):
        super().__init__(f"Unknown user: {user_id}")