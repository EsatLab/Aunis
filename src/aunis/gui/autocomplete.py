"""Registry-backed autocomplete editor for the Aunis scripting frontend."""
from __future__ import annotations

from PySide6 import QtCore, QtGui, QtWidgets

from aunis.core.registry import COMMANDS


class ScriptEditor(QtWidgets.QPlainTextEdit):
    """Plain-text Aunis script editor with command completion.

    Completion entries are generated directly from the shared command registry.
    """

    _KEYWORDS = ("list", "loop", "for", "end")

    def __init__(self, parent: QtWidgets.QWidget | None = None) -> None:
        super().__init__(parent)
        entries = sorted((*self._KEYWORDS, *COMMANDS.keys()))
        self._model = QtCore.QStringListModel(entries, self)
        self.completer = QtWidgets.QCompleter(self._model, self)
        self.completer.setWidget(self)
        self.completer.setCompletionMode(
            QtWidgets.QCompleter.CompletionMode.PopupCompletion
        )
        self.completer.setCaseSensitivity(QtCore.Qt.CaseSensitivity.CaseSensitive)
        self.completer.setFilterMode(QtCore.Qt.MatchFlag.MatchStartsWith)
        self.completer.activated.connect(self._insert_completion)

    def _completion_prefix(self) -> str:
        cursor = self.textCursor()
        block_text = cursor.block().text()
        column = cursor.positionInBlock()
        before_cursor = block_text[:column]
        return before_cursor.rsplit(maxsplit=1)[-1] if before_cursor else ""

    def _insert_completion(self, completion: str) -> None:
        cursor = self.textCursor()
        prefix = self._completion_prefix()
        if prefix:
            cursor.movePosition(
                QtGui.QTextCursor.MoveOperation.Left,
                QtGui.QTextCursor.MoveMode.KeepAnchor,
                len(prefix),
            )
        cursor.insertText(completion)
        self.setTextCursor(cursor)

    def _show_completions(self) -> None:
        prefix = self._completion_prefix()
        if not prefix:
            self.completer.popup().hide()
            return

        self.completer.setCompletionPrefix(prefix)
        if self.completer.completionCount() == 0:
            self.completer.popup().hide()
            return

        popup = self.completer.popup()
        popup.setCurrentIndex(self.completer.completionModel().index(0, 0))
        rect = self.cursorRect()
        rect.setWidth(
            popup.sizeHintForColumn(0)
            + popup.verticalScrollBar().sizeHint().width()
        )
        self.completer.complete(rect)

    def keyPressEvent(self, event: QtGui.QKeyEvent) -> None:
        popup = self.completer.popup()
        if popup.isVisible() and event.key() in {
            QtCore.Qt.Key.Key_Enter,
            QtCore.Qt.Key.Key_Return,
            QtCore.Qt.Key.Key_Tab,
            QtCore.Qt.Key.Key_Backtab,
            QtCore.Qt.Key.Key_Up,
            QtCore.Qt.Key.Key_Down,
        }:
            event.ignore()
            return

        super().keyPressEvent(event)

        if event.text() or event.key() in {
            QtCore.Qt.Key.Key_Backspace,
            QtCore.Qt.Key.Key_Delete,
        }:
            self._show_completions()


# Compatibility alias for the generated UI name. This remains GUI-local and
# does not reintroduce the removed legacy scripting architecture.
TextEditAutoComplete = ScriptEditor
