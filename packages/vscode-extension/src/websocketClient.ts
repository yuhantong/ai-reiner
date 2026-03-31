/**
 * AI Reiner WebSocket Client
 *
 * Handles real-time progress updates via WebSocket
 */

import * as vscode from 'vscode';
import { EventEmitter } from 'events';

export interface ProgressEvent {
    event: string;
    capture_id?: string;
    stage?: string;
    progress?: number;
    message?: string;
    timestamp?: string;
    data?: any;
}

export class WebSocketClient extends EventEmitter {
    private ws: import('ws').WebSocket | null = null;
    private serverUrl: string;
    private reconnectTimer: NodeJS.Timeout | null = null;
    private reconnectAttempts = 0;
    private maxReconnectAttempts = 5;
    private reconnectDelay = 2000; // Start with 2 seconds
    private isManualDisconnect = false;
    private subscriptions = new Set<string>();

    constructor(serverUrl: string) {
        super();
        this.serverUrl = this.getWsUrl(serverUrl);
    }

    private getWsUrl(httpUrl: string): string {
        // Convert HTTP URL to WebSocket URL
        const url = new URL(httpUrl);
        const protocol = url.protocol === 'https:' ? 'wss:' : 'ws:';
        return `${protocol}//${url.host}/ws`;
    }

    async connect(): Promise<void> {
        if (this.ws && this.ws.readyState === 1) {
            return; // Already connected
        }

        try {
            const WS = await import('ws');
            this.ws = new WS.WebSocket(this.serverUrl);

            this.ws.on('open', () => {
                this.emit('connected');
                this.reconnectAttempts = 0;
                this.reconnectDelay = 2000;
                vscode.window.showInformationMessage('AI Reiner: Connected to real-time updates');

                // Resubscribe to previous subscriptions
                for (const captureId of this.subscriptions) {
                    this.subscribe(captureId);
                }
            });

            this.ws.on('message', (data: Buffer) => {
                try {
                    const event: ProgressEvent = JSON.parse(data.toString());
                    this.emit('event', event);

                    // Emit specific event types
                    if (event.event === 'progress') {
                        this.emit('progress', event);
                    } else if (event.event === 'error') {
                        this.emit('error', event);
                    } else if (event.event === 'subscribed') {
                        this.emit('subscribed', event);
                    }
                } catch (err) {
                    console.error('Failed to parse WebSocket message:', err);
                }
            });

            this.ws.on('error', (err) => {
                this.emit('error', { event: 'error', message: String(err) });
            });

            this.ws.on('close', () => {
                this.emit('disconnected');
                this.ws = null;

                // Attempt to reconnect if not manually disconnected
                if (!this.isManualDisconnect && this.reconnectAttempts < this.maxReconnectAttempts) {
                    this.scheduleReconnect();
                }
            });

        } catch (err) {
            this.emit('error', { event: 'error', message: `Failed to connect: ${err}` });
            this.scheduleReconnect();
        }
    }

    private scheduleReconnect(): void {
        if (this.reconnectTimer) {
            return;
        }

        this.reconnectAttempts++;
        const delay = this.reconnectDelay * Math.pow(1.5, this.reconnectAttempts - 1);

        vscode.window.showWarningMessage(
            `AI Reiner: Disconnected. Reconnecting in ${Math.round(delay / 1000)}s... (attempt ${this.reconnectAttempts}/${this.maxReconnectAttempts})`
        );

        this.reconnectTimer = setTimeout(() => {
            this.reconnectTimer = null;
            this.connect();
        }, delay);
    }

    disconnect(): void {
        this.isManualDisconnect = true;
        if (this.reconnectTimer) {
            clearTimeout(this.reconnectTimer);
            this.reconnectTimer = null;
        }
        if (this.ws) {
            this.ws.close();
            this.ws = null;
        }
    }

    subscribe(captureId: string): void {
        this.subscriptions.add(captureId);
        if (this.ws && this.ws.readyState === 1) {
            this.ws.send(JSON.stringify({
                action: 'subscribe',
                capture_id: captureId
            }));
        }
    }

    unsubscribe(captureId: string): void {
        this.subscriptions.delete(captureId);
        if (this.ws && this.ws.readyState === 1) {
            this.ws.send(JSON.stringify({
                action: 'unsubscribe',
                capture_id: captureId
            }));
        }
    }

    sendPing(): void {
        if (this.ws && this.ws.readyState === 1) {
            this.ws.send(JSON.stringify({ action: 'ping' }));
        }
    }

    isConnected(): boolean {
        return this.ws !== null && this.ws.readyState === 1;
    }
}
