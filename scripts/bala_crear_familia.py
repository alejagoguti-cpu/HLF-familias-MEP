# -*- coding: utf-8 -*-
# HLF-BALA LED EMPOTRADA: origen = cara inferior del cielo; geometria hacia arriba (dentro del cielo)
from Autodesk.Revit.DB import *
import math, os
app = __revit__.Application
TPL = r'C:\ProgramData\Autodesk\RVT 2026\Family Templates\English\Metric Generic Model.rft'
OUT = r'C:\Users\aleja\Videos\Hotel\04_MODELADO\01_Revit\_familias\HLF-BALA LED EMPOTRADA.rfa'
MM = 1/304.8
fd = app.NewFamilyDocument(TPL)
log = []

def circle(r):
    a = CurveArray()
    a.Append(Arc.Create(XYZ(r*MM, 0, 0), XYZ(-r*MM, 0, 0), XYZ(0, r*MM, 0)))
    a.Append(Arc.Create(XYZ(-r*MM, 0, 0), XYZ(r*MM, 0, 0), XYZ(0, -r*MM, 0)))
    return a

def ext(loops, z0, z1, mat, name, solid=True):
    caa = CurveArrArray()
    for l in loops:
        moved = CurveArray()
        for c in l:
            moved.Append(c.CreateTransformed(Transform.CreateTranslation(XYZ(0, 0, z0*MM))))
        caa.Append(moved)
    sp = SketchPlane.Create(fd, Plane.CreateByNormalAndOrigin(XYZ.BasisZ, XYZ(0, 0, z0*MM)))
    e = fd.FamilyCreate.NewExtrusion(solid, caa, sp, (z1-z0)*MM)
    if solid and mat is not None:
        e.get_Parameter(BuiltInParameter.MATERIAL_ID_PARAM).Set(mat)
    log.append(name)
    return e

t = Transaction(fd, 'bala'); t.Start()
fd.OwnerFamily.FamilyCategory = fd.Settings.Categories.get_Item(BuiltInCategory.OST_LightingFixtures)
p = fd.OwnerFamily.get_Parameter(BuiltInParameter.FAMILY_ALLOW_CUT_WITH_VOIDS)
if p and not p.IsReadOnly: p.Set(1)
def M(name, rgb):
    mid = Material.Create(fd, name)
    fd.GetElement(mid).Color = Color(*rgb)
    return mid
mW = M('HLF-BALA ARO BLANCO', (245, 245, 243))
mR = M('HLF-BALA REFLECTOR GRIS', (135, 135, 135))
mD = M('HLF-BALA REFLECTOR OSCURO', (85, 85, 85))
mL = M('HLF-BALA LAMPARA', (225, 222, 212))

# aro visible: OD100 / ID62, 2 mm bajo el cielo
ext([circle(50), circle(31)], -2, 0, mW, 'aro')
# collar blanco que forra el borde del hueco
ext([circle(33), circle(31)], 0, 14, mW, 'collar')
# reflector: anillos escalonados que se cierran (efecto cono estriado)
ext([circle(31), circle(29)], 14, 24, mR, 'reflector 1')
ext([circle(31), circle(26)], 24, 32, mD, 'reflector 2')
ext([circle(31), circle(23)], 32, 40, mR, 'reflector 3')
ext([circle(31), circle(20)], 40, 48, mD, 'reflector 4')
# lampara al fondo (cara frontal estriada)
ext([circle(20)], 46, 50, mL, 'lampara')
ext([circle(8)], 45, 46, mR, 'lente centro')
# cuerpo / disipador arriba
ext([circle(34)], 50, 75, mD, 'cuerpo')
# vacio que perfora el cielo (sin adjuntar; se aplica con AddInstanceVoidCut)
ext([circle(32)], -1, 40, None, 'vacio', solid=False)
t.Commit()

so = SaveAsOptions(); so.OverwriteExistingFile = True
fd.SaveAs(OUT, so)
fd.Close(False)
__output__ = {'status': 'completed_unverified', 'saved': OUT, 'exists': os.path.exists(OUT), 'parts': log}
