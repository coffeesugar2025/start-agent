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