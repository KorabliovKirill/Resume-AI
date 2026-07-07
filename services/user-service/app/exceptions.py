class UserAlreadyExistsError(Exception):
    def __init__(self, field):
        self.field = field
        super().__init__(f'User with this {field} already exists')


class InvalidCredentialError(Exception):
    def __init__(self):
        super().__init__("Invalid username or password")


class TokenValidationError(Exception):
    def __init__(self):
        super().__init__("Invalid access token")