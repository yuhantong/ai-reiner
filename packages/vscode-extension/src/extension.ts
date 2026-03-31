/**
 * AI Reiner VS Code Extension
 *
 * Captures AI conversations and refines them into structured Markdown documents
 */

import * as vscode from 'vscode';
import fetch from 'node-fetch';
import { ReinerTreeDataProvider, HistoryProvider, CaptureItem } from './historyProvider';
import { WebSocketClient, ProgressEvent } from './websocketClient';
import { TemplateEditorProvider, TemplateQuickPick, registerJinja2Language, TemplateItem } from './templateEditor';

// Extension commands
const CAPTURE_COMMAND = 'aiReiner.captureSelection';
const CAPTURE_CLIPBOARD_COMMAND = 'aiReiner.captureFromClipboard';
const CAPTURE_WITH_OPTIONS_COMMAND = 'aiReiner.captureWithOptions';
const CONFIGURE_COMMAND = 'aiReiner.configure';
const REFRESH_HISTORY_COMMAND = 'aiReiner.refreshHistory';
const REFINE_CAPTURE_COMMAND = 'aiReiner.refineCapture';
const DELETE_CAPTURE_COMMAND = 'aiReiner.deleteCapture';
const COPY_ID_COMMAND = 'aiReiner.copyCaptureId';
const OPEN_DOC_COMMAND = 'aiReiner.openCaptureDocument';
const TEMPLATE_LIST_COMMAND = 'aiReiner.listTemplates';
const TEMPLATE_EDIT_COMMAND = 'aiReiner.editTemplate';
const TEMPLATE_NEW_COMMAND = 'aiReiner.newTemplate';
const TEMPLATE_DELETE_COMMAND = 'aiReiner.deleteTemplate';

// Server configuration
const DEFAULT_SERVER_URL = 'http://127.0.0.1:7654';

// Global state
let statusBarItem: vscode.StatusBarItem | undefined;
let historyProvider: HistoryProvider | undefined;
let treeDataProvider: ReinerTreeDataProvider | undefined;
let wsClient: WebSocketClient | undefined;
let templateProvider: TemplateEditorProvider | undefined;

