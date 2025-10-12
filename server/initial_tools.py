"""
Initial MCP tools configuration for LAG
"""

INITIAL_TOOLS = [
    # File Operations
    {
        "name": "file_scanner",
        "description": "Scans directories for files matching specific patterns or content",
        "category": "file_ops",
        "requires_auth": True
    },
    {
        "name": "file_analyzer",
        "description": "Analyzes file content, metadata, and extracts relevant information",
        "category": "file_ops",
        "requires_auth": True
    },
    {
        "name": "file_organizer",
        "description": "Organizes files based on type, content, or custom rules",
        "category": "file_ops",
        "requires_auth": True
    },
    {
        "name": "file_converter",
        "description": "Converts files between different formats",
        "category": "file_ops",
        "requires_auth": True
    },
    {
        "name": "file_compressor",
        "description": "Compresses and decompresses files and folders",
        "category": "file_ops",
        "requires_auth": True
    },

    # Media Tools
    {
        "name": "media_player",
        "description": "Plays audio and video files with playback control",
        "category": "media",
        "requires_auth": True
    },
    {
        "name": "media_downloader",
        "description": "Downloads media from supported platforms",
        "category": "media",
        "requires_auth": True
    },
    {
        "name": "media_converter",
        "description": "Converts media files between formats",
        "category": "media",
        "requires_auth": True
    },
    {
        "name": "media_metadata",
        "description": "Reads and writes media metadata",
        "category": "media",
        "requires_auth": True
    },
    {
        "name": "playlist_manager",
        "description": "Manages media playlists and collections",
        "category": "media",
        "requires_auth": True
    },

    # Web Tools
    {
        "name": "web_searcher",
        "description": "Performs web searches and returns relevant results",
        "category": "web",
        "requires_auth": False
    },
    {
        "name": "web_scraper",
        "description": "Extracts data from web pages",
        "category": "web",
        "requires_auth": False
    },
    {
        "name": "web_downloader",
        "description": "Downloads files from web URLs",
        "category": "web",
        "requires_auth": True
    },
    {
        "name": "web_monitor",
        "description": "Monitors web pages for changes",
        "category": "web",
        "requires_auth": False
    },
    {
        "name": "feed_reader",
        "description": "Reads and processes RSS/Atom feeds",
        "category": "web",
        "requires_auth": False
    },

    # System Tools
    {
        "name": "process_manager",
        "description": "Manages system processes and applications",
        "category": "system",
        "requires_auth": True
    },
    {
        "name": "system_monitor",
        "description": "Monitors system resources and performance",
        "category": "system",
        "requires_auth": True
    },
    {
        "name": "network_scanner",
        "description": "Scans network devices and services",
        "category": "system",
        "requires_auth": True
    },
    {
        "name": "service_manager",
        "description": "Manages system services and daemons",
        "category": "system",
        "requires_auth": True
    },
    {
        "name": "backup_manager",
        "description": "Manages system and file backups",
        "category": "system",
        "requires_auth": True
    },

    # Document Tools
    {
        "name": "pdf_reader",
        "description": "Reads and extracts content from PDF files",
        "category": "document",
        "requires_auth": True
    },
    {
        "name": "document_converter",
        "description": "Converts between document formats",
        "category": "document",
        "requires_auth": True
    },
    {
        "name": "text_extractor",
        "description": "Extracts text from various file formats",
        "category": "document",
        "requires_auth": True
    },
    {
        "name": "ocr_tool",
        "description": "Performs optical character recognition",
        "category": "document",
        "requires_auth": True
    },
    {
        "name": "document_summarizer",
        "description": "Generates summaries of document content",
        "category": "document",
        "requires_auth": True
    },

    # Image Tools
    {
        "name": "image_processor",
        "description": "Processes and modifies images",
        "category": "image",
        "requires_auth": True
    },
    {
        "name": "image_analyzer",
        "description": "Analyzes image content and metadata",
        "category": "image",
        "requires_auth": True
    },
    {
        "name": "image_converter",
        "description": "Converts between image formats",
        "category": "image",
        "requires_auth": True
    },
    {
        "name": "screenshot_tool",
        "description": "Captures and manages screenshots",
        "category": "image",
        "requires_auth": True
    },
    {
        "name": "image_organizer",
        "description": "Organizes images based on content and metadata",
        "category": "image",
        "requires_auth": True
    },

    # Communication Tools
    {
        "name": "email_sender",
        "description": "Sends emails through configured providers",
        "category": "communication",
        "requires_auth": True
    },
    {
        "name": "notification_manager",
        "description": "Manages system and application notifications",
        "category": "communication",
        "requires_auth": True
    },
    {
        "name": "chat_connector",
        "description": "Connects to chat platforms and services",
        "category": "communication",
        "requires_auth": True
    },
    {
        "name": "sms_sender",
        "description": "Sends SMS messages through configured providers",
        "category": "communication",
        "requires_auth": True
    },
    {
        "name": "voip_manager",
        "description": "Manages VoIP calls and services",
        "category": "communication",
        "requires_auth": True
    },

    # Development Tools
    {
        "name": "code_analyzer",
        "description": "Analyzes code and provides insights",
        "category": "development",
        "requires_auth": True
    },
    {
        "name": "git_manager",
        "description": "Manages Git repositories and operations",
        "category": "development",
        "requires_auth": True
    },
    {
        "name": "docker_manager",
        "description": "Manages Docker containers and images",
        "category": "development",
        "requires_auth": True
    },
    {
        "name": "api_tester",
        "description": "Tests APIs and endpoints",
        "category": "development",
        "requires_auth": True
    },
    {
        "name": "database_tool",
        "description": "Manages database operations",
        "category": "development",
        "requires_auth": True
    },

    # Security Tools
    {
        "name": "password_manager",
        "description": "Manages secure passwords and credentials",
        "category": "security",
        "requires_auth": True
    },
    {
        "name": "encryption_tool",
        "description": "Encrypts and decrypts files and data",
        "category": "security",
        "requires_auth": True
    },
    {
        "name": "security_scanner",
        "description": "Scans for security vulnerabilities",
        "category": "security",
        "requires_auth": True
    },
    {
        "name": "firewall_manager",
        "description": "Manages firewall rules and settings",
        "category": "security",
        "requires_auth": True
    },
    {
        "name": "certificate_manager",
        "description": "Manages SSL/TLS certificates",
        "category": "security",
        "requires_auth": True
    },

    # Automation Tools
    {
        "name": "task_scheduler",
        "description": "Schedules and manages automated tasks",
        "category": "automation",
        "requires_auth": True
    },
    {
        "name": "workflow_executor",
        "description": "Executes defined workflows",
        "category": "automation",
        "requires_auth": True
    },
    {
        "name": "macro_recorder",
        "description": "Records and plays back user actions",
        "category": "automation",
        "requires_auth": True
    },
    {
        "name": "batch_processor",
        "description": "Processes batch operations",
        "category": "automation",
        "requires_auth": True
    },
    {
        "name": "integration_manager",
        "description": "Manages third-party service integrations",
        "category": "automation",
        "requires_auth": True
    }
]