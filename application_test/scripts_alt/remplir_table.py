"""Remplit la table des matières d'un .odt (LibreOffice headless). Usage : remplir_table.py f.odt"""
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import uno
from com.sun.star.beans import PropertyValue


def prop(nom, val):
    p = PropertyValue()
    p.Name, p.Value = nom, val
    return p


def remplir(chemin):
    url = Path(chemin).resolve().as_uri()
    with tempfile.TemporaryDirectory() as profil:
        proc = subprocess.Popen(
            ["soffice", "--headless", f"-env:UserInstallation={Path(profil).as_uri()}",
             "--accept=pipe,name=notice_toc;urp;"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            local = uno.getComponentContext()
            resolveur = local.ServiceManager.createInstanceWithContext(
                "com.sun.star.bridge.UnoUrlResolver", local)
            for _ in range(60):
                try:
                    ctx = resolveur.resolve("uno:pipe,name=notice_toc;urp;StarOffice.ComponentContext")
                    break
                except Exception:
                    time.sleep(0.5)
            else:
                raise RuntimeError("LibreOffice injoignable")
            bureau = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
            doc = bureau.loadComponentFromURL(url, "_blank", 0, (prop("Hidden", True),))
            index = doc.getDocumentIndexes()
            for i in range(index.getCount()):
                index.getByIndex(i).update()
            doc.store()
            doc.close(True)
        finally:
            proc.terminate()
            proc.wait(timeout=30)


if __name__ == "__main__":
    remplir(sys.argv[1])
