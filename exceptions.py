class TaskError(Exception):
    pass


class TaskNotFoundError(TaskError):
    def __init__(self, task_id: int) -> None:
        self.task_id = task_id
        super().__init__(f"Task {self.task_id} not found")


class EmptyUpdateError(TaskError):
    pass


class AuthenticationError(Exception):
    pass


class EmailTakenError(AuthenticationError):
    def __init__(self, email: str) -> None:
        self.email = email
        super().__init__(f"Account with email already exist: {self.email}")


class InvalidCredentials(AuthenticationError):
    pass


class TooManyAttemptsError(AuthenticationError):
    pass
