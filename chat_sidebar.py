"""
Chat sidebar UI implementation using PyQt6.
"""

from typing import Optional, Callable
from PyQt6.QtWidgets import (
    QDockWidget, QWidget, QVBoxLayout, QHBoxLayout,
    QTextBrowser, QPlainTextEdit, QPushButton,
    QComboBox, QLabel, QMessageBox, QCheckBox
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont
from .utils import sanitize_for_display


class ChatSidebar(QDockWidget):
    """A dockable chat sidebar for AI interactions."""

    def __init__(self, parent=None):
        super().__init__("AI Chat Assistant", parent)
        self.setObjectName("GPTChatSidebar")

        # Callbacks
        self.on_send_message: Optional[Callable[[str, str, dict], None]] = None

        # State
        self.is_processing = False
        self.chat_history = []

        # Build UI
        self._setup_ui()

    def _setup_ui(self):
        """Set up the chat sidebar UI components."""
        # Main container
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        # Model selection section
        model_layout = QHBoxLayout()
        model_label = QLabel("Model:")
        self.model_combo = QComboBox()
        self.model_combo.addItems(["gpt-5", "gpt-5-mini", "gpt-4.1"])
        model_layout.addWidget(model_label)
        model_layout.addWidget(self.model_combo)
        layout.addLayout(model_layout)

        # Settings section
        settings_layout = QVBoxLayout()

        # Verbosity setting
        verbosity_layout = QHBoxLayout()
        verbosity_label = QLabel("Verbosity:")
        self.verbosity_combo = QComboBox()
        self.verbosity_combo.addItems(["low", "medium", "high"])
        verbosity_layout.addWidget(verbosity_label)
        verbosity_layout.addWidget(self.verbosity_combo)
        settings_layout.addLayout(verbosity_layout)

        # Reasoning effort setting
        reasoning_layout = QHBoxLayout()
        reasoning_label = QLabel("Reasoning:")
        self.reasoning_combo = QComboBox()
        self.reasoning_combo.addItems(["minimal", "medium", "high"])
        self.reasoning_combo.setCurrentText("high")
        reasoning_layout.addWidget(reasoning_label)
        reasoning_layout.addWidget(self.reasoning_combo)
        settings_layout.addLayout(reasoning_layout)

        # Checkboxes for additional settings
        self.web_search_checkbox = QCheckBox("Enable web search (GPT-4.1)")
        self.web_search_checkbox.setChecked(True)
        settings_layout.addWidget(self.web_search_checkbox)

        self.include_context_checkbox = QCheckBox("Include card context")
        self.include_context_checkbox.setChecked(True)
        settings_layout.addWidget(self.include_context_checkbox)

        layout.addLayout(settings_layout)

        # Chat display area
        self.chat_display = QTextBrowser()
        self.chat_display.setReadOnly(True)
        self.chat_display.setOpenExternalLinks(False)
        font = QFont("Monospace")
        font.setPointSize(10)
        self.chat_display.setFont(font)
        layout.addWidget(self.chat_display, stretch=1)

        # Input area
        self.input_box = QPlainTextEdit()
        self.input_box.setPlaceholderText("Ask a question about the current card...")
        self.input_box.setMaximumHeight(80)
        self.input_box.setTabChangesFocus(True)
        layout.addWidget(self.input_box)

        # Button row
        button_layout = QHBoxLayout()

        self.send_button = QPushButton("Send")
        self.send_button.clicked.connect(self._on_send_clicked)
        self.send_button.setDefault(True)

        self.clear_button = QPushButton("Clear")
        self.clear_button.clicked.connect(self._on_clear_clicked)

        button_layout.addWidget(self.clear_button)
        button_layout.addStretch()
        button_layout.addWidget(self.send_button)

        layout.addLayout(button_layout)

        # Status label
        self.status_label = QLabel("")
        self.status_label.setStyleSheet("color: #666; font-size: 10px;")
        layout.addWidget(self.status_label)

        self.setWidget(container)

        # Set minimum width
        self.setMinimumWidth(300)

    def _on_send_clicked(self):
        """Handle send button click."""
        if self.is_processing:
            return

        user_text = self.input_box.toPlainText().strip()
        if not user_text:
            return

        # Get current settings
        model = self.model_combo.currentText()
        settings = {
            "verbosity": self.verbosity_combo.currentText(),
            "reasoning_effort": self.reasoning_combo.currentText(),
            "enable_web_search": self.web_search_checkbox.isChecked(),
            "include_context": self.include_context_checkbox.isChecked()
        }

        # Append user message to display
        self.append_message("You", user_text, is_user=True)

        # Clear input
        self.input_box.clear()

        # Disable input during processing
        self.set_processing(True)

        # Call the send callback if set
        if self.on_send_message:
            self.on_send_message(user_text, model, settings)

    def _on_clear_clicked(self):
        """Handle clear button click."""
        reply = QMessageBox.question(
            self,
            "Clear Chat",
            "Are you sure you want to clear the chat history?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            self.clear_chat()

    def append_message(self, role: str, text: str, is_user: bool = False):
        """
        Append a message to the chat display.

        Args:
            role: The role/sender of the message (e.g., "You", "AI")
            text: The message text
            is_user: Whether this is a user message
        """
        # Store in history
        self.chat_history.append({"role": role, "text": text})

        # Format and display
        if is_user:
            color = "#2563eb"  # Blue for user
            formatted = (
                f'<div style="margin: 8px 0; padding: 8px; '
                f'background-color: #eff6ff; border-left: 3px solid {color};">'
                f'<b style="color: {color};">{role}:</b><br>'
                f'{sanitize_for_display(text)}'
                f'</div>'
            )
        else:
            color = "#059669"  # Green for AI
            formatted = (
                f'<div style="margin: 8px 0; padding: 8px; '
                f'background-color: #f0fdf4; border-left: 3px solid {color};">'
                f'<b style="color: {color};">{role}:</b><br>'
                f'{sanitize_for_display(text)}'
                f'</div>'
            )

        self.chat_display.append(formatted)

        # Auto-scroll to bottom
        scrollbar = self.chat_display.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def append_error(self, error_message: str):
        """
        Append an error message to the chat display.

        Args:
            error_message: The error message to display
        """
        formatted = (
            f'<div style="margin: 8px 0; padding: 8px; '
            f'background-color: #fef2f2; border-left: 3px solid #dc2626;">'
            f'<b style="color: #dc2626;">Error:</b><br>'
            f'{sanitize_for_display(error_message)}'
            f'</div>'
        )
        self.chat_display.append(formatted)

        # Auto-scroll to bottom
        scrollbar = self.chat_display.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def clear_chat(self):
        """Clear the chat history and display."""
        self.chat_history.clear()
        self.chat_display.clear()
        self.status_label.setText("")

    def set_processing(self, processing: bool):
        """
        Set the processing state of the sidebar.

        Args:
            processing: Whether the sidebar is currently processing a request
        """
        self.is_processing = processing
        self.send_button.setEnabled(not processing)
        self.input_box.setEnabled(not processing)

        if processing:
            self.status_label.setText("Processing...")
            self.send_button.setText("Processing...")
        else:
            self.status_label.setText("")
            self.send_button.setText("Send")

    def set_status(self, message: str, duration_ms: int = 0):
        """
        Set a temporary status message.

        Args:
            message: Status message to display
            duration_ms: How long to show the message (0 = permanent)
        """
        self.status_label.setText(message)

        if duration_ms > 0:
            QTimer.singleShot(duration_ms, lambda: self.status_label.setText(""))

    def load_settings(self, config: dict):
        """
        Load settings from configuration.

        Args:
            config: Configuration dictionary
        """
        if "default_model" in config:
            index = self.model_combo.findText(config["default_model"])
            if index >= 0:
                self.model_combo.setCurrentIndex(index)

        if "verbosity" in config:
            index = self.verbosity_combo.findText(config["verbosity"])
            if index >= 0:
                self.verbosity_combo.setCurrentIndex(index)

        if "reasoning_effort" in config:
            index = self.reasoning_combo.findText(config["reasoning_effort"])
            if index >= 0:
                self.reasoning_combo.setCurrentIndex(index)

        if "enable_web_search" in config:
            self.web_search_checkbox.setChecked(config["enable_web_search"])

        if "include_card_context" in config:
            self.include_context_checkbox.setChecked(config["include_card_context"])

    def set_send_callback(self, callback: Callable[[str, str, dict], None]):
        """
        Set the callback for when a message is sent.

        Args:
            callback: Function to call with (message, model, settings)
        """
        self.on_send_message = callback
