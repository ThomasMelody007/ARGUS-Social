"""Python Qt desktop host for the existing ARGUS React interface."""
import json
import mimetypes
from pathlib import Path

from PySide6.QtCore import QFile, QObject, QIODevice, QUrl, Slot
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import QFileDialog, QMainWindow, QMessageBox
from PySide6.QtWebChannel import QWebChannel
from PySide6.QtWebEngineCore import (
    QWebEnginePage, QWebEngineProfile, QWebEngineScript, QWebEngineSettings,
    QWebEngineUrlRequestInterceptor, QWebEngineUrlRequestJob,
    QWebEngineUrlScheme, QWebEngineUrlSchemeHandler,
)
from PySide6.QtWebEngineWidgets import QWebEngineView

from .core import resolve_link

APP_URL = QUrl("argus://workspace/index.html")


def register_scheme():
    scheme = QWebEngineUrlScheme(b"argus")
    scheme.setSyntax(QWebEngineUrlScheme.Syntax.Host)
    scheme.setFlags(QWebEngineUrlScheme.Flag.SecureScheme | QWebEngineUrlScheme.Flag.CorsEnabled)
    QWebEngineUrlScheme.registerScheme(scheme)


class LocalAssets(QWebEngineUrlSchemeHandler):
    def __init__(self, root, parent):
        super().__init__(parent)
        self.root = Path(root).resolve()

    def requestStarted(self, job):
        url = job.requestUrl()
        path = (self.root / url.path().lstrip("/")).resolve()
        if url.host() != "workspace" or not path.is_relative_to(self.root) or not path.is_file():
            job.fail(QWebEngineUrlRequestJob.Error.UrlNotFound)
            return
        file = QFile(str(path), job)
        if not file.open(QIODevice.OpenModeFlag.ReadOnly):
            job.fail(QWebEngineUrlRequestJob.Error.RequestFailed)
            return
        mime = mimetypes.guess_type(str(path))[0] or "application/octet-stream"
        if path.suffix == ".js":
            mime = "application/javascript"
        job.reply(mime.encode(), file)


class LocalOnly(QWebEngineUrlRequestInterceptor):
    def interceptRequest(self, info):
        url = info.requestUrl()
        if not (url.scheme() == "argus" and url.host() == "workspace"):
            info.block(True)


class LocalPage(QWebEnginePage):
    def acceptNavigationRequest(self, url, _kind, is_main_frame):
        return is_main_frame and url == APP_URL

    def createWindow(self, _kind):
        return None


class Bridge(QObject):
    def __init__(self, store, window, smoke=False):
        super().__init__(window)
        self.store = store
        self.window = window
        self.smoke = smoke

    def state(self):
        def camel(row):
            return {**row, "createdAt": row["created_at"]}
        return {"links": [camel(row) for row in self.store.links()],
                "simulations": [camel(row) for row in self.store.simulations()]}

    @Slot(str, str, result=str)
    def dispatch(self, action, payload):
        try:
            data = json.loads(payload)
            if not isinstance(data, dict):
                raise ValueError("Invalid request.")
            message = ""
            if action == "state":
                pass
            elif action == "add":
                self.store.add_link(data["url"])
                message = "Link saved locally. Live metrics require an authorised data connection."
            elif action == "edit":
                self.store.edit_link(int(data["id"]), data["notes"], data["tags"], data["favorite"])
                message = "Link details saved."
            elif action == "import":
                path, _ = QFileDialog.getOpenFileName(self.window, "Import saved links", "", "JSON (*.json)")
                if path:
                    added, duplicates = self.store.import_links(path)
                    message = f"Imported {added} links; skipped {duplicates} duplicates. Simulations were not imported."
            elif action == "remove":
                self.store.remove_link(int(data["id"]))
                message = "Link removed."
            elif action == "simulate":
                self.store.run_simulation(data["views"], data["likes"], data["followers"])
                message = "Local simulation completed. No social-platform activity was generated."
            elif action == "clear":
                if not self.smoke and QMessageBox.question(self.window, "Clear data", "Delete all saved links and simulations?") != QMessageBox.StandardButton.Yes:
                    return json.dumps({"state": self.state(), "message": "Cancelled."})
                self.store.clear()
                message = "Local data cleared."
            elif action == "export":
                path, _ = QFileDialog.getSaveFileName(self.window, "Export backup", "argus-social-backup.json", "JSON (*.json)")
                if path:
                    self.store.export(path)
                    message = "Backup exported."
            elif action == "open":
                _, _, url = resolve_link(data["url"])
                if not self.smoke and not QDesktopServices.openUrl(QUrl(url)):
                    raise ValueError("Unable to open the browser.")
            else:
                raise ValueError("Unknown action.")
            return json.dumps({"state": self.state(), "message": message})
        except (ValueError, KeyError, TypeError, OSError) as exc:
            return json.dumps({"error": str(exc)})


class MainWindow(QMainWindow):
    def __init__(self, store, assets, smoke=False):
        super().__init__()
        self.setWindowTitle("ARGUS Social | Intelligence through observation")
        self.resize(1360, 900)
        self.setMinimumSize(720, 540)
        self.setStyleSheet("background:#090d15")
        self.view = QWebEngineView(self)
        self.setCentralWidget(self.view)
        self.profile = QWebEngineProfile(self)
        self.profile.setUrlRequestInterceptor(LocalOnly(self.profile))
        self.profile.installUrlSchemeHandler(b"argus", LocalAssets(assets, self.profile))
        self.page = LocalPage(self.profile, self.view)
        self.view.setPage(self.page)
        settings = self.page.settings()
        for option in (QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls,
                       QWebEngineSettings.WebAttribute.LocalContentCanAccessFileUrls,
                       QWebEngineSettings.WebAttribute.JavascriptCanOpenWindows,
                       QWebEngineSettings.WebAttribute.PluginsEnabled):
            settings.setAttribute(option, False)
        self.page.permissionRequested.connect(lambda permission: permission.deny())
        self.bridge = Bridge(store, self, smoke)
        self.channel = QWebChannel(self.page)
        self.channel.registerObject("backend", self.bridge)
        self.page.setWebChannel(self.channel)
        js = QFile(":/qtwebchannel/qwebchannel.js")
        if not js.open(QIODevice.OpenModeFlag.ReadOnly):
            raise RuntimeError("Qt WebChannel script is unavailable.")
        code = bytes(js.readAll()).decode("utf-8")
        script = QWebEngineScript()
        script.setName("ARGUS desktop bridge")
        script.setInjectionPoint(QWebEngineScript.InjectionPoint.DocumentCreation)
        script.setWorldId(QWebEngineScript.ScriptWorldId.MainWorld)
        script.setRunsOnSubFrames(False)
        script.setSourceCode(code + """
            window.argusReady = new Promise(resolve => {
                new QWebChannel(qt.webChannelTransport, channel => resolve(channel.objects.backend));
            });
        """)
        self.page.scripts().insert(script)
        self.view.load(APP_URL)
