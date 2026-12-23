import asyncio
from collections import defaultdict


class EventManager:

    def __init__(self):
        self.connections = defaultdict(set)

    async def connect(self, execution_id):
        queue = asyncio.Queue()

        self.connections[execution_id].add(queue)

        return queue

    async def disconnect(self, execution_id, queue):
        self.connections[execution_id].discard(queue)

    async def broadcast(self, execution_id, data):

        queues = list(
            self.connections[execution_id]
        )

        for queue in queues:
            await queue.put(data)


event_manager = EventManager()
