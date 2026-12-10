import json
import asyncio
from typing import Dict, List, Tuple
from fastapi import WebSocket
from app.core.redis import get_redis_client


class ConnectionManager:
    def __init__(self):
        # conversation_id -> List[(user_id, WebSocket)]
        self.active_connections: Dict[str, List[Tuple[str, WebSocket]]] = {}

    async def connect(self, conversation_id: str, user_id: str, websocket: WebSocket):
        await websocket.accept()
        if conversation_id not in self.active_connections:
            self.active_connections[conversation_id] = []
        self.active_connections[conversation_id].append((user_id, websocket))

    def disconnect(self, conversation_id: str, user_id: str, websocket: WebSocket):
        if conversation_id in self.active_connections:
            self.active_connections[conversation_id] = [
                (uid, ws) for uid, ws in self.active_connections[conversation_id] if ws != websocket
            ]
            if not self.active_connections[conversation_id]:
                del self.active_connections[conversation_id]

    async def broadcast_to_conversation(self, conversation_id: str, payload: dict):
        """Broadcast payload to all active WebSocket connections in a conversation room."""
        if conversation_id in self.active_connections:
            data_str = json.dumps(payload)
            for _, ws in self.active_connections[conversation_id]:
                try:
                    await ws.send_text(data_str)
                except Exception:
                    pass

        # Publish to Redis Pub/Sub for multi-process / horizontal scale
        try:
            redis = get_redis_client()
            if redis:
                await redis.publish(f"chat:{conversation_id}", json.dumps(payload))
        except Exception:
            pass


manager = ConnectionManager()
