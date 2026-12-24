# LimitLess Autonomous Guardian (LAG)

LAG is an advanced AI assistant that leverages Model Context Protocol (MCP) tools and workflow automation to help users interact with their computer and perform complex tasks through natural language.

## 🌟 Key Features

- **Natural Language Interface**: Interact with your computer using natural language commands
- **Smart Workflow Automation**: Combines multiple tools dynamically based on user intent
- **Distributed Control**: Remote device control capabilities through secure runner scripts
- **Persistent Memory**: Maintains context and remembers file locations and user preferences
- **Modular Tool System**: Extensible architecture for adding new capabilities

## 🛠 Technology Stack

- **Frontend**: Vite + React + TypeScript + Tailwind CSS
- **Backend**: FastAPI (Python) for AI orchestration
- **AI Model**: Google Gemini 2.5 Flash
- **Workflow Engine**: Custom workflow orchestrator (similar to n8n)
- **Tools**: Hybrid TypeScript + Python MCP tools
- **Runner**: Secure device control client

## 📁 Project Structure

```
/
├── client/                  # Frontend Vite + React application
│   └── src/
│       ├── components/     # React components
│       └── workflows/      # Frontend workflow definitions
├── server/                 # FastAPI backend
│   ├── ai/                # AI orchestration and Gemini integration
│   └── api/               # API endpoints
├── mcp-tools/             # Model Context Protocol tools
│   ├── typescript/        # TypeScript-based tools
│   └── python/           # Python-based tools
├── workflows/             # Workflow definitions and templates
├── runner/               # Device control client
└── docs/                # Documentation
```

## 🎯 Example Use Cases

### 1. Music Download and Playback
```
User: "Hey LAG, can you download this song for me?"
LAG: [Uses websearch + file-extractor + filesaver tools]
     "I found the song. Would you like me to save it in your Music folder?"
User: "Yes please"
LAG: [Stores file location in memory]
     "Done! Saved to ~/Music/song.mp3"

Later...
User: "LAG, play that song I downloaded earlier"
LAG: [Uses filefetcherlocal + media-player tools]
     "Playing the song from ~/Music/song.mp3"
```

### 2. Document Search
```
User: "Hey LAG, find all PDFs about security"
LAG: [Uses filescan + content-analyzer tools]
     "Found 3 PDFs related to security. Here are their locations..."
```

## 🔒 Security & Remote Control

When LAG is hosted on a remote machine, it provides a secure runner script that allows controlled access to your device:

```bash
# Example runner command
lag-runner --token=<secure-token> --allowed-tools="filescan,media-player"
```

The runner:
- Establishes a secure connection to LAG server
- Only allows pre-approved tool execution
- Can be terminated at any time
- Maintains an audit log of all actions

## 🛠 Tool Categories

1. **File Operations**
   - FileScan
   - FileExtractor
   - FileSaver
   - FileAnalyzer

2. **Media Tools**
   - MediaPlayer
   - MediaDownloader
   - MediaConverter

3. **Web Tools**
   - WebSearch
   - WebScraper
   - WebDownloader

4. **System Tools**
   - ProcessManager
   - DeviceInfo
   - NetworkScanner

## 🔄 Workflow System

LAG uses a dynamic workflow system that:
1. Analyzes user intent
2. Breaks down tasks into steps
3. Selects appropriate tools
4. Chains tools together
5. Handles errors and retries
6. Maintains context between steps

## 🚀 Getting Started

[Installation and setup instructions will be added as development progresses]

## 🤝 Contributing

We welcome contributions! Check out our contributing guidelines to get started.

## 📜 License

This project is licensed under the MIT License - see the LICENSE file for details.

<!-- verify-lane 5764b26b push C to PR1 after retry-approve -->
