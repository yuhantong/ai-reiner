# Change Log

All notable changes to the "AI Reiner" extension will be documented in this file.

## [0.6.0] - 2026-03-31

### v1.5 Feature Enhancement Release

#### New Features
- ✨ **Template Management**
  - List all built-in and custom templates
  - Edit custom templates with Jinja2 syntax highlighting
  - Create new custom templates
  - Delete custom templates
  - Copy built-in templates as starting point

- ✨ **WebSocket Real-time Progress**
  - Live progress updates during document refinement
  - Automatic reconnection on disconnect
  - Subscribe to specific capture updates

- ✨ **Status Bar Integration**
  - Server connection status indicator
  - Quick access to server configuration

- ✨ **History Sidebar**
  - View all captured documents
  - Quick actions (refine, delete, open)
  - Auto-refresh on changes

- ✨ **Keyboard Shortcuts**
  - `Ctrl+Alt+R` - Capture selection
  - `Ctrl+Alt+Shift+R` - Capture from clipboard
  - `Ctrl+Alt+O` - Capture with options

#### New Commands
- `AI Reiner: List Templates` - View all available templates
- `AI Reiner: Edit Template` - Edit existing template
- `AI Reiner: New Template` - Create new template
- `AI Reiner: Delete Template` - Delete custom template
- `AI Reiner: Refresh History` - Refresh capture history

#### New Configuration
- `aiReiner.maxRetries` - Maximum retry attempts (default: 3)
- `aiReiner.retryDelay` - Delay between retries in ms (default: 1000)
- `aiReiner.showStatusBar` - Show status bar indicator (default: true)

#### Improvements
- 🎨 Enhanced error handling with automatic retry
- 🎨 Better progress feedback
- 🎨 Jinja2 language support for templates

---

## [0.5.0] - 2026-03-22

### Initial Release (v0.5 MVP)

#### Features
- ✨ Capture selected text via right-click menu
- ✨ Capture from clipboard via command palette
- ✨ Auto-detect document type (research/design/issue)
- ✨ Automatic context collection (workspace, file, git branch)
- ✨ Progress notification during refinement
- ✨ Configurable server URL

#### Commands
- `AI Reiner: Capture Selection` - Capture selected text and refine
- `AI Reiner: Capture from Clipboard` - Capture clipboard content and refine
- `AI Reiner: Configure Server` - Configure the refiner server URL

#### Configuration
- `aiReiner.serverUrl` - Server URL (default: http://127.0.0.1:7654)
- `aiReiner.autoDetectDocumentType` - Auto-detect document type
- `aiReiner.defaultDocumentType` - Default document type

### Known Issues
- Git branch detection requires VS Code Git extension
- Server connection errors show generic messages

### Planned for v0.6
- [x] Status bar indicator
- [x] Custom document type selection
- [ ] Conversation preview before refinement
- [x] Better error handling and retry logic
