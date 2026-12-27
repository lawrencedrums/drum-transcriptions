"""PROTOTYPE: comment on the engraved music, let Claude edit the source."""

from PyQt6.QtGui import QAction

import extensions
from extensions.actions import ExtensionActionCollection

from .annotator import Annotator


class Actions(ExtensionActionCollection):
    def createActions(self, parent):
        self.comment = QAction(parent)

    def translateUI(self):
        self.comment.setText("Comment on Selection")

    def configure_menu_actions(self):
        self.set_menu_action_list("musicview", [self.comment])


class Extension(extensions.Extension):
    _action_collection_class = Actions
    # settings.conf next to this file
    _settings_config = {"claude": "", "model": "opus"}

    def __init__(self, parent, name):
        super().__init__(parent, name)
        self.annotator = Annotator(self)
        self.action_collection().comment.triggered.connect(self.annotator.comment_selection)
