import type { ExecutionEvent } from "./types";

export type ExecutionEventHandler = (event: ExecutionEvent) => void;

export class ExecutionWebSocketService {
  private socket: WebSocket | null = null;
  private readonly sessionId: string;

  private reconnectAttempts = 0;
  private readonly maxReconnectAttempts = 5;
  private reconnectTimer: ReturnType<typeof setTimeout> | null = null;
  private manuallyDisconnected = false;

  private onEvent?: ExecutionEventHandler;
  private onOpenCb?: () => void;
  private onCloseCb?: () => void;
  private onErrorCb?: (event: Event) => void;
  private onReconnectFailedCb?: () => void;

  constructor(sessionId: string) {
    this.sessionId = sessionId;
  }

  private cleanup(): void {
    if (this.reconnectTimer) {
      clearTimeout(this.reconnectTimer);
      this.reconnectTimer = null;
    }

    if (!this.socket) {
      return;
    }

    this.socket.onopen = null;
    this.socket.onmessage = null;
    this.socket.onerror = null;
    this.socket.onclose = null;

    this.socket.close();
    this.socket = null;
  }

  connect(
    onEvent: ExecutionEventHandler,
    onOpen?: () => void,
    onClose?: () => void,
    onError?: (event: Event) => void,
    onReconnectFailed?: () => void,
  ): void {
    if (this.socket?.readyState === WebSocket.OPEN) {
      return;
    }

    this.manuallyDisconnected = false;
    this.onEvent = onEvent;
    this.onOpenCb = onOpen;
    this.onCloseCb = onClose;
    this.onErrorCb = onError;
    this.onReconnectFailedCb = onReconnectFailed;

    this.openSocket();
  }

  private openSocket(): void {
    this.cleanup();

    const websocketUrl = import.meta.env.VITE_WS_URL;

    this.socket = new WebSocket(`${websocketUrl}/ws/${this.sessionId}`);

    this.socket.onopen = () => {
      this.reconnectAttempts = 0;
      this.onOpenCb?.();
    };

    this.socket.onmessage = (message) => {
      if (!message.data) {
        return;
      }

      try {
        const event = JSON.parse(message.data) as ExecutionEvent;
        this.onEvent?.(event);
      } catch (error) {
        console.warn("Ignoring malformed execution event.", error);
      }
    };

    this.socket.onerror = (event) => {
      this.onErrorCb?.(event);
    };

    this.socket.onclose = () => {
      this.socket = null;
      this.onCloseCb?.();

      if (this.manuallyDisconnected) {
        return;
      }

      if (this.reconnectAttempts >= this.maxReconnectAttempts) {
        this.onReconnectFailedCb?.();
        return;
      }

      const delay = Math.min(1000 * 2 ** this.reconnectAttempts, 10000);
      this.reconnectAttempts += 1;

      this.reconnectTimer = setTimeout(() => {
        this.openSocket();
      }, delay);
    };
  }

  disconnect(): void {
    this.manuallyDisconnected = true;
    this.cleanup();
  }

  get isConnected(): boolean {
    return this.socket?.readyState === WebSocket.OPEN;
  }
}