export function activate(context: vscode.ExtensionContext) {
    console.log('AI Reiner extension is now active!');

    const serverUrl = getServerUrl();

    // Initialize history provider
    historyProvider = new HistoryProvider(serverUrl);
    treeDataProvider = new ReinerTreeDataProvider(historyProvider);

    // Register tree data provider
    const treeView = vscode.window.createTreeView('aiReinerHistory', {
        treeDataProvider,
        showCollapseAll: false
    });

    // Create status bar item
    statusBarItem = vscode.window.createStatusBarItem(vscode.StatusBarAlignment.Right, 100);
    statusBarItem.command = 'aiReiner.configure';
    updateStatusBar(true);
    statusBarItem.show();

    // Initialize WebSocket client
    wsClient = new WebSocketClient(serverUrl);

    // Set up WebSocket event handlers
    wsClient.on('connected', () => {
        console.log('WebSocket connected');
    });

    wsClient.on('disconnected', () => {
        console.log('WebSocket disconnected');
    });

    wsClient.on('progress', (event: ProgressEvent) => {
        // Show progress notification
        if (event.progress !== undefined && event.message) {
            vscode.window.withProgress({
                location: vscode.ProgressLocation.Notification,
                title: `AI Reiner: ${event.message}`,
                cancellable: false
            }, (progress) => {
                progress.report({ increment: event.progress, message: event.message });
                return new Promise(() => {}); // Keep notification visible
            });
        }
    });

    wsClient.on('error', (event: ProgressEvent) => {
        if (event.message) {
            vscode.window.showErrorMessage(`AI Reiner Error: ${event.message}`);
        }
    });

    // Connect to WebSocket
    wsClient.connect().catch(err => {
        console.error('Failed to connect WebSocket:', err);
    });

    // Register commands
    const commands = [
        // Capture commands
        vscode.commands.registerCommand(CAPTURE_COMMAND, async () => {
            await captureSelectedText(false);
        }),
        vscode.commands.registerCommand(CAPTURE_CLIPBOARD_COMMAND, async () => {
            await captureFromClipboard(false);
        }),
        vscode.commands.registerCommand(CAPTURE_WITH_OPTIONS_COMMAND, async () => {
            await captureWithOptions();
        }),

        // Configure command
        vscode.commands.registerCommand(CONFIGURE_COMMAND, async () => {
            await configureServer();
        }),

        // History commands
        vscode.commands.registerCommand(REFRESH_HISTORY_COMMAND, async () => {
            await refreshHistory();
        }),
        vscode.commands.registerCommand(REFINE_CAPTURE_COMMAND, async (item: CaptureItem) => {
            await refineCapture(item);
        }),
        vscode.commands.registerCommand(DELETE_CAPTURE_COMMAND, async (item: CaptureItem) => {
            await deleteCapture(item);
        }),
        vscode.commands.registerCommand(COPY_ID_COMMAND, async (item: CaptureItem) => {
            await copyCaptureId(item);
        }),
        vscode.commands.registerCommand(OPEN_DOC_COMMAND, async (item: CaptureItem) => {
            await openCaptureDocument(item);
        }),

        // Template commands
        vscode.commands.registerCommand(TEMPLATE_LIST_COMMAND, async () => {
            await listTemplates();
        }),
        vscode.commands.registerCommand(TEMPLATE_EDIT_COMMAND, async () => {
            await editTemplate();
        }),
        vscode.commands.registerCommand(TEMPLATE_NEW_COMMAND, async () => {
            await newTemplate();
        }),
        vscode.commands.registerCommand(TEMPLATE_DELETE_COMMAND, async () => {
            await deleteTemplate();
        }),
    ];

    // Initialize template editor provider
    templateProvider = new TemplateEditorProvider(serverUrl);

    // Register Jinja2 language configuration
    context.subscriptions.push(registerJinja2Language());

    context.subscriptions.push(...commands, treeView, statusBarItem);

    // Initial history fetch and status check
    refreshHistory();
    checkServerStatus();

    // Periodic status check
    const statusCheckInterval = setInterval(async () => {
        await checkServerStatus();
    }, 30000); // Every 30 seconds

    context.subscriptions.push({
        dispose: () => clearInterval(statusCheckInterval)
    });

    // Show activation message
    vscode.window.showInformationMessage('AI Reiner extension activated! Press Ctrl+Alt+R to capture.');
}

export function deactivate() {
    console.log('AI Reiner extension is now deactivated!');
    if (wsClient) {
        wsClient.disconnect();
    }
    if (statusBarItem) {
        statusBarItem.dispose();
    }
}

/**
 * Update status bar indicator
 */
function updateStatusBar(isOnline: boolean) {
    if (!statusBarItem) {
        return;
    }

    if (isOnline) {
        statusBarItem.text = '$(check) AI Reiner';
        statusBarItem.tooltip = 'AI Reiner: Online';
        statusBarItem.backgroundColor = undefined;
    } else {
        statusBarItem.text = '$(error) AI Reiner';
        statusBarItem.tooltip = 'AI Reiner: Offline - Click to configure';
        statusBarItem.backgroundColor = new vscode.ThemeColor('statusBarItem.errorBackground');
    }
}

/**
 * Check server status
 */
async function checkServerStatus(): Promise<boolean> {
    try {
        const serverUrl = getServerUrl();
        const response = await fetch(`${serverUrl}/health`, {
            method: 'GET',
            timeout: 5000
        });

        const isOnline = response.ok;
        updateStatusBar(isOnline);
        return isOnline;
    } catch {
        updateStatusBar(false);
        return false;
    }
}

/**
 * Refresh history panel
 */
async function refreshHistory() {
    if (historyProvider) {
        await historyProvider.fetchCaptures();
        historyProvider.refresh();
    }
}

/**
 * Capture with options (type and topic selection)
 */
