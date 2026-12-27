"""Connects the Music View, the comments and Claude.

A comment hangs on to its notes through QTextCursors in the source, the same
way point-and-click does, so it follows them through edits and re-engraving.
"""

import base64
import re

from PyQt6.QtCore import QBuffer, QEvent, QObject, QPoint, QRect, QRectF, QSize, QTimer, Qt, pyqtSignal
from PyQt6.QtGui import QTextCursor
from PyQt6.QtWidgets import QRubberBand

import app
import documentinfo
import engrave
import panelmanager
from musicview import pointandclick

from . import assistant, marks
from .sidebar import Sidebar


def utf16_length(text):
    """Qt counts text positions in UTF-16 units, Python in characters."""
    return len(text.encode("utf-16-le")) // 2


class Comment:
    def __init__(self, number, document, page, area, anchors):
        self.number = number
        self.document = document    # the text document
        self.page = page            # page index
        self.area = area            # QRectF, fractions of the page
        self.anchors = anchors      # [(QTextCursor, n)]: the n-th engraving of that source position
        self.thread = []            # [("you" or "claude", text)]
        self.state = "open"         # open, question, done


class Annotator(QObject):
    changed = pyqtSignal()

    def __init__(self, extension):
        super().__init__(extension)
        self._extension = extension
        self._comments = []
        self._request = None
        self._review = None     # the applied change, until Keep or Undo
        self._editor = None
        self._widgets = []
        self._origin = self._band = None
        self.status = ""
        app.documentClosed.connect(self._document_closed)
        app.jobFinished.connect(self._job_finished)
        # the main window is still being built
        QTimer.singleShot(0, self._attach)

    # ---- Music View

    def _attach(self):
        self._panel = panelmanager.manager(self._extension.mainwindow()).musicview
        self.view = self._panel.widget().view
        self.view.viewport().installEventFilter(self)
        self._chooser = self._panel.actionCollection.music_document_select
        self._chooser.currentDocumentChanged.connect(self._relocate)
        self._chooser.documentClosed.connect(self._redraw)
        self._extension.mainwindow().currentDocumentChanged.connect(lambda *a: self._refresh())
        self._panel.widget().layout().addWidget(Sidebar(self))
        self._refresh()

    def document(self):
        """The text document whose music is shown."""
        return self._chooser._document if hasattr(self, "_chooser") else None

    def eventFilter(self, viewport, ev):
        kind = ev.type()
        if (kind == QEvent.Type.MouseButtonPress and ev.button() == Qt.MouseButton.LeftButton
                and ev.modifiers() == Qt.KeyboardModifier.AltModifier and self.view.pageCount()):
            if self.busy() or self.reviewing():
                return True
            self._origin = ev.position().toPoint()
            self._band = QRubberBand(QRubberBand.Shape.Rectangle, viewport)
            return True
        if self._origin is not None:
            if kind == QEvent.Type.MouseMove:
                self._band.setGeometry(QRect(self._origin, ev.position().toPoint()).normalized())
                self._band.show()
                return True
            if kind == QEvent.Type.MouseButtonRelease:
                rect = QRect(self._origin, ev.position().toPoint()).normalized()
                self._band.deleteLater()
                self._origin = self._band = None
                self._mark(rect.translated(-self.view.layoutPosition()))
                return True
        return False

    def comment_selection(self):
        """Comment on the area selected with the right mouse button."""
        rubberband = self.view.rubberband()
        rect = QRect(rubberband.selection())
        rubberband.clearSelection()
        if rect and not self.busy() and not self.reviewing():
            self._mark(rect)

    def _mark(self, rect):
        """Start a comment on a rectangle in layout coordinates."""
        pages = list(self.view.pageLayout().pagesAt(rect))
        if not pages:
            return
        page = max(pages, key=lambda p: (s := p.geometry().intersected(rect).size()).width() * s.height())
        rect = rect.intersected(page.geometry()).translated(-page.pos())
        if rect.width() < 6 and rect.height() < 6:
            links = page.linksAt(rect.center())
            rect = page.linkRect(links[0]) if links else QRect(rect.center(), QSize(1, 1))
            rect.adjust(-5, -5, 5, 5)
        index = self.view.pageLayout().index(page)
        area = page.mapFromPage(1, 1).rect(rect)
        document = self.document()
        number = max((c.number for c in self._comments if c.document is document), default=0) + 1
        self._edit(Comment(number, document, index, area, self._anchors(document, index, area)))

    def _destinations(self, document):
        """[(QTextCursor, [(page index, QRectF)])] for everything engraved from document."""
        shown = self.view.document()
        links = shown and pointandclick.links(shown).boundLinks(document)
        if not links:
            return []
        return [(cursor, [(num, QRectF(a[0], a[1], a[2] - a[0], a[3] - a[1])) for num, a in places])
                for cursor, places in zip(links.cursors(), links.destinations())]

    def _anchors(self, document, page, area):
        anchors = []
        for cursor, places in self._destinations(document):
            for n, (num, rect) in enumerate(places):
                if num == page and area.contains(rect.center()):
                    anchor = QTextCursor(cursor)
                    anchor.setKeepPositionOnInsert(True)
                    anchors.append((anchor, n))
        return anchors

    def _relocate(self, *args):
        """Move the marks along after the music was engraved again."""
        document = self.document()
        places = {c.position(): p for c, p in self._destinations(document)}
        for comment in self._comments:
            if comment.document is not document:
                continue
            found = [places[a.position()][min(n, len(places[a.position()]) - 1)]
                     for a, n in comment.anchors if a.position() in places]
            if not found:
                continue
            page, area = found[0]
            for num, rect in found[1:]:
                union = area.united(rect)
                # notes that ended up on another line don't stretch the box
                if num == page and union.height() < 1.6 * max(comment.area.height(), 0.02):
                    area = union
            comment.page, comment.area = page, area.adjusted(-.006, -.004, .006, .004)
        self._refresh()

    def _place(self, widget, page_index, area, point=False):
        page = self.view.page(page_index + 1)
        if not page:
            return
        rect = page.mapToPage(1, 1).rect(area)
        if point:
            # qpageview can't place widgets by point (its alignrect() returns None),
            # but a fixed-size widget keeps its size in a rect
            self.view.addWidget(widget, page, QRect(rect.topLeft() - QPoint(12, 12), widget.size()))
        else:
            self.view.addWidget(widget, page, rect)
        self._widgets.append(widget)

    def _redraw(self):
        for widget in self._widgets:
            self.view.removeWidget(widget)
            widget.deleteLater()
        self._widgets = []
        if self._review and self._review["document"] is self.document():
            for page, area in self._changed_places():
                self._place(marks.Box(marks.CHANGED), page, area)
        for c in self.comments():
            if c.state != "done":
                self._place(marks.Box(marks.PENCIL), c.page, c.area)
                badge = marks.Badge(c.number)
                badge.clicked.connect(lambda checked=False, c=c: self._edit(c))
                self._place(badge, c.page, c.area, point=True)

    def _changed_places(self):
        """Where the changed source is engraved, notes next to each other joined up."""
        ranges = [(r.selectionStart(), r.selectionEnd()) for r in self._review["ranges"]]
        rects = [(num, rect.adjusted(-.004, -.003, .004, .003))
                 for cursor, places in self._destinations(self.document())
                 if any(s <= cursor.position() < e for s, e in ranges)
                 for num, rect in places]
        joined = []
        for num, rect in sorted(rects, key=lambda r: (r[0], r[1].x())):
            for i, (n, other) in enumerate(joined):
                if n == num and other.intersects(rect):
                    joined[i] = (n, other.united(rect))
                    break
            else:
                joined.append((num, rect))
        return joined

    # ---- comments

    def comments(self):
        document = self.document()
        return [c for c in self._comments if c.document is document]

    def waiting(self):
        """Comments that are ready to go to Claude."""
        return [c for c in self.comments() if c.state == "open"]

    def _refresh(self):
        if hasattr(self, "view"):
            self._redraw()
        self.changed.emit()

    def _edit(self, comment):
        """Open the comment popup on the page."""
        if self.busy() or self.reviewing():
            return
        self._close_editor()
        existing = comment in self._comments
        self._refresh()
        if not existing:
            self._place(marks.Box(marks.PENCIL), comment.page, comment.area)
        yours = [i for i, (who, _text) in enumerate(comment.thread) if who == "you"]
        editor = self._editor = marks.Editor(comment.thread[yours[-1]][1] if yours else "", existing)

        def save(text, send):
            if yours:
                comment.thread[yours[-1]] = ("you", text)
            else:
                comment.thread.append(("you", text))
            comment.state = "open"
            if comment not in self._comments:
                self._comments.append(comment)
            self.status = ""
            self._close_editor()
            self.view.setFocus()
            self._refresh()
            if send:
                self.send()

        def close():
            self._close_editor()
            self._refresh()

        def delete():
            self._comments.remove(comment)
            close()

        editor.saved.connect(save)
        editor.dismissed.connect(close)
        editor.deleted.connect(delete)

        # below the box, or above it when there is no room, and inside the view
        page = self.view.page(comment.page + 1)
        offset = page.pos() + self.view.layoutPosition()
        box = page.mapToPage(1, 1).rect(comment.area).translated(offset)
        room = self.view.viewport().rect()
        editor.setFixedWidth(max(200, min(editor.width(), room.width() - 8)))
        y = box.bottom() + 8
        if y + editor.height() > room.bottom():
            y = max(4, box.top() - 8 - editor.height())
        x = max(4, min(box.left(), room.right() - editor.width() - 4))
        self.view.addWidget(editor, page, QRect(QPoint(x, y) - offset, editor.size()))
        editor.raise_()
        editor.input.setFocus()

    def _close_editor(self):
        if self._editor:
            self.view.removeWidget(self._editor)
            self._editor.deleteLater()
            self._editor = None

    def answer(self, comment, text):
        """Answer a question Claude asked."""
        if text:
            comment.thread.append(("you", text))
            comment.state = "open"
            self._refresh()
            self.send()

    def show_comment(self, comment):
        page = self.view.page(comment.page + 1)
        if page:
            rect = page.mapToPage(1, 1).rect(comment.area).translated(page.pos())
            self.view.ensureVisible(rect)

    def _document_closed(self, document):
        if self._request and self._sent["document"] is document:
            self.stop()
        if self._review and self._review["document"] is document:
            self._review = None
        self._comments = [c for c in self._comments if c.document is not document]
        self.changed.emit()

    # ---- Claude

    def busy(self):
        return self._request is not None

    def reviewing(self):
        return self._review is not None

    def _say(self, status):
        self.status = status
        self.changed.emit()

    def send(self):
        comments = self.waiting()
        if not comments or self.busy() or self.reviewing():
            return
        settings = self._extension.settings()
        claude = assistant.find_claude(settings.get("claude"))
        if not claude:
            return self._say("Claude Code isn't installed (no `claude` command found).")
        self._close_editor()
        document = self.document()
        info = documentinfo.info(document)
        path = document.url().toLocalFile()
        lilypond = info.lilypondinfo()
        source = document.toPlainText()
        includes = info.includepath()
        if path:
            includes = [path.rpartition("/")[0]] + includes
        self._sent = {"document": document, "source": source, "comments": comments}
        request = self._request = assistant.Request(
            self, source=source, path=path, content=self._content(source, comments),
            numbers=[c.number for c in comments],
            lilypond=lilypond.abscommand() or lilypond.command, includes=includes,
            claude=claude, model=settings.get("model"))
        request.progress.connect(self._say)
        request.finished.connect(self._apply)
        request.failed.connect(self._failed)
        self._refresh()
        self._say("Reading your comments…")

    def stop(self):
        if self._request:
            self._request.abort()
            self._request = None
            self._say("")

    def _failed(self, message):
        self._request = None
        self._say(message)

    def _content(self, source, comments):
        """The message to Claude: marked-up pictures, the comments, the numbered source."""
        content = []

        def picture(title, image):
            buffer = QBuffer()
            buffer.open(QBuffer.OpenModeFlag.WriteOnly)
            image.save(buffer, "PNG")
            content.extend([
                {"type": "text", "text": title},
                {"type": "image", "source": {"type": "base64", "media_type": "image/png",
                                             "data": base64.b64encode(bytes(buffer.data())).decode()}}])

        boxes = {}
        for c in comments:
            boxes.setdefault(c.page, []).append((c.number, c.area))
        for page in sorted(boxes):
            picture(f"Page {page + 1}, marked up:",
                    marks.markup_image(self.view.page(page + 1), boxes[page], 110))
        for c in comments:
            picture(f"Close-up of comment {c.number}:",
                    marks.markup_image(self.view.page(c.page + 1), [(c.number, c.area)], 220, c.area))

        counts = {cursor.position(): len(places)
                  for cursor, places in self._destinations(self.document())}
        text = []
        for c in comments:
            text.append(f"<comment number=\"{c.number}\">")
            text += [f"{'Musician' if who == 'you' else 'You'}: {words}" for who, words in c.thread]
            text.append("Boxed source positions:" if c.anchors else "No notes inside the box.")
            for anchor, n in sorted(c.anchors, key=lambda a: a[0].position()):
                pos = anchor.position()
                block = anchor.block()
                token = re.match(r"<[^<>]*>\S*|\S*", block.text()[anchor.positionInBlock():])[0]
                times = counts.get(pos, 1)
                again = f" (engraved {times} times, this is number {n + 1})" if times > 1 else ""
                text.append(f"- line {block.blockNumber() + 1}, column {anchor.positionInBlock() + 1}: {token}{again}")
            text.append("</comment>\n")
        numbered = "\n".join(f"{i}\t{line}" for i, line in enumerate(source.split("\n"), 1))
        text.append(f"<source>\n{numbered}\n</source>")
        content.append({"type": "text", "text": "\n".join(text)})
        return content

    def _apply(self, result):
        self._request = None
        document, comments = self._sent["document"], self._sent["comments"]
        if document.toPlainText() != self._sent["source"]:
            return self._say("The source changed while Claude was working. Send again.")
        replies = {r["comment"]: r for r in result["replies"]}
        for c in comments:
            c.thread.append(("claude", replies[c.number]["text"]))
            c.state = replies[c.number]["status"]
        self.status = ""
        if not result["changes"]:
            # nothing to review; leave the comments up for an answer
            for c in comments:
                c.state = "question"
            return self._refresh()

        # one undo step; from the end, so earlier positions stay right
        ranges = []
        cursor = QTextCursor(document)
        cursor.beginEditBlock()
        for start, end, text in reversed(result["changes"]):
            start, end = (utf16_length(self._sent["source"][:i]) for i in (start, end))
            cursor.setPosition(start)
            cursor.setPosition(end, QTextCursor.MoveMode.KeepAnchor)
            cursor.insertText(text)
            changed = QTextCursor(document)
            changed.setPosition(start)
            changed.setPosition(start + utf16_length(text), QTextCursor.MoveMode.KeepAnchor)
            ranges.append(changed)
        cursor.endEditBlock()
        self._review = {"document": document, "ranges": ranges, "comments": comments,
                        "source": document.toPlainText()}
        self._engrave(document)

    def _engrave(self, document):
        self._refresh()
        engrave.engraver(self._extension.mainwindow()).engrave("preview", document, False)

    def _job_finished(self, document, job, success):
        if self._review and self._review["document"] is document and success:
            QTimer.singleShot(0, self._refresh)

    def keep(self):
        self._comments = [c for c in self._comments
                          if not (c in self._review["comments"] and c.state == "done")]
        self._review = None
        self._refresh()

    def undo(self):
        """Take the change back; the comments are open again."""
        review = self._review
        document = review["document"]
        if document.toPlainText() != review["source"]:
            return self._say("You edited the source since. Use ⌘Z in the editor, or Keep.")
        document.undo()
        for c in review["comments"]:
            c.thread.pop()
            c.state = "open"
        self._review = None
        self.status = ""
        self._engrave(document)
