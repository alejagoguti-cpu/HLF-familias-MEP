# -*- coding: utf-8 -*-
from Autodesk.Revit.DB.Visual import *
import os
app = __revit__.Application
TPL = r'C:\ProgramData\Autodesk\RVT 2026\Family Templates\English\Metric Generic Model.rft'
DIR = r'C:\Users\aleja\Videos\Hotel\04_MODELADO\01_Revit\_familias'
res = {'err': []}
class LO(IFamilyLoadOptions):
    def OnFamilyFound(self, a, b):
        b.Value = True; return True
    def OnSharedFamilyFound(self, a, b, c, d):
        c.Value = FamilySource.Family; d.Value = True; return True
def rect(x0, y0, x1, y1, z):
    a = CurveArray(); pts = [XYZ(x0*MM, y0*MM, z*MM), XYZ(x1*MM, y0*MM, z*MM), XYZ(x1*MM, y1*MM, z*MM), XYZ(x0*MM, y1*MM, z*MM)]
    for i in range(4): a.Append(Line.CreateBound(pts[i], pts[(i+1) % 4]))
    return a
def circ(cx, cy, r, z):
    a = CurveArray()
    a.Append(Arc.Create(XYZ((cx+r)*MM, cy*MM, z*MM), XYZ((cx-r)*MM, cy*MM, z*MM), XYZ(cx*MM, (cy+r)*MM, z*MM)))
    a.Append(Arc.Create(XYZ((cx-r)*MM, cy*MM, z*MM), XYZ((cx+r)*MM, cy*MM, z*MM), XYZ(cx*MM, (cy-r)*MM, z*MM)))
    return a
def newfam(name, typ, cut=False):
    for _d in list(app.Documents):
        if _d.IsFamilyDocument and not _d.PathName:
            try: _d.Close(False)
            except Exception: pass
    fd = app.NewFamilyDocument(TPL)
    t = Transaction(fd, name); t.Start()
    fd.OwnerFamily.FamilyCategory = fd.Settings.Categories.get_Item(BuiltInCategory.OST_GenericModel)
    fd.OwnerFamily.get_Parameter(BuiltInParameter.FAMILY_WORK_PLANE_BASED).Set(1)
    fd.OwnerFamily.get_Parameter(BuiltInParameter.FAMILY_ALWAYS_VERTICAL).Set(0)
    if cut: fd.OwnerFamily.get_Parameter(BuiltInParameter.FAMILY_ALLOW_CUT_WITH_VOIDS).Set(1)
    if fd.FamilyManager.CurrentType is None: fd.FamilyManager.NewType(typ)
    return fd, t
def M(fd, n, rgb):
    ex = [m for m in FilteredElementCollector(fd).OfClass(Material) if m.Name == n]
    if ex: return ex[0].Id
    m = fd.GetElement(Material.Create(fd, n)); m.Color = Color(*rgb); return m.Id
def ext(fd, loops, z0, z1, mat=None, solid=True):
    caa = CurveArrArray()
    for l in loops: caa.Append(l)
    e = fd.FamilyCreate.NewExtrusion(solid, caa, SketchPlane.Create(fd, Plane.CreateByNormalAndOrigin(XYZ.BasisZ, XYZ(0, 0, z0*MM))), (z1-z0)*MM)
    if mat: e.get_Parameter(BuiltInParameter.MATERIAL_ID_PARAM).Set(mat)
    return e
def save(fd, t, path):
    t.Commit(); so = SaveAsOptions(); so.OverwriteExistingFile = True; fd.SaveAs(path, so); fd.Close(False)