async function captureWithOptions() {
    const editor = vscode.window.activeTextEditor;
    const selectedText = editor?.document.getText(editor.selection);

    // Get content (selection or clipboard)
    let content = selectedText;
    let source = 'vscode';

    if (!content || content.trim().length === 0) {
        const clipboardText = await vscode.env.clipboard.readText();
        if (clipboardText && clipboardText.trim().length > 0) {
            const useClipboard = await vscode.window.showQuickPick(
                ['Yes', 'No'],
                {
                    placeHolder: 'No text selected. Use clipboard content?'
                }
            );
            if (useClipboard === 'Yes') {
                content = clipboardText;
                source = 'clipboard';
            }
        }
    }

    if (!content || content.trim().length === 0) {
        vscode.window.showWarningMessage('No text selected and clipboard is empty.');
        return;
    }

    // Select document type
    const config = vscode.workspace.getConfiguration('aiReiner');
    const autoDetect = config.get<boolean>('autoDetectDocumentType', true);
    let docType = config.get<string>('defaultDocumentType', 'research');

    if (!autoDetect) {
        const typeOptions = [
            { label: '$(book) Research', value: 'research', description: 'Research notes and analysis' },
            { label: '$(symbol-interface) Design', value: 'design', description: 'Design documents and architecture' },
            { label: '$(bug) Issue', value: 'issue', description: 'Bug reports and troubleshooting' }
        ];

        const selected = await vscode.window.showQuickPick(typeOptions, {
            placeHolder: 'Select document type'
        });

        if (selected) {
            docType = selected.value;
        } else {
            return; // Cancelled
        }
    }

    // Input topic
    const guessedTopic = guessTopic(content);
    const topic = await vscode.window.showInputBox({
        placeHolder: 'Enter topic (optional)',
        value: guessedTopic || '',
        prompt: 'Enter a topic for this document'
    });

    if (topic === undefined) {
        return; // Cancelled
    }

    // Perform capture
    try {
        await performCapture(content, source, docType, topic || undefined);
    } catch (error: any) {
        vscode.window.showErrorMessage(`Failed to capture: ${error.message}`);
    }
}

/**
 * Capture selected text
 */
async function captureSelectedText(showOptions: boolean = false) {
    if (showOptions) {
        await captureWithOptions();
        return;
    }

    const editor = vscode.window.activeTextEditor;
    if (!editor) {
        vscode.window.showWarningMessage('No active editor found. Please select some text first.');
        return;
    }

    const selection = editor.selection;
    const selectedText = editor.document.getText(selection);

    if (!selectedText || selectedText.trim().length === 0) {
        vscode.window.showWarningMessage('No text selected. Please select some text first.');
        return;
    }

    try {
        const context = await getCaptureContext(editor);
        const serverUrl = getServerUrl();
        const docType = guessDocumentType(selectedText);

        await performCapture(selectedText, 'vscode', docType, undefined, context);
    } catch (error: any) {
        vscode.window.showErrorMessage(`Failed to capture: ${error.message}`);
    }
}

/**
 * Capture text from clipboard
 */
async function captureFromClipboard(showOptions: boolean = false) {
    if (showOptions) {
        await captureWithOptions();
        return;
    }

    const clipboardText = await vscode.env.clipboard.readText();

    if (!clipboardText || clipboardText.trim().length === 0) {
        vscode.window.showWarningMessage('Clipboard is empty.');
        return;
    }

    try {
        const context = await getCaptureContext();
        const docType = guessDocumentType(clipboardText);

        await performCapture(clipboardText, 'clipboard', docType, undefined, context);
    } catch (error: any) {
        vscode.window.showErrorMessage(`Failed to capture: ${error.message}`);
    }
}

/**
 * Perform capture with retry logic
 */
