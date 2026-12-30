"""What can go wrong with a request, said in words the developer can act on."""


class WorkError(Exception):
    """The request cannot be carried out."""


class NothingRemembered(WorkError):
    """No history has been read yet."""


class NoSuchBranch(WorkError):
    """The project has no branch with this name."""
