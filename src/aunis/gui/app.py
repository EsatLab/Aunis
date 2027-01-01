"""Desktop frontend built on the public :class:`aunis.Aunis` client."""
from __future__ import annotations
import sys, time
from importlib import metadata, resources
from pathlib import Path
from PySide6 import QtCore, QtGui, QtWidgets
from PySide6.QtWidgets import QApplication, QMainWindow
from PySide6.QtGui import QTextCursor
from aunis import Aunis
from aunis.core.exceptions import AunisError, ScriptCancelled
from .ui.ui_Aunis import Ui_Aunis

class ScriptWorker(QtCore.QThread):
    result=QtCore.Signal(str,str,str)
    failed=QtCore.Signal(str)
    status=QtCore.Signal(str)

    def __init__(self,client): 
        super().__init__()
        self.client=client
        self.script=""
        self.cancelled=False

    def run(self):
        self.status.emit("Running")
        try:
            def report(call,result):
                self.result.emit("Request",call.name+" "+" ".join(map(str,call.arguments)),"OK")
                if result.values: 
                    self.result.emit("Response",repr(result.values),"")
            self.client.run_script(self.script,cancelled=lambda:self.cancelled,on_result=report)
            self.status.emit("Stopped" if self.cancelled else "Finished")
        except ScriptCancelled: 
            self.status.emit("Stopped")
        except Exception as exc: 
            self.failed.emit(str(exc)); self.status.emit("Error")