async function performCapture(
    content: string,
    source: string,
    docType: string,
    topic?: string,
    context?: any,
    autoRefine: boolean = true
) {
    const config = vscode.workspace.getConfiguration('aiReiner');
    const maxRetries = config.get<number>('maxRetries', 3);
    const retryDelay = config.get<number>('retryDelay', 1000);

    let lastError: Error | undefined;

    for (let attempt = 1; attempt <= maxRetries; attempt++) {
        try {
            const serverUrl = getServerUrl();

            await vscode.window.withProgress(
                {
                    location: vscode.ProgressLocation.Notification,
                    title: 'AI Reiner',
                    cancellable: false,
                },
                async (progress) => {
                    if (attempt > 1) {
                        progress.report({ message: `Retrying... (Attempt ${attempt}/${maxRetries})` });
                    } else {
                        progress.report({ message: 'Capturing conversation...' });
                    }

                    // Parse and capture
                    const messages = parseConversation(content);
                    const captureContext = context || await getCaptureContext();

                    const captureResponse = await withRetry(
                        () => captureConversation(serverUrl, content, captureContext, docType, topic),
                        maxRetries,
                        retryDelay
                    );

                    if (autoRefine) {
                        progress.report({ message: 'Refining conversation...' });

                        const refineResult = await withRetry(
                            () => refineConversation(serverUrl, captureResponse.id),
                            maxRetries,
                            retryDelay
                        );

                        // Show result
                        const result = await vscode.window.showInformationMessage(
                            `Document created: ${refineResult.markdown_path}`,
                            'Open',
                            'Copy Path',
                            'View History'
                        );

                        if (result === 'Open') {
                            vscode.env.openExternal(vscode.Uri.file(refineResult.markdown_path));
                        } else if (result === 'Copy Path') {
                            await vscode.env.clipboard.writeText(refineResult.markdown_path);
                        } else if (result === 'View History') {
                            await vscode.commands.executeCommand('aiReinerHistory.focus');
                        }
                    } else {
                        vscode.window.showInformationMessage(`Captured: ${captureResponse.id}`);
                    }

                    // Refresh history
                    await refreshHistory();
                }
            );

            return; // Success

        } catch (error: any) {
            lastError = error;
            if (attempt < maxRetries) {
                // Wait before retry
                await new Promise(resolve => setTimeout(resolve, retryDelay));
            }
        }
    }

    // All retries failed
    throw lastError || new Error('Capture failed after multiple attempts');
}

/**
 * Wrapper for retry logic
 */
async function withRetry<T>(
    fn: () => Promise<T>,
    maxRetries: number,
    delay: number
): Promise<T> {
    let lastError: Error | undefined;

    for (let attempt = 1; attempt <= maxRetries; attempt++) {
        try {
            return await fn();
        } catch (error: any) {
            lastError = error;
            if (attempt < maxRetries) {
                await new Promise(resolve => setTimeout(resolve, delay));
            }
        }
    }

    throw lastError;
}

/**
 * Configure server settings
 */
async function configureServer() {
    const config = vscode.workspace.getConfiguration('aiReiner');
    const currentUrl = config.get<string>('serverUrl', DEFAULT_SERVER_URL);

    const url = await vscode.window.showInputBox({
        prompt: 'Enter refiner server URL',
        value: currentUrl,
        placeHolder: 'http://127.0.0.1:7654',
    });

    if (url !== undefined) {
        await config.update('serverUrl', url, vscode.ConfigurationTarget.Global);
        vscode.window.showInformationMessage(`Server URL updated to: ${url}`);

        // Update history provider with new URL
        if (historyProvider) {
            (historyProvider as any).serverUrl = url;
            await refreshHistory();
        }

        // Check new server status
        await checkServerStatus();
    }
}

/**
 * Refine a captured document
 */
