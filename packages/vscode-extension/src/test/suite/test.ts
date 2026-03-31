import * as vscode from 'vscode';
import * as assert from 'assert';
import { activate, deactivate } from '../../extension';

suite('AI Reiner Extension Test Suite', () => {
    vscode.window.showInformationMessage('Start all tests.');

    test('Extension should be present', () => {
        assert.ok(vscode.extensions.getExtension('ai-reiner.ai-reiner'));
    });

    test('Extension should activate', async () => {
        const extension = vscode.extensions.getExtension('ai-reiner.ai-reiner');
        assert.ok(extension);
        await extension?.activate();
        assert.strictEqual(extension?.isActive, true);
    });

    test('Capture command should be registered', async () => {
        const commands = await vscode.commands.getCommands(true);
        assert.ok(commands.includes('aiReiner.captureSelection'));
        assert.ok(commands.includes('aiReiner.captureFromClipboard'));
        assert.ok(commands.includes('aiReiner.configure'));
    });
});
