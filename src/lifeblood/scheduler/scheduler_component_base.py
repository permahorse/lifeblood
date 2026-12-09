import asyncio
from ..sleepable_component_base import  SleepableComponentBase

from typing import TYPE_CHECKING

if TYPE_CHECKING:  # TODO: maybe separate a subset of scheduler's methods to smth like SchedulerData class, or idunno, for now no obvious way to separate, so having a reference back
    from .scheduler_core import SchedulerCore


class SchedulerComponentBase(SleepableComponentBase):
    def __init__(self, scheduler: "SchedulerCore"):
        super().__init__()
        self.__stop_event = asyncio.Event()
        self.__scheduler = scheduler

    @property
    def scheduler(self) -> "SchedulerCore":
        return self.__scheduler

    def sleep(self):
        super().sleep()
        self.scheduler._component_changed_mode(self, self.mode())

    def wake(self):
        super().wake()
        self.scheduler._component_changed_mode(self, self.mode())