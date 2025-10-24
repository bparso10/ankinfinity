# GPT AI Chat Sidebar for Anki

An AI-powered chat sidebar for Anki 25.x that integrates GPT-4.1 and GPT-5 to help you learn and understand your flashcards better.

## Features

- **AI-Powered Assistance**: Get help understanding difficult concepts, translations, explanations, and more
- **Context-Aware**: Automatically includes your current card's content in queries
- **Multiple Models**: Support for GPT-5, GPT-5-mini, and GPT-4.1
- **Web Search**: Enable web search for GPT-4.1 to get up-to-date information
- **Customizable**: Adjust verbosity and reasoning effort to suit your needs
- **Native Integration**: Dockable sidebar that integrates seamlessly with Anki's interface
- **Non-Blocking**: All API calls run in background threads to keep Anki responsive

## Requirements

- Anki 25.x or later
- Python 3.11+
- OpenAI API key (get one from https://platform.openai.com/api-keys)
- `openai` Python package

## Installation

1. Download this add-on folder
2. Copy it to your Anki add-ons directory:
   - Windows: `%APPDATA%\Anki2\addons25\`
   - macOS: `~/Library/Application Support/Anki2/addons25/`
   - Linux: `~/.local/share/Anki2/addons25/`

3. Install the OpenAI Python package:
   ```bash
   pip install openai
   ```

4. Restart Anki

5. When prompted, enter your OpenAI API key

## Usage

### Opening the Sidebar

- Go to **Tools > AI Chat** to toggle the sidebar visibility
- The sidebar will dock to the right side of Anki's main window

### Asking Questions

1. Review a card in Anki
2. Type your question in the input box at the bottom of the sidebar
3. Click **Send** or press Enter
4. The AI will respond with context from your current card

### Configuration

Access configuration via **Tools > Add-ons > GPT AI Chat Sidebar > Config**

Available settings:

- **openai_api_key**: Your OpenAI API key
- **default_model**: Default AI model (gpt-5, gpt-5-mini, gpt-4.1)
- **verbosity**: Response detail level (low, medium, high)
- **reasoning_effort**: Depth of reasoning (minimal, medium, high)
- **enable_web_search**: Enable web search for GPT-4.1
- **search_context_size**: Web context size (low, medium, high)
- **include_card_context**: Include card content in prompts
- **sidebar_visible**: Show sidebar on startup

### Model Settings

**GPT-5 / GPT-5-mini**:
- Supports `verbosity` and `reasoning_effort` parameters
- Best for: Deep understanding, complex explanations
- Recommended: verbosity="low", reasoning_effort="high" for concise but well-reasoned answers

**GPT-4.1**:
- Supports web search via `enable_web_search`
- Best for: Current information, fact-checking
- Can search the web when enabled

### Example Use Cases

- **Language Learning**: "Translate this sentence and explain the grammar"
- **Medical Terms**: "Explain this medical condition in simple terms"
- **Historical Context**: "What was happening in the world when this event occurred?"
- **Concept Explanation**: "Explain this concept as if I'm a beginner"
- **Memory Techniques**: "Suggest a mnemonic to remember this"

## Privacy & Security

This add-on sends your card content to OpenAI's servers when you submit queries with "Include card context" enabled. Please:

- Review OpenAI's privacy policy and terms of service
- Do not use with sensitive or confidential information
- Disable "Include card context" if you prefer not to send card data
- Keep your API key secure and never share it

## Troubleshooting

### "OpenAI API key not configured"
- Go to **Tools > Add-ons > GPT AI Chat Sidebar > Config**
- Add your API key to the `openai_api_key` field
- Restart Anki

### "Authentication failed"
- Verify your API key is correct
- Check that your OpenAI account has API access
- Ensure you have available credits

### "Rate limit exceeded"
- You've hit OpenAI's rate limits
- Wait a few minutes and try again
- Consider upgrading your OpenAI plan

### "Import Error: openai package not found"
- Install the package: `pip install openai`
- Restart Anki

## Development

### Project Structure

```
ankinfinity/
├── __init__.py           # Main entry point
├── manifest.json         # Add-on metadata
├── config.json          # Default configuration
├── config.md            # Configuration documentation
├── chat_sidebar.py      # Chat UI implementation
├── card_capture.py      # Card event hooks
├── openai_client.py     # OpenAI API client
├── utils.py             # Utility functions
└── README.md            # This file
```

### Architecture

1. **Card Capture**: Hooks into `reviewer_did_show_question` and `reviewer_did_show_answer`
2. **Chat UI**: PyQt6 QDockWidget with input/output areas
3. **Background Processing**: Uses `QueryOp` to run API calls without blocking UI
4. **OpenAI Integration**: Supports GPT-4.1 and GPT-5 with appropriate parameters

## License

[Add your license here]

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## Acknowledgments

- Built for Anki 25.x using the official Anki API
- Powered by OpenAI's GPT models
- Inspired by the need for better study assistance

## Support

For issues, questions, or feature requests, please visit the GitHub repository.
