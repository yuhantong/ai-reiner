# AI Reiner VS Code Extension

Capture AI conversations from your editor and refine them into structured Markdown documents.

## Features

### Capture Features
- **Capture Selection**: Right-click on selected text to capture and refine
- **Capture from Clipboard**: Paste and refine conversations from clipboard
- **Capture with Options**: Choose document type and topic before capturing
- **Auto-detect Document Type**: Automatically detects research, design, or issue types
- **Context-aware**: Captures workspace, file, and git branch information

### History & Management
- **Capture History Sidebar**: View all captured documents in a dedicated sidebar
- **Quick Actions**: Refine, delete, copy ID, or open documents directly from history
- **Real-time Updates**: Automatic history refresh

### Progress & Feedback
- **Progress Tracking**: Visual feedback during refinement process
- **Real-time Progress**: WebSocket-based live progress updates
- **Status Bar Indicator**: Shows server connection status
- **Error Handling**: Automatic retry with configurable attempts

### Template Management (v1.5)
- **List Templates**: View all built-in and custom templates
- **Edit Templates**: Edit custom templates with Jinja2 syntax highlighting
- **Create Templates**: Create new custom templates
- **Delete Templates**: Remove custom templates
- **Template Copying**: Copy built-in templates as starting point

### Keyboard Shortcuts
| Shortcut | Action |
|----------|--------|
| `Ctrl+Alt+R` | Capture selected text |
| `Ctrl+Alt+Shift+R` | Capture from clipboard |
| `Ctrl+Alt+O` | Capture with options |

## Installation

### From Source

```bash
# Install dependencies
npm install

# Compile the extension
npm run compile

# Package the extension
npm run package
```

### Install in VS Code

1. Press `F5` to launch Extension Development Host
2. Or install the `.vsix` file from the command palette

## Usage

### Capture Selected Text

1. Select text in your editor
2. Right-click and choose "AI Reiner: Capture Selection"
3. Wait for the refinement to complete
4. Open the generated Markdown file

### Capture from Clipboard

1. Copy conversation text to clipboard
2. Open Command Palette (`Ctrl+Shift+P` or `Cmd+Shift+P`)
3. Run "AI Reiner: Capture from Clipboard"

### Configure Server

1. Open Command Palette
2. Run "AI Reiner: Configure Server"
3. Enter your refiner server URL (default: `http://127.0.0.1:7654`)

## Configuration

```json
{
  "aiReiner.serverUrl": "http://127.0.0.1:7654",
  "aiReiner.autoDetectDocumentType": true,
  "aiReiner.defaultDocumentType": "research",
  "aiReiner.maxRetries": 3,
  "aiReiner.retryDelay": 1000,
  "aiReiner.showStatusBar": true
}
```

### Settings

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `serverUrl` | string | `http://127.0.0.1:7654` | URL of the AI Reiner server |
| `autoDetectDocumentType` | boolean | `true` | Auto-detect document type from content |
| `defaultDocumentType` | enum | `research` | Default type when auto-detect is disabled |
| `maxRetries` | number | `3` | Maximum retry attempts for requests |
| `retryDelay` | number | `1000` | Delay between retries in milliseconds |
| `showStatusBar` | boolean | `true` | Show server status in status bar |

## Requirements

- VS Code 1.80.0 or higher
- AI Reiner server running locally or accessible via network

## Development

```bash
# Install dependencies
npm install

# Watch mode for development
npm run watch

# Run tests
npm run test

# Lint code
npm run lint

# Build for production
npm run vscode:prepublish
```

## License

ISC

## Support

For issues and feature requests, please visit the [GitHub repository](https://github.com/your-repo/ai-reiner).
