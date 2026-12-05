"""Execution stays hard-disabled until a verified isolated runner is provided."""


class ExecutionUnavailable(RuntimeError):
    pass


def request_execution(*_args, **_kwargs):
    raise ExecutionUnavailable("Generated test execution is disabled: isolated Docker runner is not verified")