async function refineCapture(item: CaptureItem) {
    if (!item) {
        return;
    }

    try {
        const serverUrl = getServerUrl();

        // Subscribe to WebSocket updates for this capture
        if (wsClient && wsClient.isConnected()) {
            wsClient.subscribe(item.id);
        }

        await vscode.window.withProgress(
            {
                location: vscode.ProgressLocation.Notification,
                title: 'AI Reiner',
                cancellable: false,
            },
            async (progress) => {
                progress.report({ message: 'Refining document...' });

                const config = vscode.workspace.getConfiguration('aiReiner');
                const maxRetries = config.get<number>('maxRetries', 3);
                const retryDelay = config.get<number>('retryDelay', 1000);

                const result = await withRetry(
                    () => refineConversation(serverUrl, item.id),
                    maxRetries,
                    retryDelay
                );

                // Unsubscribe from WebSocket updates
                if (wsClient && wsClient.isConnected()) {
                    wsClient.unsubscribe(item.id);
                }

                vscode.window.showInformationMessage(
                    `Document refined: ${result.markdown_path}`,
                    'Open'
                ).then(selection => {
                    if (selection === 'Open') {
                        vscode.env.openExternal(vscode.Uri.file(result.markdown_path));
                    }
                });

                await refreshHistory();
            }
        );
    } catch (error: any) {
        // Unsubscribe from WebSocket updates on error
        if (wsClient && wsClient.isConnected()) {
            wsClient.unsubscribe(item.id);
        }
        vscode.window.showErrorMessage(`Failed to refine: ${error.message}`);
    }
}

/**
 * Delete a capture
 */
async function deleteCapture(item: CaptureItem) {
    if (!item) {
        return;
    }

    const confirmed = await vscode.window.showWarningMessage(
        `Delete capture "${item.topic || 'Untitled'}"?`,
        'Delete',
        'Cancel'
    );

    if (confirmed !== 'Delete') {
        return;
    }

    try {
        const serverUrl = getServerUrl();
        const response = await fetch(`${serverUrl}/api/v1/captures/${item.id}`, {
            method: 'DELETE'
        });

        if (response.ok) {
            vscode.window.showInformationMessage('Capture deleted');
            await refreshHistory();
        } else {
            throw new Error(`HTTP ${response.status}`);
        }
    } catch (error: any) {
        vscode.window.showErrorMessage(`Failed to delete: ${error.message}`);
    }
}

/**
 * Copy capture ID to clipboard
 */
async function copyCaptureId(item: CaptureItem) {
    if (!item) {
        return;
    }

    await vscode.env.clipboard.writeText(item.id);
    vscode.window.showInformationMessage(`Copied: ${item.id}`);
}

/**
 * Open the markdown document for a capture
 */
async function openCaptureDocument(item: CaptureItem) {
    if (!item || !item.markdownPath) {
        vscode.window.showInformationMessage('No markdown file associated with this capture');
        return;
    }

    try {
        vscode.env.openExternal(vscode.Uri.file(item.markdownPath));
    } catch (error: any) {
        vscode.window.showErrorMessage(`Failed to open: ${error.message}`);
    }
}

/**
 * Get capture context from current editor
 */
async function getCaptureContext(editor?: vscode.TextEditor): Promise<any> {
    const workspaceFolder = vscode.workspace.workspaceFolders?.[0];
    const workspaceName = workspaceFolder?.name || 'unknown';

    const activeFile = editor?.document.uri.fsPath;
    const gitBranch = await getGitBranch(workspaceFolder?.uri.fsPath);

    const language = editor?.document.languageId;

    return {
        workspace: workspaceName,
        active_file: activeFile,
        git_branch: gitBranch,
        language: language,
    };
}

/**
 * Get current git branch name
 */
async function getGitBranch(workspacePath?: string): Promise<string | undefined> {
    try {
        if (!workspacePath) {
            return undefined;
        }

        const extension = vscode.extensions.getExtension('vscode.git');
        if (!extension) {
            return undefined;
        }

        const gitApi = await extension.activate();
        const repository = gitApi.getRepository(vscode.Uri.file(workspacePath));

        return repository?.state.HEAD?.name;
    } catch {
        return undefined;
    }
}

/**
 * Get server URL from configuration
 */
function getServerUrl(): string {
    const config = vscode.workspace.getConfiguration('aiReiner');
    return config.get<string>('serverUrl', DEFAULT_SERVER_URL);
}

