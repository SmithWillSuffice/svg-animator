from pathlib import Path
from tempfile import TemporaryDirectory
import traceback
from krita import Krita, Extension
from PyQt5.QtWidgets import QFileDialog, QMessageBox, QProgressDialog, QApplication
from PyQt5.QtCore import Qt
from .engine import load, render_layer

class SVGAnimator(Extension):
    def setup(self):
        pass

    def createActions(self, window):
        action = window.createAction('svg_animator_import', 'Import SVG Animation Project', 'tools/scripts')
        action.triggered.connect(self.run)

    def run(self, checked=False):
        window = Krita.instance().activeWindow()
        parent = window.qwindow() if window is not None else None
        filename, _ = QFileDialog.getOpenFileName(parent, 'Open SVG animation project', '', 'JSON (*.json)')
        if not filename:
            return
        dialog = None
        try:
            path = Path(filename)
            p = load(path)
            total = len(p['layers'])*p['frames']
            dialog = QProgressDialog('Rendering SVG frames...', 'Cancel', 0, total, parent)
            dialog.setWindowModality(Qt.WindowModal)
            dialog.setAutoClose(False)
            count = 0
            def progress():
                nonlocal count
                dialog.setValue(count)
                QApplication.processEvents()
                if dialog.wasCanceled():
                    raise InterruptedError('Import cancelled')
                count += 1
            with TemporaryDirectory(prefix='svg_animator_') as tmp:
                sequences = [render_layer(p,path.parent,l,Path(tmp)/str(i),progress) for i,l in enumerate(p['layers'])]
                dialog.setLabelText('Importing animation layers into Krita...')
                dialog.setCancelButton(None)
                dialog.setValue(total)
                app = Krita.instance()
                doc = app.createDocument(p['width'],p['height'],p.get('name',path.stem),'RGBA','U8','',120.0)
                window.addView(doc)
                doc.waitForDone()
                initial = list(doc.rootNode().childNodes())
                for layer, files in zip(p['layers'],sequences):
                    before = {str(n.uniqueId().toString()) for n in doc.rootNode().childNodes()}
                    if not doc.importAnimation(files,0,1):
                        raise RuntimeError('Import failed: '+layer['name'])
                    doc.waitForDone()
                    added = [n for n in doc.rootNode().childNodes() if str(n.uniqueId().toString()) not in before]
                    if len(added)!=1:
                        raise RuntimeError('Expected one new animation layer')
                    added[0].setName(layer['name'])
                    doc.setActiveNode(added[0])
                for node in initial:
                    node.remove()
                doc.setFramesPerSecond(p['fps'])
                doc.setFullClipRangeStartTime(0)
                doc.setFullClipRangeEndTime(p['frames']-1)
                doc.setCurrentTime(0)
                doc.refreshProjection()
                doc.waitForDone()
            QMessageBox.information(parent,'SVG Animator','Import complete. Save the new document as a .kra file.')
        except InterruptedError:
            pass
        except Exception:
            QMessageBox.critical(parent,'SVG Animator',traceback.format_exc())
        finally:
            if dialog is not None:
                dialog.close()
