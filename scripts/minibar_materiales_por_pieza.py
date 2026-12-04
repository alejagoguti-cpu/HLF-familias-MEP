# -*- coding: utf-8 -*-
# Minibar ME-02: reemplaza la geometria importada por DirectShapes propios con materiales por pieza.
from Autodesk.Revit.DB import *
from System.Collections.Generic import List
import os
app = __revit__.Application
doc = __revit__.ActiveUIDocument.Document
F = 304.8; MM = 1/F
BK = r'C:\Users\aleja\Videos\Hotel\04_MODELADO\01_Revit\_familias\backup\HLF-MOB ME-02 Minibar Acolchado Curvo (antes texturas).rfa'
res = {}
class LO(IFamilyLoadOptions):
    def OnFamilyFound(self, a, b):
        b.Value = True; return True
    def OnSharedFamilyFound(self, a, b, c, d):
        c.Value = FamilySource.Family; d.Value = True; return True
SRC = r'C:\Users\aleja\Videos\Hotel\04_MODELADO\01_Revit\_familias\minibar_v2\HLF-MOB ME-02 Minibar Acolchado Curvo.rfa'
fd = app.OpenDocumentFile(SRC)
t = Transaction(fd, 'reconstruir minibar'); t.Start()
mats = dict((m.Name, m) for m in FilteredElementCollector(fd).OfClass(Material))
REN = {'MARTILLADO': ('HLF-MINIBAR CUERO ACOLCHADO', (38, 32, 28)),
       'Corten': ('HLF-MINIBAR CUERO LATERAL', (44, 37, 32)),
       'Neolith Amazonico': ('HLF-MINIBAR CUBIERTA MARMOL', (150, 142, 128))}
for old, (new, rgb) in REN.items():
    if old in mats and new not in mats:
        mats[old].Name = new; mats[old].Color = Color(*rgb)
mats = dict((m.Name, m) for m in FilteredElementCollector(fd).OfClass(Material))
def M(n, rgb):
    if n in mats: return mats[n]
    m = fd.GetElement(Material.Create(fd, n)); m.Color = Color(*rgb); mats[n] = m; return m
porc = M('HLF-MINIBAR PORCELANA BLANCA', (240, 238, 232))
negro = mats.get('Plastic_Simple_Shiny_Black') or M('Plastic_Simple_Shiny_Black', (20, 20, 20))
cuero = M('HLF-MINIBAR CUERO ACOLCHADO', (38, 32, 28))
imp = list(FilteredElementCollector(fd).OfClass(ImportInstance))[0]
# recolectar piezas: (lista de triangulos, material_id original, bbox)
pieces = []
def tris_of_solid(s):
    out = []
    for f in s.Faces:
        m = f.Triangulate()
        mid = f.MaterialElementId
        for i in range(m.NumTriangles):
            tr = m.get_Triangle(i)
            out.append(([tr.get_Vertex(0), tr.get_Vertex(1), tr.get_Vertex(2)], mid))
    return out
def tris_of_mesh(m):
    out = []
    for i in range(m.NumTriangles):
        tr = m.get_Triangle(i)
        out.append(([tr.get_Vertex(0), tr.get_Vertex(1), tr.get_Vertex(2)], m.MaterialElementId))
    return out
def walk(g):
    for x in g:
        if isinstance(x, Solid) and x.Volume > 0: pieces.append(tris_of_solid(x))
        elif isinstance(x, Mesh): pieces.append(tris_of_mesh(x))
        elif isinstance(x, GeometryInstance): walk(x.GetInstanceGeometry())
walk(imp.get_Geometry(Options()))
# cubierta y huella de la cafetera
mid2name = dict((m.Id.Value, m.Name) for m in mats.values())
top_counter = None; cx = [1e9, -1e9, 1e9, -1e9]
for pc in pieces:
    for tri, mid in pc:
        n = mid2name.get(mid.Value, '')
        if n == 'HLF-MINIBAR CUBIERTA MARMOL':
            z = max(v.Z for v in tri); top_counter = z if top_counter is None else max(top_counter, z)
        if n == 'Plastic_Simple_Shiny_Black':
            for v in tri:
                cx[0] = min(cx[0], v.X); cx[1] = max(cx[1], v.X); cx[2] = min(cx[2], v.Y); cx[3] = max(cx[3], v.Y)
res['top_counter_mm'] = round(top_counter*F) if top_counter else None
res['cafetera_huella_mm'] = [round(v*F) for v in cx]
# agrupar triangulos por material final
groups = {}
nofix = 0
for pc in pieces:
    for tri, mid in pc:
        n = mid2name.get(mid.Value, None) if mid != ElementId.InvalidElementId else None
        tzmin = min(v.Z for v in tri)
        tcx = sum(v.X for v in tri)/3.0; tcy = sum(v.Y for v in tri)/3.0
        on_top = top_counter is not None and tzmin > top_counter + 0.5*MM and n != 'HLF-MINIBAR CUBIERTA MARMOL'
        in_coffee = (cx[0]-10*MM) <= tcx <= (cx[1]+10*MM) and (cx[2]-10*MM) <= tcy <= (cx[3]+10*MM)
        if on_top and n != 'Gold Blurry':
            tgt = negro.Id if in_coffee else porc.Id   # cafetera / tazas y jarras
        elif n is None or n == 'HLF-MOB MELAMINA SIKUANI':
            tgt = cuero.Id
        else:
            tgt = mid
        groups.setdefault(tgt.Value, []).append(tri)
res['grupos'] = dict((fd.GetElement(ElementId(k)).Name if fd.GetElement(ElementId(k)) else str(k), len(v)) for k, v in groups.items())
made = 0; errs = []
for k, tris in groups.items():
    b = TessellatedShapeBuilder()
    b.OpenConnectedFaceSet(False)
    for tri in tris:
        try:
            b.AddFace(TessellatedFace(List[XYZ](tri), ElementId(k)))
        except Exception:
            pass
    b.CloseConnectedFaceSet()
    ok = False
    for tgt_, fb_ in ((TessellatedShapeBuilderTarget.AnyGeometry, TessellatedShapeBuilderFallback.Mesh),
                      (TessellatedShapeBuilderTarget.Mesh, TessellatedShapeBuilderFallback.Salvage)):
        try:
            b.Target = tgt_; b.Fallback = fb_
            b.Build()
            r_ = b.GetBuildResult()
            ds = DirectShape.CreateElement(fd, ElementId(BuiltInCategory.OST_GenericModel))
            ds.SetShape(r_.GetGeometricalObjects())
            made += 1; ok = True
            break
        except Exception as ex:
            last = '%s: %s' % (type(ex).__name__, getattr(ex, 'Message', str(ex)))
    if not ok:
        errs.append(((fd.GetElement(ElementId(k)).Name) if fd.GetElement(ElementId(k)) else str(k)) + ' -> ' + last[:150])
res['directshapes'] = made; res['errs'] = errs
if made and not errs:
    try:
        imp.Pinned = False
    except Exception:
        pass
    try:
        fd.Delete(imp.Id)
        res['import'] = 'borrado'
    except Exception:
        p = imp.get_Parameter(BuiltInParameter.IS_VISIBLE_PARAM)
        if p and not p.IsReadOnly:
            p.Set(0); res['import'] = 'oculto'
        else:
            res['import'] = 'no se pudo quitar'
t.Commit()
if made and not errs:
    fd.Save()
    fd.LoadFamily(doc, LO())
fd.Close(False)
res['status'] = 'completed_unverified'
__output__ = res