/**
 * Send conversation to server for capture
 */
async function captureConversation(
    serverUrl: string,
    content: string,
    context: any,
    docType?: string,
    topic?: string
): Promise<any> {
    const response = await fetch(`${serverUrl}/api/v1/capture`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            source: 'vscode',
            messages: parseConversation(content),
            context: context,
            type: docType || guessDocumentType(content),
            topic: topic,
        }),
    });

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || `HTTP ${response.status}`);
    }

    return response.json();
}

/**
 * Send captured conversation for refinement
 */
async function refineConversation(serverUrl: string, captureId: string): Promise<any> {
    const response = await fetch(`${serverUrl}/api/v1/refine`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            capture_id: captureId,
        }),
    });

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || `HTTP ${response.status}`);
    }

    return response.json();
}

/**
 * Parse text content into conversation messages
 */
function parseConversation(content: string): Array<{ role: string; content: string }> {
    const lines = content.split('\n');
    const messages: Array<{ role: string; content: string }> = [];
    let currentRole: string | null = null;
    let currentContent: string[] = [];

    // Simple parsing: detect "User:", "Assistant:", "You:", "AI:" prefixes
    for (const line of lines) {
        const trimmedLine = line.trim();
        const lowerLine = trimmedLine.toLowerCase();

        if (lowerLine.startsWith('user:') || lowerLine.startsWith('you:')) {
            if (currentRole && currentContent.length > 0) {
                messages.push({ role: currentRole, content: currentContent.join('\n').trim() });
            }
            currentRole = 'user';
            currentContent = [trimmedLine.replace(/^.*?:/, '').trim()];
        } else if (lowerLine.startsWith('assistant:') || lowerLine.startsWith('ai:') || lowerLine.startsWith('claude:')) {
            if (currentRole && currentContent.length > 0) {
                messages.push({ role: currentRole, content: currentContent.join('\n').trim() });
            }
            currentRole = 'assistant';
            currentContent = [trimmedLine.replace(/^.*?:/, '').trim()];
        } else if (currentRole) {
            currentContent.push(line);
        }
    }

    // Add last message
    if (currentRole && currentContent.length > 0) {
        messages.push({ role: currentRole, content: currentContent.join('\n').trim() });
    }

    // If no parsing detected, treat entire content as user message
    if (messages.length === 0) {
        messages.push({ role: 'user', content: content.trim() });
    }

    return messages;
}

/**
 * Guess document type from content
 */
function guessDocumentType(content: string): string {
    const lowerContent = content.toLowerCase();

    if (lowerContent.includes('bug') || lowerContent.includes('error') || lowerContent.includes('fix') || lowerContent.includes('issue')) {
        return 'issue';
    } else if (lowerContent.includes('design') || lowerContent.includes('architecture') || lowerContent.includes('interface')) {
        return 'design';
    } else {
        return 'research';
    }
}

/**
 * Guess topic from content
 */
function guessTopic(content: string): string | undefined {
    const lines = content.split('\n').filter(l => l.trim());
    if (lines.length === 0) {
        return undefined;
    }

    // Try first line as topic
    const firstLine = lines[0].trim();
    if (firstLine.length > 5 && firstLine.length < 100 && !firstLine.includes(':')) {
        return firstLine;
    }

    return undefined;
}

/**
 * Template Management Functions
 */

/**
 * List all templates
 */
async function listTemplates(): Promise<void> {
    if (!templateProvider) {
        vscode.window.showErrorMessage('Template provider not initialized');
        return;
    }

    try {
        const templates = await templateProvider.listTemplates();

        if (templates.length === 0) {
            vscode.window.showInformationMessage('No templates found');
            return;
        }

        // Show quick pick with templates
        const selected = await TemplateQuickPick.showTemplate(
            templates,
            'Select a template to view details'
        );

        if (selected) {
            const template = await templateProvider.getTemplate(selected.name);
            if (template) {
                // Show template details in a new document
                const doc = await vscode.workspace.openTextDocument({
                    language: 'jinja2',
                    content: `# ${selected.name}\n# ${selected.description}\n# Type: ${selected.type}\n\n${template.content}`
                });
                await vscode.window.showTextDocument(doc);
            }
        }
    } catch (error: any) {
        vscode.window.showErrorMessage(`Failed to list templates: ${error.message}`);
    }
}

