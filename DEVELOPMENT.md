# Development Notes

## Project Overview

This is an Anki 25.x add-on that provides an AI-powered chat sidebar using OpenAI's GPT-4.1 and GPT-5 models.

## Architecture

### Core Components

1. **`__init__.py`** - Main entry point
   - Coordinates all components
   - Handles profile loading/unloading
   - Manages QueryOp for background operations
   - Integrates with Anki's hook system

2. **`chat_sidebar.py`** - UI Layer
   - QDockWidget-based chat interface
   - Model selection and settings controls
   - Message display with formatted HTML
   - Input handling and validation

3. **`card_capture.py`** - Card Context
   - Hooks into `reviewer_did_show_question` and `reviewer_did_show_answer`
   - Captures current card state
   - Extracts and formats card content
   - Provides card context for prompts

4. **`openai_client.py`** - API Integration
   - Wraps OpenAI API calls
   - Handles GPT-4.1 (with web search) and GPT-5 (with verbosity/reasoning)
   - Error handling and validation
   - API key management

5. **`utils.py`** - Helper Functions
   - HTML stripping and text extraction
   - Text sanitization for display
   - Text truncation

### Data Flow

```
User Reviews Card
       ↓
Card Hooks Triggered (card_capture.py)
       ↓
Card Context Captured
       ↓
User Asks Question in Sidebar (chat_sidebar.py)
       ↓
Prompt Built with Card Context (__init__.py)
       ↓
QueryOp Dispatched to Background Thread
       ↓
OpenAI API Called (openai_client.py)
       ↓
Response Returned to Main Thread
       ↓
Sidebar Updated with Response (chat_sidebar.py)
```

## Key Design Decisions

### 1. Background Threading with QueryOp

All OpenAI API calls are executed using Anki's `QueryOp` to prevent UI freezing:

```python
QueryOp(
    parent=mw,
    op=query_api,
    success=on_success
).failure(on_failure).without_collection().run_in_background()
```

This ensures the Anki interface remains responsive during network requests.

### 2. Hook Management

Card capture hooks are registered when a profile loads and unregistered when it closes:

```python
gui_hooks.reviewer_did_show_question.append(on_show_question)
gui_hooks.reviewer_did_show_answer.append(on_show_answer)
```

This prevents memory leaks and ensures proper cleanup.

### 3. Model-Specific Parameters

The client adapts parameters based on the selected model:

- **GPT-4.1**: Includes `tools=[{"type": "web_search_preview"}]` when web search is enabled
- **GPT-5**: Includes `verbosity` and `reasoning_effort` parameters

### 4. Configuration Storage

Uses Anki's built-in config management:

```python
config = mw.addonManager.getConfig(__name__)
mw.addonManager.writeConfig(__name__, config)
```

This ensures settings persist across sessions.

### 5. Error Handling

Multi-layered error handling:
- API key validation
- Network error catching
- Rate limit detection
- User-friendly error messages in the UI

## Testing Checklist

When testing this add-on:

- [ ] Install in Anki 25.x
- [ ] Configure valid API key
- [ ] Review a card
- [ ] Send query with card context
- [ ] Test all three models (GPT-5, GPT-5-mini, GPT-4.1)
- [ ] Test web search with GPT-4.1
- [ ] Test verbosity settings
- [ ] Test reasoning effort settings
- [ ] Toggle "Include card context"
- [ ] Clear chat history
- [ ] Test with invalid API key
- [ ] Test with network disconnected
- [ ] Verify sidebar persists visibility state
- [ ] Test on different platforms (Windows, macOS, Linux)

## Common Development Tasks

### Adding a New Model

1. Update `chat_sidebar.py` - add to `model_combo`:
   ```python
   self.model_combo.addItems(["gpt-5", "gpt-5-mini", "gpt-4.1", "new-model"])
   ```

2. Update `openai_client.py` - add model-specific logic in `query()`:
   ```python
   if model.startswith("new-model"):
       params["new_param"] = value
   ```

### Adding a New Setting

1. Add to `config.json`:
   ```json
   {
     "new_setting": "default_value"
   }
   ```

2. Add UI control in `chat_sidebar.py`:
   ```python
   self.new_setting_combo = QComboBox()
   ```

3. Use in `__init__.py`:
   ```python
   new_setting = self.config.get("new_setting", "default")
   ```

### Debugging

Enable Anki's debug mode to see error messages:

1. **Tools > Add-ons**
2. Select the add-on
3. Click **View Files**
4. Check `errors.log` for Python exceptions

Add print statements (they appear in Anki's console):
```python
print(f"DEBUG: {variable}")
```

## Code Style

- Follow PEP 8 for Python code
- Use type hints where appropriate
- Document functions with docstrings
- Keep functions focused and small
- Use meaningful variable names

## Dependencies

### Runtime Dependencies
- `openai>=1.0.0` - OpenAI API client

### Anki Dependencies
- Anki 25.x
- PyQt6 (bundled with Anki)
- Python 3.11+ (bundled with Anki)

## Future Enhancements

Potential features to add:

1. **Conversation History**
   - Save conversations to Anki's database
   - Load previous conversations
   - Search through chat history

2. **Prompt Templates**
   - Pre-defined prompts for common tasks
   - User-customizable templates
   - Quick-select buttons

3. **Batch Processing**
   - Process multiple cards at once
   - Generate explanations for entire decks
   - Export results

4. **Advanced Context**
   - Include related cards
   - Include tags and deck hierarchy
   - Include learning statistics

5. **Custom Tools**
   - Add custom tools beyond web search
   - Image analysis (when supported)
   - Code execution (for programming cards)

6. **Theming**
   - Dark mode support
   - Customizable colors
   - Font size controls

7. **Keyboard Shortcuts**
   - Quick toggle sidebar
   - Send message (Ctrl+Enter)
   - Clear chat (Ctrl+Shift+C)

8. **Statistics**
   - Track API usage
   - Cost estimation
   - Query analytics

## Contributing

When contributing:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request with:
   - Clear description
   - Test results
   - Screenshots (if UI changes)

## License

MIT License - See LICENSE file for details
