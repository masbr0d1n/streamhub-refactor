"""
ZeroMQ messaging implementation.
Follows Single Responsibility Principle - only handles ZMQ operations.
"""
import zmq
from typing import Optional
from core.interfaces import MessageBroker


class ZmqClient(MessageBroker):
    """ZeroMQ client for inter-process communication."""
    
    def __init__(self, host: str = "127.0.0.1", port: int = 5555):
        self.host = host
        self.port = port
        self.context: Optional[zmq.Context] = None
        self.socket: Optional[zmq.Socket] = None
        self._connected = False
    
    def connect(self) -> None:
        """Connect to ZMQ server."""
        try:
            self.context = zmq.Context()
            self.socket = self.context.socket(zmq.REQ)
            self.socket.connect(f"tcp://{self.host}:{self.port}")
            self._connected = True
        except Exception as e:
            raise RuntimeError(f"Failed to connect to ZMQ: {e}")
    
    def send(self, message: str) -> None:
        """
        Send message to server.
        
        Args:
            message: Message string to send
        """
        if not self._connected:
            raise RuntimeError("Not connected to ZMQ server")
        
        try:
            self.socket.send_string(message)
        except Exception as e:
            raise RuntimeError(f"Failed to send message: {e}")
    
    def receive(self) -> str:
        """
        Receive message from server.
        
        Returns:
            Received message string
        """
        if not self._connected:
            raise RuntimeError("Not connected to ZMQ server")
        
        try:
            message = self.socket.recv()
            return message.decode('utf-8')
        except Exception as e:
            raise RuntimeError(f"Failed to receive message: {e}")
    
    def send_and_receive(self, message: str) -> str:
        """
        Send message and wait for reply.
        
        Args:
            message: Message string to send
            
        Returns:
            Reply message string
        """
        self.send(message)
        return self.receive()
    
    def disconnect(self) -> None:
        """Disconnect from ZMQ server."""
        try:
            if self.socket:
                self.socket.close()
            if self.context:
                self.context.term()
            self._connected = False
        except Exception:
            pass


class ZmqServer:
    """Simple ZMQ server for testing."""
    
    def __init__(self, host: str = "*", port: int = 5555):
        self.host = host
        self.port = port
        self.context: Optional[zmq.Context] = None
        self.socket: Optional[zmq.Socket] = None
        self._running = False
    
    def start(self) -> None:
        """Start ZMQ server."""
        try:
            self.context = zmq.Context()
            self.socket = self.context.socket(zmq.REP)
            self.socket.bind(f"tcp://{self.host}:{self.port}")
            self._running = True
        except Exception as e:
            raise RuntimeError(f"Failed to start ZMQ server: {e}")
    
    def receive(self) -> str:
        """Receive request from client."""
        if not self._running:
            raise RuntimeError("Server not running")
        
        try:
            message = self.socket.recv()
            return message.decode('utf-8')
        except Exception as e:
            raise RuntimeError(f"Failed to receive: {e}")
    
    def send(self, message: str) -> None:
        """Send reply to client."""
        if not self._running:
            raise RuntimeError("Server not running")
        
        try:
            self.socket.send_string(message)
        except Exception as e:
            raise RuntimeError(f"Failed to send: {e}")
    
    def stop(self) -> None:
        """Stop ZMQ server."""
        try:
            if self.socket:
                self.socket.close()
            if self.context:
                self.context.term()
            self._running = False
        except Exception:
            pass
