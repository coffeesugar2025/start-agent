class AgentExecutionError(Exception):
    pass


class AgentTimeoutError(AgentExecutionError):
    pass


class AgentCancelledError(AgentExecutionError):
    pass


class AgentConfigurationError(AgentExecutionError):
    pass


class AgentToolError(AgentExecutionError):
    pass


class AgentModelError(AgentExecutionError):
    pass