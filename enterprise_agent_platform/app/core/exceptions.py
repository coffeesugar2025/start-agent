class AppError(Exception):
    pass


class AgentNotFoundError(AppError):
    pass


class AgentAlreadyExistsError(AppError):
    pass


class AgentDisabledError(AppError):
    pass


class AgentVersionNotFoundError(AppError):
    pass


class AgentVersionNotPublishedError(AppError):
    pass


class DefaultAgentVersionNotFoundError(AppError):
    pass

class TaskNotFoundError(AppError):
    pass


class TaskIdempotencyConflictError(AppError):
    pass


class InvalidTaskTransitionError(AppError):
    pass


class TaskCancellationError(AppError):
    pass