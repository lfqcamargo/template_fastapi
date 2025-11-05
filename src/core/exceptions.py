class UserNotFoundError(ValueError):
    """User not found exception"""

    def __init__(self, user_id: str) -> None:
        self.user_id = user_id
        super().__init__(f"User with id {user_id} not found")


class UserAlreadyExistsError(ValueError):
    """User already exists exception"""

    def __init__(self, email: str) -> None:
        self.email = email
        super().__init__(f"User with email {email} already exists")


class InvalidCredentialsError(ValueError):
    """Invalid credentials exception"""

    def __init__(self) -> None:
        super().__init__("Invalid email or password")


class DatabaseEngineNotInitializedError(RuntimeError):
    """Database engine not initialized exception"""

    def __init__(self) -> None:
        super().__init__("Engine not initialized")


class DatabaseSessionMakerNotInitializedError(RuntimeError):
    """Database session maker not initialized exception"""

    def __init__(self) -> None:
        super().__init__("Session maker not initialized")


class SecretKeyNotSetError(ValueError):
    """Secret key not set exception"""

    def __init__(self) -> None:
        super().__init__("SECRET_KEY must be set in .env file")