/**
 * Edit an existing template
 */
async function editTemplate(): Promise<void> {
    if (!templateProvider) {
        vscode.window.showErrorMessage('Template provider not initialized');
        return;
    }

    try {
        const templates = await templateProvider.listTemplates();

        if (templates.length === 0) {
            vscode.window.showInformationMessage('No templates found');
            return;
        }

        // Show quick pick with templates (only custom templates are editable)
        const customTemplates = templates.filter(t => t.type === 'custom');
        const allTemplates = templates;

        const selected = await TemplateQuickPick.showTemplate(
            allTemplates,
            'Select a template to edit'
        );

        if (!selected) {
            return;
        }

        if (selected.type === 'built-in') {
            const action = await vscode.window.showWarningMessage(
                `'${selected.name}' is a built-in template. Would you like to create a custom copy?`,
                'Create Copy',
                'Cancel'
            );

            if (action === 'Create Copy') {
                await createTemplateCopy(selected.name);
            }
            return;
        }

        // Get template content
        const template = await templateProvider.getTemplate(selected.name);
        if (!template) {
            vscode.window.showErrorMessage(`Template '${selected.name}' not found`);
            return;
        }

        // Show template in editor
        const doc = await vscode.workspace.openTextDocument({
            language: 'jinja2',
            content: template.content
        });

        const editor = await vscode.window.showTextDocument(doc);

        // Save command handler
        const saveHandler = vscode.commands.registerCommand('aiReiner.saveCurrentTemplate', async () => {
            const content = editor.document.getText();
            await templateProvider!.saveTemplate(selected.name, content, template.description);
            vscode.window.showInformationMessage(`Template '${selected.name}' saved successfully`);
        });

        // Add save button to status bar
        const saveButton = vscode.window.createStatusBarItem(vscode.StatusBarAlignment.Right, 200);
        saveButton.text = '$(save) Save Template';
        saveButton.command = 'aiReiner.saveCurrentTemplate';
        saveButton.show();

        // Listen for document close to clean up
        const closeListener = vscode.workspace.onDidCloseTextDocument(closedDoc => {
            if (closedDoc === doc) {
                saveHandler.dispose();
                saveButton.dispose();
                closeListener.dispose();
            }
        });
    } catch (error: any) {
        vscode.window.showErrorMessage(`Failed to edit template: ${error.message}`);
    }
}

/**
 * Create a new template
 */
