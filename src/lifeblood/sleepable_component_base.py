import asyncio
from lifeblood.component_base import ComponentBase
from lifeblood.enums import ComponentOperatingMode


class SleepableComponentBase(ComponentBase):
    def __init__(self):
        super().__init__()
        self.__mode = ComponentOperatingMode.STANDARD
        self.__wakeup_event = asyncio.Event()

    @property
    def _poke_event(self):
        """
        poke event for the components to wait on, like
        self._poke_event().wait()

        when something calls `poke()` - all waiter will be awoken
        """
        return self.__wakeup_event

    def mode(self) -> ComponentOperatingMode:
        return self.__mode

    def poke(self):
        """
        poke scheduler components to interrupt sleep and continue pinging immediately.
        """
        self.__wakeup_event.set()
        # set() finishes all current waiters, so it's safe to clear() it straight after.
        #  BEWARE: i'm not sure if this is asyncio's intended logic or implementation details
        self.__wakeup_event.clear()

    def sleep(self):
        if self.__mode == ComponentOperatingMode.DORMANT:
            return
        self.__mode = ComponentOperatingMode.DORMANT
        self._my_sleep()

    def wake(self):
        if self.__mode == ComponentOperatingMode.STANDARD:
            return
        self.__mode = ComponentOperatingMode.STANDARD
        self._my_wake()

    def _my_sleep(self):
        raise NotImplementedError()

    def _my_wake(self):
        raise NotImplementedError()
