"""
GPT AI Chat Sidebar for Anki 25.x

This add-on provides an AI-powered chat sidebar that integrates with GPT-4.1 and GPT-5
to help users understand and learn from their Anki cards.
"""

from typing import Optional
from PyQt6.QtWidgets import QAction, QMessageBox, QInputDialog
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon
from aqt import mw, gui_hooks
from aqt.operations import QueryOp
from aqt.utils import showInfo, showWarning, tooltip
from anki.collection import Collection

from .chat_sidebar import ChatSidebar
from .card_capture import CardCapture
from .openai_client import OpenAIClient


class GPTChatAddon:
    """Main add-on class that coordinates all components."""

    def __init__(self):
        self.sidebar: Optional[ChatSidebar] = None
        self.card_capture: Optional[CardCapture] = None
        self.openai_client: Optional[OpenAIClient] = None
        self.config: dict = {}
        self._initialized = False

    def initialize(self):
        """Initialize the add-on components."""
        if self._initialized:
            return

        # Load configuration
        self.config = mw.addonManager.getConfig(__name__) or {}

        # Validate API key
        api_key = self.config.get("openai_api_key", "").strip()
        if not api_key:
            self._prompt_for_api_key()
            api_key = self.config.get("openai_api_key", "").strip()

        # Initialize OpenAI client
        if api_key:
            self.openai_client = OpenAIClient(api_key)

        # Initialize card capture
        self.card_capture = CardCapture()
        self.card_capture.register_hooks()

        # Create and setup chat sidebar
        self._setup_sidebar()

        # Add toolbar action
        self._setup_toolbar()

        self._initialized = True

    def _prompt_for_api_key(self):
        """Prompt the user to enter their OpenAI API key."""
        text, ok = QInputDialog.getText(
            mw,
            "OpenAI API Key Required",
            "Please enter your OpenAI API key:\n\n"
            "You can get one from https://platform.openai.com/api-keys\n\n"
            "API Key:",
        )

        if ok and text.strip():
            self.config["openai_api_key"] = text.strip()
            mw.addonManager.writeConfig(__name__, self.config)
            tooltip("API key saved successfully!")
        else:
            showWarning(
                "No API key provided. The add-on will not work without a valid API key.\n\n"
                "You can add it later in Tools > Add-ons > GPT AI Chat Sidebar > Config"
            )

    def _setup_sidebar(self):
        """Set up the chat sidebar UI."""
        self.sidebar = ChatSidebar(parent=mw)

        # Load settings from config
        self.sidebar.load_settings(self.config)

        # Set the send message callback
        self.sidebar.set_send_callback(self._on_send_message)

        # Add to main window
        mw.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.sidebar)

        # Set initial visibility
        initial_visible = self.config.get("sidebar_visible", False)
        self.sidebar.setVisible(initial_visible)

    def _setup_toolbar(self):
        """Add toolbar action to toggle the sidebar."""
        action = QAction("AI Chat", mw)
        action.setCheckable(True)
        action.setChecked(self.sidebar.isVisible() if self.sidebar else False)
        action.triggered.connect(self._toggle_sidebar)

        # Add to Tools menu
        mw.form.menuTools.addAction(action)

        # Store reference
        self.toolbar_action = action

    def _toggle_sidebar(self):
        """Toggle the visibility of the chat sidebar."""
        if not self.sidebar:
            return

        is_visible = self.sidebar.isVisible()
        self.sidebar.setVisible(not is_visible)

        # Update config
        self.config["sidebar_visible"] = not is_visible
        mw.addonManager.writeConfig(__name__, self.config)

    def _on_send_message(self, message: str, model: str, settings: dict):
        """
        Handle sending a message to the OpenAI API.

        Args:
            message: The user's message
            model: The selected model
            settings: Additional settings (verbosity, reasoning, etc.)
        """
        if not self.openai_client:
            self.sidebar.append_error(
                "OpenAI API key not configured. Please configure it in the add-on settings."
            )
            self.sidebar.set_processing(False)
            return

        # Build the full prompt with card context if enabled
        full_prompt = message
        if settings.get("include_context", True) and self.card_capture:
            card_context = self.card_capture.get_card_context(include_answer=True)
            full_prompt = f"{card_context}\n\nUser question: {message}"

        # Run the API call in the background
        def query_api(col: Collection) -> str:
            """Background operation to query OpenAI API."""
            try:
                response = self.openai_client.query(
                    prompt=full_prompt,
                    model=model,
                    verbosity=settings.get("verbosity", "low"),
                    reasoning_effort=settings.get("reasoning_effort", "high"),
                    enable_web_search=settings.get("enable_web_search", False),
                    search_context_size=self.config.get("search_context_size", "medium")
                )
                return response
            except Exception as e:
                raise e

        def on_success(response: str):
            """Called when the API call succeeds."""
            self.sidebar.append_message("AI", response, is_user=False)
            self.sidebar.set_processing(False)
            self.sidebar.set_status("Response received", duration_ms=2000)

        def on_failure(error: Exception):
            """Called when the API call fails."""
            error_message = str(error)
            self.sidebar.append_error(error_message)
            self.sidebar.set_processing(False)
            self.sidebar.set_status("Error occurred", duration_ms=3000)

        # Execute the query operation in background
        QueryOp(
            parent=mw,
            op=query_api,
            success=on_success
        ).failure(on_failure).without_collection().run_in_background()

    def cleanup(self):
        """Clean up resources when the add-on is unloaded."""
        if self.card_capture:
            self.card_capture.unregister_hooks()


# Global addon instance
_addon_instance: Optional[GPTChatAddon] = None


def get_addon_instance() -> GPTChatAddon:
    """Get or create the global addon instance."""
    global _addon_instance
    if _addon_instance is None:
        _addon_instance = GPTChatAddon()
    return _addon_instance


def on_profile_loaded():
    """Initialize the add-on when a profile is loaded."""
    addon = get_addon_instance()
    addon.initialize()


def on_profile_will_close():
    """Clean up when the profile is closed."""
    addon = get_addon_instance()
    addon.cleanup()


# Register hooks
gui_hooks.profile_did_open.append(on_profile_loaded)
gui_hooks.profile_will_close.append(on_profile_will_close)
