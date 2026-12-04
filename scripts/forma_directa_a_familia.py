# -*- coding: utf-8 -*-
# Convierte DirectShapes del baño 215 en familias .rfa (FreeFormElement), conservando materiales.
from Autodesk.Revit.DB import *
from System.Collections.Generic import List
import os
app = __revit__.Application
doc = __revit__.ActiveUIDocument.Document
F = 304.8; MM = 1/F
TPL = r'C:\ProgramData\Autodesk\RVT 2026\Family Templates\English\Metric Generic Model.rft'
DIR = r'C:\Users\aleja\Videos\Hotel\04_MODELADO\01_Revit\_familias'
JOBS = [
    {'name': u'HLF-MOB BAÑO MESON MARMOL GRIS', 'ids': [763796, 763797], 'cat': BuiltInCategory.OST_Casework,
     'origin': 'back'},   # origen: centro X, cara posterior (muro), nivel de piso
    {'name': u'HLF-MOB BAÑO DIVISION VIDRIO DUCHA', 'ids': [770549, 770550], 'cat': BuiltInCategory.OST_GenericModel,
     'origin': 'start'},  # origen: centro del espesor, inicio de la division, nivel de piso
]
FLOOR = 3000*MM
for _d in list(app.Documents):
    if _d.IsFamilyDocument and not _d.PathName:
        try: _d.Close(False)
        except Exception: pass
res = {}
for job in JOBS:
    els = [doc.GetElement(ElementId(i)) for i in job['ids']]
    bbs = [e.get_BoundingBox(None) for e in els]
    mn = XYZ(min(b.Min.X for b in bbs), min(b.Min.Y for b in bbs), min(b.Min.Z for b in bbs))
    mx = XYZ(max(b.Max.X for b in bbs), max(b.Max.Y for b in bbs), max(b.Max.Z for b in bbs))
    if job['origin'] == 'back':
        org = XYZ((mn.X+mx.X)/2, mx.Y, FLOOR)
    else:
        org = XYZ((mn.X+mx.X)/2, mn.Y, FLOOR)
    tr = Transform.CreateTranslation(org.Negate())
    solids = []; skipped = 0; matids = set()
    for e in els:
        for g in e.get_Geometry(Options()):
            if isinstance(g, Solid) and g.Volume > 0:
                m = None
                for f in g.Faces:
                    m = f.MaterialElementId; break
                solids.append((SolidUtils.CreateTransformed(g, tr), m))
                if m and m != ElementId.InvalidElementId: matids.add(m)
            elif isinstance(g, GeometryInstance):
                for h in g.GetInstanceGeometry():
                    if isinstance(h, Solid) and h.Volume > 0:
                        m = None
                        for f in h.Faces:
                            m = f.MaterialElementId; break
                        solids.append((SolidUtils.CreateTransformed(h, tr), m))
                        if m and m != ElementId.InvalidElementId: matids.add(m)
                    else: skipped += 1
            else:
                skipped += 1
    fd = app.NewFamilyDocument(TPL)
    t = Transaction(fd, 'geo'); t.Start()
    fd.OwnerFamily.FamilyCategory = fd.Settings.Categories.get_Item(job['cat'])
    if fd.FamilyManager.CurrentType is None: fd.FamilyManager.NewType('Estandar')
    # copiar materiales del proyecto
    mp = {}
    for oid in matids:
        om = doc.GetElement(oid)
        nid = None
        try:
            r_ = ElementTransformUtils.CopyElements(doc, List[ElementId]([oid]), fd, Transform.Identity, CopyPasteOptions())
            for x in r_:
                if isinstance(fd.GetElement(x), Material): nid = x
        except Exception:
            nid = None
        if nid is None:
            ex = [m for m in FilteredElementCollector(fd).OfClass(Material) if m.Name == om.Name]
            nid = ex[0].Id if ex else Material.Create(fd, om.Name)
            fd.GetElement(nid).Color = om.Color
            job.setdefault('fallback', []).append(om.Name)
        mp[oid.Value] = nid
    n = 0
    for s, m in solids:
        ff = FreeFormElement.Create(fd, s)
        key = (m.Value if m else None)
        if key in mp:
            ff.get_Parameter(BuiltInParameter.MATERIAL_ID_PARAM).Set(mp[key])
        n += 1
    t.Commit()
    path = os.path.join(DIR, job['name'] + '.rfa')
    so = SaveAsOptions(); so.OverwriteExistingFile = True
    fd.SaveAs(path, so); fd.Close(False)
    res[job['name']] = {'solids': n, 'skipped': skipped, 'mats': [doc.GetElement(i).Name for i in matids],
                        'size_mm': [round((mx.X-mn.X)*F), round((mx.Y-mn.Y)*F), round((mx.Z-mn.Z)*F)],
                        'base_mm': round((mn.Z-FLOOR)*F), 'saved': os.path.exists(path), 'mat_fallback': job.get('fallback', [])}
res['status'] = 'completed_unverified'
__output__ = res
