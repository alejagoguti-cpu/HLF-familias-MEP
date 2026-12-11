# -*- coding: utf-8 -*-
# Foto de producto tomada en el PROYECTO: aisla una instancia de cada familia en una
# vista 3D temporal (caja de seccion + aislar), la mira de frente-diagonal segun su
# FacingOrientation, exporta PNG y borra la vista. Ajustar OUT antes de usar.
import os
from Autodesk.Revit.DB import (FilteredElementCollector, FamilyInstance, View3D, ViewFamilyType,
    ViewFamily, Transaction, ImageExportOptions, ExportRange, ZoomFitType, ImageFileType,
    ImageResolution, DisplayStyle, ViewDetailLevel, ElementId, XYZ, ViewOrientation3D,
    BoundingBoxXYZ, TemporaryViewMode)
from System.Collections.Generic import List

doc = __revit__.ActiveUIDocument.Document
OUT = r"C:\Users\aleja\.gemini\antigravity\scratch\HLF-familias-MEP\_export\_img2"
if not os.path.isdir(OUT):
    os.makedirs(OUT)
NAMES = ["ASB_Breaker_Termomagnetico_LOD500", "ASB_Tablero_Electrico_Central_LOD500",
         "ASB_Caja_Paso_Galvanizada_4x4_LOD500", "HLF-HALL LAMPARA ESFERAS LATON",
         "Flat_Screen_TV_Television_11479", "M_Sanitario - Cisterna", u"M_Desag\u00fce de suelo - Rectangular"]
MM = 1 / 304.8
vft = [x for x in FilteredElementCollector(doc).OfClass(ViewFamilyType)
       if x.ViewFamily == ViewFamily.ThreeDimensional][0]
inst = {}
for fi in FilteredElementCollector(doc).OfClass(FamilyInstance):
    n = fi.Symbol.Family.Name
    if n in NAMES and n not in inst:
        inst[n] = fi

res = []; made = []
for n in NAMES:
    r = {"familia": n}
    fi = inst.get(n)
    if fi is None:
        r["error"] = "sin instancia"; res.append(r); continue
    r["id"] = fi.Id.Value
    bb = fi.get_BoundingBox(None)
    f = fi.FacingOrientation
    if f is None or f.GetLength() < 0.5 or abs(f.Z) > 0.9:
        f = XYZ(0, -1, 0)
    f = XYZ(f.X, f.Y, 0).Normalize()
    side = XYZ.BasisZ.CrossProduct(f).Normalize()
    fw = (f.Negate() + side * 0.7 + XYZ(0, 0, -0.55)).Normalize()
    t = Transaction(doc, "foto producto"); t.Start()
    try:
        v = View3D.CreateIsometric(doc, vft.Id)
        made.append(v.Id)
        sb = BoundingBoxXYZ()
        pad = 30 * MM
        sb.Min = bb.Min - XYZ(pad, pad, pad); sb.Max = bb.Max + XYZ(pad, pad, pad)
        v.SetSectionBox(sb)
        v.SetOrientation(ViewOrientation3D((bb.Min + bb.Max) * 0.5 - fw * 20, (fw.CrossProduct(XYZ.BasisZ)).Normalize().CrossProduct(fw), fw))
        v.DisplayStyle = DisplayStyle.Shading
        v.DetailLevel = ViewDetailLevel.Fine
        ids = List[ElementId](); ids.Add(fi.Id)
        for sid in fi.GetSubComponentIds():
            ids.Add(sid)
        v.IsolateElementsTemporary(ids)
        v.ConvertTemporaryHideIsolateToPermanent()
        try:
            v.IsSectionBoxActive = False
        except Exception:
            pass
        t.Commit()
    except Exception as e:
        t.RollBack(); r["error"] = str(e); res.append(r); continue
    io = ImageExportOptions()
    io.ExportRange = ExportRange.SetOfViews
    l = List[ElementId](); l.Add(v.Id); io.SetViewsAndSheets(l)
    io.ZoomType = ZoomFitType.FitToPage; io.PixelSize = 1200
    io.ImageResolution = ImageResolution.DPI_150
    io.HLRandWFViewsFileType = ImageFileType.PNG; io.ShadowViewsFileType = ImageFileType.PNG
    io.FilePath = os.path.join(OUT, n)
    try:
        doc.ExportImage(io)
        r["png"] = [p for p in os.listdir(OUT) if p.startswith(n)]
    except Exception as e:
        r["error"] = str(e)
    res.append(r)

t = Transaction(doc, "borrar vistas foto"); t.Start()
try:
    for i in made:
        doc.Delete(i)
    t.Commit()
except Exception:
    t.RollBack()
left = [i.Value for i in made if doc.GetElement(i) is not None]
__output__ = {"status": "completed_unverified" if not left else "partial",
              "summary": "fotos exportadas; vistas temporales borradas",
              "created_ids": [], "modified_ids": [], "deleted_ids": [],
              "verification": {"checked": True, "evidence": res, "vistas_restantes": left},
              "warnings": []}
