"""Take in what another computer said about itself. None of it is to be trusted, so all of it is cut to size."""

from typing import Final

from second_self.team.application.dto.hello import Hello
from second_self.team.domain.models.greeting import Greeting
from second_self.team.domain.models.rule import Rule
from second_self.team.domain.services.calling_names import plain_name

_PROJECTS: Final = 100


def greeting_of(hello: Hello) -> Greeting:
    return Greeting(
        name=plain_name(hello.name),
        computer=plain_name(hello.computer),
        port=hello.port,
        projects=tuple(name for project in hello.projects[:_PROJECTS] if (name := plain_name(project, 80))),
        rule=Rule(hello.rule) if hello.rule in set(Rule) else Rule.ITSELF,
    )
