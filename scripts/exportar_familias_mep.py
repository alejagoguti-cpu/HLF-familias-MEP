# -*- coding: utf-8 -*-
# Exporta familias MEP (electrica, sanitaria, contraincendio) del modelo abierto
# a .rfa y genera una imagen PNG desde la vista 3D de cada familia.
# Ejecutar en Revit (Horizun / pyRevit). Ajustar OUT antes de usar.
import os
from Autodesk.Revit.DB import (FilteredElementCollector, Family, View3D, Transaction,
    SaveAsOptions, ImageExportOptions, ExportRange, ZoomFitType, ImageFileType,
    ImageResolution, DisplayStyle, ViewDetailLevel, ElementId, DirectShape)
from System.Collections.Generic import List

doc = __revit__.ActiveUIDocument.Document if '__revit__' in globals() else doc  # noqa

OUT = r"C:\Users\aleja\.gemini\antigravity\scratch\HLF-familias-MEP\_export"
TARGETS = {
    "electrica": ["ASB_Breaker_Termomagnetico_LOD500", "ASB_Tablero_Electrico_Central_LOD500",
                  "ASB_Caja_Paso_Galvanizada_4x4_LOD500", "HLF-HALL LAMPARA ESFERAS LATON",
                  "Flat_Screen_TV_Television_11479"],
    "sanitaria": ["M_Sanitario - Cisterna", u"M_Desag\u00fce de suelo - Rectangular"],
}

fams = {}
for f in FilteredElementCollector(doc).OfClass(Family):
    fams[f.Name] = f

res = []
for esp, names in TARGETS.items():
    d = os.path.join(OUT, esp)
    if not os.path.isdir(d):
        os.makedirs(d)
    for n in names:
        r = {"familia": n, "especialidad": esp}
        f = fams.get(n)
        if f is None:
            r["error"] = "no encontrada"; res.append(r); continue
        r["categoria"] = f.FamilyCategory.Name if f.FamilyCategory else None
        r["tipos"] = [doc.GetElement(i).get_Parameter(
            __import__('Autodesk').Revit.DB.BuiltInParameter.SYMBOL_NAME_PARAM).AsString()
            for i in f.GetFamilySymbolIds()]
        fd = None
        try:
            fd = doc.EditFamily(f)
            rfa = os.path.join(d, n + ".rfa")
            o = SaveAsOptions(); o.OverwriteExistingFile = True; o.MaximumBackups = 1
            fd.SaveAs(rfa, o)
            r["rfa"] = rfa; r["bytes"] = os.path.getsize(rfa)
            # parametros de la familia
            r["parametros"] = sorted(set(p.Definition.Name for p in fd.FamilyManager.GetParameters()))[:40]
            v = None
            for x in FilteredElementCollector(fd).OfClass(View3D):
                if not x.IsTemplate:
                    v = x; break
            if v is not None:
                t = Transaction(fd, "img"); t.Start()
                try:
                    v.DisplayStyle = DisplayStyle.ShadingWithEdges
                    v.DetailLevel = ViewDetailLevel.Fine
                except Exception as e:
                    r["view_warn"] = str(e)
                t.Commit()
                io = ImageExportOptions()
                io.ExportRange = ExportRange.SetOfViews
                ids = List[ElementId](); ids.Add(v.Id)
                io.SetViewsAndSheets(ids)
                io.ZoomType = ZoomFitType.FitToPage
                io.PixelSize = 900
                io.ImageResolution = ImageResolution.DPI_150
                io.HLRandWFViewsFileType = ImageFileType.PNG
                io.ShadowViewsFileType = ImageFileType.PNG
                io.FilePath = os.path.join(d, n)
                fd.ExportImage(io)
                pngs = [p for p in os.listdir(d) if p.lower().endswith(".png") and p.startswith(n)]
                r["png"] = pngs
        except Exception as e:
            r["error"] = str(e)
        finally:
            if fd is not None:
                try: fd.Close(False)
                except Exception as e: r["close_warn"] = str(e)
        res.append(r)

# elementos de alarma de incendio sin familia
from Autodesk.Revit.DB import BuiltInCategory
fa = []
for e in FilteredElementCollector(doc).OfCategory(BuiltInCategory.OST_FireAlarmDevices).WhereElementIsNotElementType():
    fa.append({"id": e.Id.IntegerValue if hasattr(e.Id, 'IntegerValue') else e.Id.Value,
               "clase": e.GetType().Name, "nombre": e.Name})
__output__ = {"familias": res, "alarma_incendio": fa}
