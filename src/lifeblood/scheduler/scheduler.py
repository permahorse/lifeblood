from ..enums import WorkerType
from ..nethelpers import get_localhost

from ..node_dataprovider_base import NodeDataProvider
from ..basenode_serialization import NodeSerializerBase

from ..scheduler_config_provider_base import SchedulerConfigProviderBase
from ..scheduler_task_protocol import SchedulerTaskProtocol
from ..scheduler_ui_protocol import SchedulerUiProtocol
from ..scheduler_message_processor import SchedulerMessageProcessor

from ..simple_worker_pool import SimpleWorkerPool
from ..worker_pool_message_processor import WorkerPoolMessageProcessor

from .scheduler_core import SchedulerCore
from .worker_ping_producer import WorkerPingProducer
from .pinger import Pinger
from .data_access import DataAccess

from ..net_messages.address import DirectAddress

from typing import List


class Scheduler(SchedulerCore):
    def __init__(self, *,
                 scheduler_config_provider: SchedulerConfigProviderBase,
                 node_data_provider: NodeDataProvider,
                 node_serializers: List[NodeSerializerBase],
                 ):
        data_access = DataAccess(
            config_provider=scheduler_config_provider,
        )
        ping_interval, ping_idle_interval, ping_off_interval, dormant_mode_ping_interval_multiplier = scheduler_config_provider.ping_intervals()
        super().__init__(
            scheduler_config_provider=scheduler_config_provider,
            node_data_provider=node_data_provider,
            node_serializers=node_serializers,
            message_processor_factory=SchedulerMessageProcessor,
            legacy_task_protocol_factory=SchedulerTaskProtocol,
            ui_protocol_factory=SchedulerUiProtocol,
            data_access=data_access,
            pinger=Pinger(
                ping_producers=[WorkerPingProducer(self, data_access)],
                message_processor_getter=self.message_processor,
                ping_interval=ping_interval,
                ping_idle_interval=ping_idle_interval,
                ping_off_interval=ping_off_interval,
                dormant_mode_ping_interval_multiplier=dormant_mode_ping_interval_multiplier,
            ),
        )

        self.__worker_pool: SimpleWorkerPool | None = None
        self.__worker_pool_helpers_minimal_idle_to_ensure = scheduler_config_provider.scheduler_helpers_minimal()

    async def start(self):
        await super().start()
        assert self.is_started()
        worker_pool_message_proxy_address = get_localhost()
        self.__worker_pool = SimpleWorkerPool(WorkerType.SCHEDULER_HELPER,
                                              minimal_idle_to_ensure=self.__worker_pool_helpers_minimal_idle_to_ensure,
                                              scheduler_address=self.server_message_address(DirectAddress(worker_pool_message_proxy_address)),
                                              message_proxy_address=(worker_pool_message_proxy_address, None),
                                              message_processor_factory=WorkerPoolMessageProcessor,
                                              )
        assert self.__worker_pool is not None
        await self.__worker_pool.start()

    def stop(self):
        if not self.is_started():
            return
        assert self.__worker_pool is not None
        self.__worker_pool.stop()
        super().stop()

    async def wait_till_stops(self):
        await self.wait_till_starts()
        assert self.__worker_pool is not None
        await self.__worker_pool.wait_till_stops()
        await super().wait_till_stops()