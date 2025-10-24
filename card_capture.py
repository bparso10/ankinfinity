"""
Card capture module for hooking into Anki's reviewer events.
"""

from typing import Optional, Callable
from anki.cards import Card
from aqt import gui_hooks
from .utils import strip_html, truncate_text


class CardCapture:
    """Captures and manages the current card context during review."""

    def __init__(self):
        self.current_card: Optional[Card] = None
        self.on_card_change_callback: Optional[Callable[[Card], None]] = None
        self._hooks_registered = False

    def register_hooks(self):
        """Register Anki hooks to capture card events."""
        if self._hooks_registered:
            return

        gui_hooks.reviewer_did_show_question.append(self._on_show_question)
        gui_hooks.reviewer_did_show_answer.append(self._on_show_answer)
        self._hooks_registered = True

    def unregister_hooks(self):
        """Unregister Anki hooks."""
        if not self._hooks_registered:
            return

        try:
            gui_hooks.reviewer_did_show_question.remove(self._on_show_question)
            gui_hooks.reviewer_did_show_answer.remove(self._on_show_answer)
        except ValueError:
            pass  # Hook was not in list
        self._hooks_registered = False

    def _on_show_question(self, card: Card):
        """Called when the question (front) side of a card is shown."""
        self.current_card = card
        if self.on_card_change_callback:
            self.on_card_change_callback(card)

    def _on_show_answer(self, card: Card):
        """Called when the answer (back) side of a card is shown."""
        self.current_card = card
        if self.on_card_change_callback:
            self.on_card_change_callback(card)

    def get_card_context(self, include_answer: bool = True) -> str:
        """
        Build a text representation of the current card.

        Args:
            include_answer: Whether to include the back side of the card

        Returns:
            Formatted string with card context
        """
        if not self.current_card:
            return "[No card currently being reviewed]"

        try:
            # Get rendered HTML content
            question_html = self.current_card.question()
            answer_html = self.current_card.answer() if include_answer else ""

            # Strip HTML tags for cleaner text
            question_text = strip_html(question_html)
            answer_text = strip_html(answer_html) if include_answer else ""

            # Build context string
            context_parts = [
                "=== Current Card Context ===",
                f"\nFront: {truncate_text(question_text, 1000)}"
            ]

            if include_answer and answer_text:
                context_parts.append(f"\nBack: {truncate_text(answer_text, 1000)}")

            # Optionally include note fields
            note = self.current_card.note()
            if note:
                context_parts.append("\nNote Fields:")
                for field_name, field_value in note.items():
                    clean_value = strip_html(field_value)
                    if clean_value:
                        context_parts.append(
                            f"  - {field_name}: {truncate_text(clean_value, 200)}"
                        )

            context_parts.append("\n" + "=" * 30)
            return "\n".join(context_parts)

        except Exception as e:
            return f"[Error extracting card context: {str(e)}]"

    def set_on_card_change_callback(self, callback: Callable[[Card], None]):
        """
        Set a callback to be called whenever the card changes.

        Args:
            callback: Function to call with the new card
        """
        self.on_card_change_callback = callback