class AunisWindow(QMainWindow):
    def __init__(self):
        super().__init__(); self.uiAu=Ui_Aunis(); self.uiAu.setupUi(self); self.client=Aunis(); self.worker=ScriptWorker(self.client)
        self.log_folder=Path("logs"); self.log_date=time.strftime("%Y-%m-%d %H%M%S"); self._manual_context=None; self._set_window_icon(); self._wire(); self.update_status()
    def _wire(self):
        u=self.uiAu; u.status_Connect.clicked.connect(self.connect_device); u.status_Disconnect.clicked.connect(self.disconnect_device); u.status_Refresh.clicked.connect(self.update_status)
        u.status_Feedback.clicked.connect(self.toggle_feedback); u.scripting_Run.clicked.connect(self.run_script); u.scripting_Stop.clicked.connect(self.stop_script)
        u.tipman_Xplus.clicked.connect(lambda:self.move("x",u.tipman_dx.value())); u.tipman_Xminus.clicked.connect(lambda:self.move("x",-u.tipman_dx.value()))
        u.tipman_Yplus.clicked.connect(lambda:self.move("y",u.tipman_dy.value())); u.tipman_Yminus.clicked.connect(lambda:self.move("y",-u.tipman_dy.value()))
        u.tipman_Zplus.clicked.connect(lambda:self.move("z",u.tipman_dz.value())); u.tipman_Zminus.clicked.connect(lambda:self.move("z",-u.tipman_dz.value()))
        u.atompick_Run.clicked.connect(self.atom_pick_up); u.menuSaveFile.triggered.connect(self.save_script); u.menuLoadFile.triggered.connect(self.load_script)
        u.menuManualHelp.triggered.connect(self.open_manual); u.menuAboutHelp.triggered.connect(self.show_about)
        self.worker.result.connect(self.log); self.worker.failed.connect(self.error); self.worker.status.connect(u.scripting_Status.setText)

    def _set_window_icon(self):
        """Load the application icon from the installed GUI package."""
        icon = Path(__file__).resolve().parent / "ui" / "Aunis.svg"
        if icon.is_file():
            self.setWindowIcon(QtGui.QIcon(str(icon)))

    def open_manual(self):
        """Open the packaged PDF manual in the system PDF viewer."""
        try:
            manual = resources.files("aunis.resources").joinpath("manual.pdf")
            self._manual_context = resources.as_file(manual)
            manual_path = self._manual_context.__enter__()
            opened = QtGui.QDesktopServices.openUrl(QtCore.QUrl.fromLocalFile(str(manual_path)))
            if not opened:
                raise RuntimeError("The operating system could not open the PDF manual.")
        except Exception as exc:
            self.error(f"Could not open the Aunis manual:\n{exc}")

    def show_about(self):
        """Display application information."""
        try:
            version = metadata.version("aunis")
        except metadata.PackageNotFoundError:
            from aunis import __version__
            version = __version__
        dialog = QtWidgets.QDialog(self)
        dialog.setWindowTitle("About Aunis")
        layout = QtWidgets.QGridLayout(dialog)
        layout.setContentsMargins(24, 22, 24, 18)
        layout.setHorizontalSpacing(20)
        layout.setVerticalSpacing(14)
        logo = QtWidgets.QLabel()
        logo.setPixmap(self.windowIcon().pixmap(86, 86))
        layout.addWidget(logo, 0, 0, 3, 1, QtCore.Qt.AlignmentFlag.AlignTop)

        def label(row, text):
            item = QtWidgets.QLabel(text)
            item.setTextFormat(QtCore.Qt.TextFormat.RichText)
            item.setWordWrap(True)
            item.setFixedWidth(390)
            item.setOpenExternalLinks(True)
            item.setTextInteractionFlags(QtCore.Qt.TextInteractionFlag.TextBrowserInteraction)
            layout.addWidget(item, row, 1)

        dialog.ensurePolished()
        color = "#8fc6ff" if dialog.palette().window().color().lightness() < 128 else "#005898"

        def link(url, title):
            return f'<a style="color:{color}; text-decoration:none" href="{url}">{title}</a>'

        label(0, f'<span style="font-size:20pt;font-weight:bold">Aunis</span><br>Version {version}')
        label(1, "Aunis is a scripting and automation framework for Nanonis-based scanning probe "
                 "microscopy experiments. Control the microscope through the graphical interface, "
                 "a text script or the Python API.")
        label(2, "Developed by the " + link("http://www.esat-lab.com/", "Esat Lab")
                 + " at the Peter Grünberg Institute for Quantum Nanoscience (PGI-3), Forschungszentrum Jülich.")
        repo = "https://github.com/EsatLab/Aunis"
        label(3, " &nbsp;·&nbsp; ".join([
            link("https://esatlab.github.io/Aunis/", "Documentation"),
            link(repo, "GitHub"), link(repo + "/issues", "Report an issue")]))
        rule = QtWidgets.QFrame()
        rule.setFrameShape(QtWidgets.QFrame.Shape.HLine)
        layout.addWidget(rule, 4, 0, 1, 2)
        label(5, "Licensed under the " + link("https://www.gnu.org/licenses/gpl-3.0.html",
                 "GNU General Public License v3.0") + ".<br>© 2022–2027 Taner Esat<br>"
                 + link("mailto:t.esat@fz-juelich.de", "t.esat@fz-juelich.de"))
        close = QtWidgets.QPushButton("Close")
        close.clicked.connect(dialog.accept)
        close.setDefault(True)
        layout.addWidget(close, 6, 1, QtCore.Qt.AlignmentFlag.AlignRight)
        layout.setSizeConstraint(QtWidgets.QLayout.SizeConstraint.SetFixedSize)
        dialog.exec()
        dialog.deleteLater()

    def connect_device(self):
        try: self.client.connect(self.uiAu.settings_NanonisIP.text(),int(self.uiAu.settings_NanonisPort.text()))
        except Exception as exc: self.error(str(exc))
        self.update_status()

    def disconnect_device(self): 
        self.client.disconnect(); self.update_status()

    def update_status(self):
        connected=self.client.connected; self.uiAu.status_Status.setText("Connected" if connected else "Disconnected")
        self.uiAu.status_Status.setStyleSheet("background-color: rgb(51,209,122);" if connected else "background-color: rgb(237,51,59);")
        if connected:
            try:
                self.uiAu.status_Setpoint.setText(f"{self.client.current.get()/1e-12:.2f} pA; {self.client.bias.get()/1e-3:.2f} mV")
                state=self.client.fb.get(); self.uiAu.status_Feedback.setText("On" if state else "Off")
            except AunisError as exc: self.error(str(exc))

    def toggle_feedback(self):
        try: self.client.fb.set(not self.client.fb.get()); time.sleep(.2); self.update_status()
        except AunisError as exc: self.error(str(exc))

    def move(self,axis,value_pm):
        try:
            delta=value_pm*1e-12
            {"x":self.client.x.add,"y":self.client.y.add,"z":self.client.z.add}[axis](delta)
        except AunisError as exc: self.error(str(exc))

    def run_script(self): 
        self.worker.script=self.uiAu.scripting_Script.toPlainText(); self.worker.cancelled=False; self.worker.start()

    def stop_script(self): 
        self.worker.cancelled=True; self.uiAu.scripting_Status.setText("Stopping...")

    def atom_pick_up(self):
        try:
            old=self.client.z.get(); u=self.uiAu; self.client.atom_pick_up(u.atompick_Current.value()*1e-12,u.atompick_Bias.value(),u.atompick_Delay.value(),u.atompick_Pulse.value(),u.atompick_Approach.value()*1e-12); new=self.client.z.get(); u.atompick_dz.setText(f"{(new-old)/1e-12:.1f}")
        except AunisError as exc: self.error(str(exc))

    def log(self,kind,message,status):
        directory=self.log_folder/self.log_date; directory.mkdir(parents=True,exist_ok=True) 
        line=f"{time.strftime('%Y-%m-%d %H:%M:%S')}\t{kind}\t{message}\t{status}\n"

        cursor = self.uiAu.status_Log.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.Start)
        cursor.insertText(line)
        self.uiAu.status_Log.setTextCursor(cursor)
        self.uiAu.status_Log.verticalScrollBar().setValue(0)

        (directory/"cmds.log").open("a",encoding="utf-8").write(line)

    def error(self,message): QtWidgets.QMessageBox.critical(self,"Aunis",message)

    def save_script(self):
        path=QtWidgets.QFileDialog.getSaveFileName(self,"Save script","scripts")[0]
        if path: 
            Path(path).write_text(self.uiAu.scripting_Script.toPlainText(),encoding="utf-8")

    def load_script(self):
        path=QtWidgets.QFileDialog.getOpenFileName(self,"Load script","scripts")[0]
        if path: 
            self.uiAu.scripting_Script.setPlainText(Path(path).read_text(encoding="utf-8"))

    def closeEvent(self,event):
        self.stop_script(); self.client.disconnect()
        if self._manual_context is not None:
            self._manual_context.__exit__(None, None, None); self._manual_context=None
        super().closeEvent(event)

def main():
    app=QApplication(sys.argv)
    try:
        import qdarktheme
        qdarktheme.setup_theme("dark")
    except (ImportError, RuntimeError):
        # The optional theme must not prevent the GUI from starting.
        pass
    window=AunisWindow()
    window.show()
    return app.exec()
