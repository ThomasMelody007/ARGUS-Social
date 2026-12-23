"""ARGUS Social entry point."""
import sys
import tempfile
from pathlib import Path
from PySide6.QtCore import QStandardPaths, QTimer
from PySide6.QtWidgets import QApplication, QMessageBox
from argus_social.core import Store
from argus_social.window import MainWindow, register_scheme


def smoke_test(app, window, store):
    # The UI exercises its real bridge, rather than just importing the modules.
    result = {"passed": False}
    def finished(value):
        result["passed"] = bool(value)
        app.exit(0 if value else 1)
    def check():
        window.page.runJavaScript("""
            (() => {
                if (!document.querySelector('h1') || document.querySelector('h1').textContent !== 'Dashboard') return false;
                if (!window.argusReady) return false;
                return true;
            })()
        """, lambda ok: exercise() if ok else QTimer.singleShot(250, check))
    def exercise():
        window.page.runJavaScript("""
            (() => {
              const input = document.querySelector('.link-form input');
              const form = document.querySelector('.link-form');
              if (!input || !form) return;
              Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(input, 'https://youtube.com/watch?v=example');
              input.dispatchEvent(new Event('input', { bubbles:true }));
              setTimeout(() => {
                form.requestSubmit();
                document.querySelector('.form-footer button')?.click();
              }, 50);
            })()
        """)
        QTimer.singleShot(250, poll)
    def poll():
        if len(store.links()) == 1 and store.totals()["views"] == 1000:
            window.page.runJavaScript(
                "document.querySelector('.metric-grid')?.innerText.includes('1,000') && document.querySelector('.saved-link a')?.textContent.includes('youtube.com')",
                lambda ok: library() if ok else QTimer.singleShot(250, poll))
        else:
            QTimer.singleShot(250, poll)
    def library():
        window.page.runJavaScript("""
            Array.from(document.querySelectorAll('.nav-item')).find(b=>b.textContent.trim()==='Links')?.click();
        """)
        QTimer.singleShot(250, edit)
    def edit():
        window.page.runJavaScript("""
            Array.from(document.querySelectorAll('.link-actions button')).find(b=>b.textContent.trim()==='Edit')?.click();
        """)
        QTimer.singleShot(250, fill_details)
    def fill_details():
        window.page.runJavaScript("""
            (() => {
              const notes=document.querySelector('[aria-label="Link notes"]');
              const tags=document.querySelector('[aria-label="Link tags"]');
              if (!notes || !tags) return;
              Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype,'value').set.call(notes,'Smoke note');
              notes.dispatchEvent(new Event('input',{bubbles:true}));
              Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set.call(tags,'Testing');
              tags.dispatchEvent(new Event('input',{bubbles:true}));
              document.querySelector('.link-editor input[type=checkbox]').click();
              setTimeout(()=>document.querySelector('.link-editor').requestSubmit(),50);
            })()
        """)
        QTimer.singleShot(250, verify_details)
    def verify_details():
        link=store.links()[0]
        if link["notes"]=="Smoke note" and link["tags"]=="testing" and link["favorite"]==1:
            window.page.runJavaScript("""
                (()=>{const search=document.querySelector('[aria-label="Search links"]');
                Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set.call(search,'no-match-123');
                search.dispatchEvent(new Event('input',{bubbles:true}));})()
            """)
            QTimer.singleShot(250, verify_filter)
        else:
            QTimer.singleShot(250, verify_details)
    def verify_filter():
        window.page.runJavaScript("document.body.innerText.includes('No links match the selected filters.')", finished)
    QTimer.singleShot(100, check)
    QTimer.singleShot(20000, lambda: app.exit(1))
    return app.exec()


def main():
    register_scheme()
    app = QApplication(sys.argv)
    app.setOrganizationName("ARGUS Intelligence")
    app.setApplicationName("ARGUS Social")
    root = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent)) / "dist"
    if not (root / "index.html").exists():
        QMessageBox.critical(None, "ARGUS Social", "Interface not built. Run INSTALL.bat first.")
        return 1
    smoke = "--smoke-test" in sys.argv
    temp = tempfile.TemporaryDirectory() if smoke else None
    data = Path(temp.name) if temp else Path(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppLocalDataLocation))
    store = Store(data / "workspace.sqlite3")
    try:
        window = MainWindow(store, root, smoke)
        window.show()
        return smoke_test(app, window, store) if smoke else app.exec()
    finally:
        store.close()
        if temp:
            temp.cleanup()


if __name__ == "__main__":
    sys.exit(main())