async function newTemplate(): Promise<void> {
    if (!templateProvider) {
        vscode.window.showErrorMessage('Template provider not initialized');
        return;
    }

    try {
        const name = await vscode.window.showInputBox({
            prompt: 'Enter template name',
            placeHolder: 'my-custom-template',
            validateInput: (value) => {
                if (!value || !value.trim()) {
                    return 'Template name cannot be empty';
                }
                if (!/^[a-zA-Z0-9_-]+$/.test(value)) {
                    return 'Template name can only contain letters, numbers, hyphens, and underscores';
                }
                return null;
            }
        });

        if (!name) {
            return;
        }

        const description = await vscode.window.showInputBox({
            prompt: 'Enter template description (optional)',
            placeHolder: 'My custom template for...'
        });

        // Default template content
        const defaultContent = `---
title: "{{ title }}"
date: "{{ date }}"
tags: {{ tags | tojson }}
project: "{{ project }}"
type: "{{ type }}"
source_id: "{{ source_id }}"
---

## Summary

{{ summary }}

{% if key_points %}
## Key Points

{% for point in key_points %}
- {{ point }}
{% endfor %}
{% endif %}

{% if code_snippets %}
## Code Snippets

{% for snippet in code_snippets %}
### {{ snippet.description | default('Code') }}

\`\`\`{{ snippet.language | default('text') }}
{{ snippet.code }}
\`\`\`

{% endfor %}
{% endif %}

---

*Generated by AI Reiner at {{ timestamp }}*
`;

        // Create new untitled document
        const doc = await vscode.workspace.openTextDocument({
            language: 'jinja2',
            content: defaultContent
        });

        const editor = await vscode.window.showTextDocument(doc);

        // Save handler
        const saveHandler = vscode.commands.registerCommand('aiReiner.saveNewTemplate', async () => {
            const content = editor.document.getText();
            await templateProvider!.saveTemplate(name, content, description || '');
            vscode.window.showInformationMessage(`Template '${name}' created successfully`);
            saveHandler.dispose();
            saveButton.dispose();
        });

        // Add save button to status bar
        const saveButton = vscode.window.createStatusBarItem(vscode.StatusBarAlignment.Right, 200);
        saveButton.text = '$(save) Save as New Template';
        saveButton.command = 'aiReiner.saveNewTemplate';
        saveButton.show();

        // Clean up on document close
        const closeListener = vscode.workspace.onDidCloseTextDocument(closedDoc => {
            if (closedDoc === doc) {
                saveHandler.dispose();
                saveButton.dispose();
                closeListener.dispose();
            }
        });
    } catch (error: any) {
        vscode.window.showErrorMessage(`Failed to create template: ${error.message}`);
    }
}

/**
 * Delete a template
 */
async function deleteTemplate(): Promise<void> {
    if (!templateProvider) {
        vscode.window.showErrorMessage('Template provider not initialized');
        return;
    }

    try {
        const templates = await templateProvider.listTemplates();

        // Only show custom templates for deletion
        const customTemplates = templates.filter(t => t.type === 'custom');

        if (customTemplates.length === 0) {
            vscode.window.showInformationMessage('No custom templates to delete');
            return;
        }

        const selected = await TemplateQuickPick.showTemplate(
            customTemplates,
            'Select a template to delete'
        );

        if (!selected) {
            return;
        }

        const confirmed = await vscode.window.showWarningMessage(
            `Delete template '${selected.name}'? This action cannot be undone.`,
            'Delete',
            'Cancel'
        );

        if (confirmed !== 'Delete') {
            return;
        }

        const deleted = await templateProvider.deleteTemplate(selected.name);

        if (deleted) {
            vscode.window.showInformationMessage(`Template '${selected.name}' deleted successfully`);
        }
    } catch (error: any) {
        vscode.window.showErrorMessage(`Failed to delete template: ${error.message}`);
    }
}

/**
 * Create a copy of a built-in template
 */
async function createTemplateCopy(sourceName: string): Promise<void> {
    if (!templateProvider) {
        vscode.window.showErrorMessage('Template provider not initialized');
        return;
    }

    try {
        const sourceTemplate = await templateProvider.getTemplate(sourceName);
        if (!sourceTemplate) {
            vscode.window.showErrorMessage(`Template '${sourceName}' not found`);
            return;
        }

        const newName = await vscode.window.showInputBox({
            prompt: 'Enter name for the copy',
            placeHolder: `${sourceName}-custom`,
            value: `${sourceName}-custom`,
            validateInput: (value) => {
                if (!value || !value.trim()) {
                    return 'Template name cannot be empty';
                }
                if (!/^[a-zA-Z0-9_-]+$/.test(value)) {
                    return 'Template name can only contain letters, numbers, hyphens, and underscores';
                }
                return null;
            }
        });

        if (!newName) {
            return;
        }

        await templateProvider.saveTemplate(
            newName,
            sourceTemplate.content,
            `Custom copy of ${sourceName}`
        );

        vscode.window.showInformationMessage(`Template '${newName}' created as a copy of '${sourceName}'`);
    } catch (error: any) {
        vscode.window.showErrorMessage(`Failed to create template copy: ${error.message}`);
    }
}

