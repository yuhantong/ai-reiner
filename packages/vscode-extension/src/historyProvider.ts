/**
 * History Provider for AI Reiner
 *
 * Manages the tree view of captured conversations
 */

import * as vscode from 'vscode';
import fetch from 'node-fetch';

export interface CaptureItem {
    id: string;
    type: string;
    topic: string | null;
    source: string;
    messageCount: number;
    createdAt: string;
    refined: boolean;
    refinedCount: number;
    markdownPath?: string;
}

export class HistoryProvider {
    private _onDidChangeTreeData = new vscode.EventEmitter<CaptureItem | undefined | void>();
    readonly onDidChangeTreeData = this._onDidChangeTreeData.event;

    private captures: CaptureItem[] = [];
    private serverUrl: string;

    constructor(serverUrl: string) {
        this.serverUrl = serverUrl;
    }

    refresh(): void {
        this.fetchCaptures();
        this._onDidChangeTreeData.fire();
    }

    async fetchCaptures(): Promise<void> {
        try {
            const response = await fetch(`${this.serverUrl}/api/v1/captures?limit=100`);
            if (response.ok) {
                const data = await response.json();
                this.captures = data.captures.map((c: any) => ({
                    id: c.id,
                    type: c.type,
                    topic: c.topic,
                    source: c.source,
                    messageCount: c.message_count,
                    createdAt: c.created_at,
                    refined: c.refined || false,
                    refinedCount: c.refined_count || 0,
                }));
            }
        } catch (error) {
            console.error('Failed to fetch captures:', error);
        }
    }

    getTreeItem(element: CaptureItem): vscode.TreeItem {
        const treeItem = new vscode.TreeItem(
            element.topic || 'Untitled',
            vscode.TreeItemCollapsibleState.None
        );

        // Icon based on type
        const typeIcons: { [key: string]: string } = {
            'research': '$(book)',
            'design': '$(symbol-interface)',
            'issue': '$(bug)'
        };
        treeItem.iconPath = new vscode.ThemeIcon(typeIcons[element.type] || '$(file)');

        // Description
        const date = new Date(element.createdAt);
        const dateStr = date.toLocaleDateString();
        const refineStatus = element.refined ? '$(check)' : '$(clock)';
        treeItem.description = `${dateStr} ${refineStatus}`;

        // Tooltip
        treeItem.tooltip = `
ID: ${element.id}
Type: ${element.type}
Source: ${element.source}
Messages: ${element.messageCount}
Created: ${element.createdAt}
Refined: ${element.refined ? 'Yes (v' + element.refinedCount + ')' : 'No'}
        `.trim();

        // Context value
        treeItem.contextValue = 'captureItem';
        treeItem.id = element.id;

        return treeItem;
    }

    getChildren(element?: CaptureItem): Thenable<CaptureItem[]> {
        if (element) {
            return Promise.resolve([]);
        }
        return Promise.resolve(this.captures);
    }

    getCaptureById(id: string): CaptureItem | undefined {
        return this.captures.find(c => c.id === id);
    }
}

/**
 * Tree Data Provider for VS Code
 */
export class ReinerTreeDataProvider implements vscode.TreeDataProvider<CaptureItem> {
    constructor(private provider: HistoryProvider) {}

    getTreeItem(element: CaptureItem): vscode.TreeItem {
        return this.provider.getTreeItem(element);
    }

    getChildren(element?: CaptureItem): Thenable<CaptureItem[]> {
        return this.provider.getChildren(element);
    }

    refresh(): void {
        this.provider.refresh();
    }
}