# 1. nicho ducha 300x500, 100 de fondo (Z de la familia = normal del muro, hacia la ducha)
NI = os.path.join(DIR, 'HLF-NICHO DUCHA MARMOL MARCO ACERO.rfa')
fd, t = newfam('nicho', 'Nicho 300x500', cut=True)
mM = M(fd, 'HLF-NICHO MARMOL GRIS', (175, 172, 165)); mA = M(fd, 'HLF-ACERO INOX CEPILLADO', (190, 192, 194))
W, H, D = 300, 500, 100
ext(fd, [rect(-W/2.0, -H/2.0, W/2.0, H/2.0, -D - 15)], -D - 15, 2, solid=False)                          # vacio que perfora enchape y muro
ext(fd, [rect(-W/2.0, -H/2.0, W/2.0, H/2.0, -D - 15)], -D - 15, -D, mM)                                  # fondo marmol
ext(fd, [rect(-W/2.0, -H/2.0, W/2.0, -H/2.0 + 15, -D)], -D, 0, mM)                                       # base
ext(fd, [rect(-W/2.0, H/2.0 - 15, W/2.0, H/2.0, -D)], -D, 0, mM)                                         # techo
ext(fd, [rect(-W/2.0, -H/2.0 + 15, -W/2.0 + 15, H/2.0 - 15, -D)], -D, 0, mM)                             # lados
ext(fd, [rect(W/2.0 - 15, -H/2.0 + 15, W/2.0, H/2.0 - 15, -D)], -D, 0, mM)
ext(fd, [rect(-W/2.0 - 12, -H/2.0 - 12, W/2.0 + 12, H/2.0 + 12, 0), rect(-W/2.0, -H/2.0, W/2.0, H/2.0, 0)], 0, 3, mA)   # marco acero
save(fd, t, NI)
# 2. portarrollos negro mate
PR = os.path.join(DIR, 'HLF-PORTARROLLOS NEGRO MATE.rfa')
fd, t = newfam('portarrollos', 'Negro mate')
mN = M(fd, 'HLF-ACCESORIO NEGRO MATE', (28, 28, 30))
ext(fd, [rect(-12, -30, 12, 30, 0)], 0, 8, mN)                 # roseta
ext(fd, [circ(0, 0, 6, 8)], 8, 30, mN)                         # brazo hacia afuera
ext(fd, [rect(0, -6, 150, 6, 30)], 30, 42, mN)                 # barra horizontal (eje X de la familia)
save(fd, t, PR)
# 3. gancho cromado
GA = os.path.join(DIR, 'HLF-GANCHO TOALLA CROMO.rfa')
fd, t = newfam('gancho', 'Cromo')
mC = M(fd, 'HLF-CROMO BRILLANTE', (210, 212, 216))
ext(fd, [rect(-15, -15, 15, 15, 0)], 0, 6, mC)
ext(fd, [rect(-8, -6, 8, 6, 6)], 6, 55, mC)
ext(fd, [rect(-8, 0, 8, 25, 55)], 55, 62, mC)
save(fd, t, GA)
t = Transaction(doc, 'HLF cargar nicho, portarrollos y gancho'); t.Start()
for p in (NI, PR, GA): doc.LoadFamily(p, LO())
t.Commit()
def sym(n): return [s for s in FilteredElementCollector(doc).OfClass(FamilySymbol) if s.Family.Name == n][0]
bt = doc.GetElement(ElementId(631999)); tr = bt.GetTransform(); b = bt.get_BoundingBox(None); c = (b.Min+b.Max)/2; Z0 = b.Min.Z
L = Transform.Identity; L.Origin = XYZ(c.X, c.Y, Z0); L.BasisX = tr.BasisX; L.BasisY = tr.BasisY; L.BasisZ = XYZ.BasisZ
def P(x, y, z): return L.OfPoint(XYZ(x*MM, y*MM, z*MM))
ri = ReferenceIntersector(ElementClassFilter(Wall), FindReferenceTarget.Face, RAYV)
def put(fam, x, y, z, nloc, com):
    n = L.OfVector(XYZ(nloc[0], nloc[1], 0)); p = P(x, y, z)
    h = ri.FindNearest(p + n*(300*MM), -n)
    s = sym(fam)
    if not s.IsActive: s.Activate()
    rd = XYZ.BasisZ.CrossProduct(n)
    i = doc.Create.NewFamilyInstance(h.GetReference(), h.GetReference().GlobalPoint, rd, s)
    doc.Regenerate()
    d = p - i.GetTransform().Origin; d = d - n.Multiply(d.DotProduct(n)); ElementTransformUtils.MoveElement(doc, i.Id, d)
    i.LookupParameter('Comentarios').Set('HLF P2 | 225 | ' + com + ' (foto obra)')
    return i, doc.GetElement(h.GetReference().ElementId)
t = Transaction(doc, 'HLF 225 nicho ducha, portarrollos y gancho'); t.Start()
try:
    ni, host = put('HLF-NICHO DUCHA MARMOL MARCO ACERO', 4103, -4900, 1300, (1, 0), 'nicho ducha marmol marco acero')
    doc.Regenerate()
    cut = []
    bb = ni.get_BoundingBox(None)
    for w in FilteredElementCollector(doc).OfClass(Wall).WherePasses(BoundingBoxIntersectsFilter(Outline(bb.Min, bb.Max))):
        try:
            if InstanceVoidCutUtils.CanBeCutWithVoid(w):
                InstanceVoidCutUtils.AddInstanceVoidCut(doc, w, ni); cut.append(w.Name[:28])
        except Exception: pass
    res['nicho'] = [int(ni.Id.Value), host.Name[:28], cut]
    pr, h2 = put('HLF-PORTARROLLOS NEGRO MATE', 3189, -3420, 750, (1, 0), 'portarrollos negro mate'); res['portarrollos'] = [int(pr.Id.Value), h2.Name[:28]]
    ga, h3 = put('HLF-GANCHO TOALLA CROMO', 3700, -4107, 1150, (0, 1), 'gancho toalla cromo'); res['gancho'] = [int(ga.Id.Value), h3.Name[:28]]
    res['commit'] = str(t.Commit())
except Exception as ex:
    res['err'].append(str(ex)[:200])
    if t.HasStarted() and not t.HasEnded(): t.RollBack()
# apariencias
mats = dict((m.Name, m) for m in FilteredElementCollector(doc).OfClass(Material))
base = [a for a in FilteredElementCollector(doc).OfClass(AppearanceAssetElement) if a.Name == 'HLF-ROCIADOR ESCUDO BLANCO APARIENCIA'][0]
SPEC = {'HLF-NICHO MARMOL GRIS': ((175, 172, 165), 0.6), 'HLF-ACERO INOX CEPILLADO': ((190, 192, 194), 0.75), 'HLF-ACCESORIO NEGRO MATE': ((28, 28, 30), 0.25)}
t = Transaction(doc, 'apariencia'); t.Start()
for n in SPEC:
    m = mats.get(n)
    if not m: continue
    an = n + ' APARIENCIA'; ex = [a for a in FilteredElementCollector(doc).OfClass(AppearanceAssetElement) if a.Name == an]
    m.AppearanceAssetId = (ex[0] if ex else base.Duplicate(an)).Id
t.Commit()
t = Transaction(doc, 'color'); t.Start()
for n, (rgb, gl) in SPEC.items():
    m = mats.get(n)
    if not m: continue
    with AppearanceAssetEditScope(doc) as sc:
        ed = sc.Start(m.AppearanceAssetId); ed.FindByName('generic_diffuse').SetValueAsColor(Color(*rgb))
        g = ed.FindByName('generic_glossiness')
        if g is not None:
            try: g.Value = gl
            except Exception: pass
        sc.Commit(True)
    m.Color = Color(*rgb)
t.Commit()
doc.Save(SaveOptions())
__output__ = res
