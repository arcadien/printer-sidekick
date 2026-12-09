"""Build mechanicals/enclosure.3mf with the base and the lid as two separate objects, or refresh their meshes in it.

If the file is an OrcaSlicer project (3D/Objects/base_*.model, lid_*.model), only the two meshes are replaced:
plates, positions, rotations and print settings stay (as Spit's tools/update_orca_project.py). Orca stores each mesh
centred on its own bounding box, the plate position in the build item; the item's z is set to half the new height.

OpenSCAD merges everything it exports into one 3MF object, so each part is exported on its own (both already in print
orientation) and the meshes are joined here; the lid is placed right of the base with a 5 mm gap, front edges aligned.
Run: python3 -I tools/enclosure_3mf.py [path/to/openscad]
"""
import os
import re
import subprocess
import sys
import tempfile
import zipfile

SCAD = 'mechanicals/enclosure.scad'
OUT = 'mechanicals/enclosure.3mf'
NS = 'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'
GAP = 5.0


def export(openscad, part, tmp):
    path = os.path.join(tmp, part + '.3mf')
    subprocess.run([openscad, '-q', '-D', f'part="{part}"', '-o', path, SCAD], check=True)
    with zipfile.ZipFile(path) as z:
        model = z.read('3D/3dmodel.model').decode('utf-8')
    verts = [tuple(float(v) for v in m) for m in
             re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', model)]
    tris = re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', model)
    assert verts and tris, part
    return verts, tris


def mesh(oid, name, verts, tris, dx, dy):
    v = '\n'.join(f'<vertex x="{x + dx:.6f}" y="{y + dy:.6f}" z="{z:.6f}"/>' for x, y, z in verts)
    t = '\n'.join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in tris)
    return (f'<object id="{oid}" name="{name}" type="model"><mesh><vertices>\n{v}\n</vertices>'
            f'<triangles>\n{t}\n</triangles></mesh></object>')


def centred(verts):
    lo = [min(v[k] for v in verts) for k in range(3)]
    hi = [max(v[k] for v in verts) for k in range(3)]
    c = [(lo[k] + hi[k]) / 2 for k in range(3)]
    return [tuple(v[k] - c[k] for k in range(3)) for v in verts], hi[2] - lo[2]


def refresh_orca(parts):
    """Replace the base and lid meshes of the Orca project in OUT; everything else is copied as is."""
    zin = zipfile.ZipFile(OUT)
    model = zin.read('3D/3dmodel.model').decode('utf-8')
    wrapper = {path: oid for oid, path in
               re.findall(r'<object id="(\d+)"[^>]*>\s*<components>\s*<component p:path="([^"]+)"', model)}
    new, half_z = {}, {}
    for name in zin.namelist():
        m = re.match(r'3D/Objects/(base|lid)_\d+\.model$', name)
        if not m:
            continue
        verts, tris = parts[m.group(1)]
        verts, height = centred(verts)
        v = '\n'.join(f'     <vertex x="{x:.7g}" y="{y:.7g}" z="{z:.7g}"/>' for x, y, z in verts)
        t = '\n'.join(f'     <triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in tris)
        xml = f'<mesh>\n    <vertices>\n{v}\n    </vertices>\n    <triangles>\n{t}\n    </triangles>\n   </mesh>'
        new[name] = re.sub(r'<mesh>.*?</mesh>', lambda _, xml=xml: xml, zin.read(name).decode('utf-8'), count=1,
                           flags=re.DOTALL)
        half_z[wrapper['/' + name]] = height / 2
    assert len(new) == 2, f'base and lid objects expected in {OUT}, found {sorted(new)}'

    def fix_item(mo):
        tr = mo.group(2).split()
        tr[11] = f'{half_z[mo.group(1)]:.6g}'
        return mo.group(0).replace(mo.group(2), ' '.join(tr))
    model = re.sub(r'<item objectid="(\d+)"[^>]*transform="([^"]+)"', fix_item, model)
    tmp = OUT + '.tmp'
    with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zout:
        for info in zin.infolist():
            data = model.encode() if info.filename == '3D/3dmodel.model' else \
                new[info.filename].encode() if info.filename in new else zin.read(info.filename)
            zout.writestr(info, data)
    zin.close()
    os.replace(tmp, OUT)
    print(f'{OUT}: Orca project, base and lid meshes refreshed (heights {", ".join(f"{2 * h:.2f}" for h in half_z.values())} mm)')


def main():
    openscad = sys.argv[1] if len(sys.argv) > 1 else 'openscad'
    with tempfile.TemporaryDirectory() as tmp:
        base = export(openscad, 'base', tmp)
        lid = export(openscad, 'lid', tmp)
    if os.path.exists(OUT) and any(n.startswith('3D/Objects/') for n in zipfile.ZipFile(OUT).namelist()):
        return refresh_orca({'base': base, 'lid': lid})
    dx = max(x for x, _, _ in base[0]) - min(x for x, _, _ in lid[0]) + GAP
    dy = min(y for _, y, _ in base[0]) - min(y for _, y, _ in lid[0])  # same front edge
    for name, (verts, _) in (('base', base), ('lid', lid)):
        assert min(z for _, _, z in verts) > -1e-6, f'{name} below the bed'
    model = (f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" xmlns="{NS}">'
             f'<resources>{mesh(1, "base", *base, 0, 0)}{mesh(2, "lid", *lid, dx, dy)}</resources>'
             '<build><item objectid="1"/><item objectid="2"/></build></model>\n')
    with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml',
                   '<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/'
                   'content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.'
                   'relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing'
                   '-3dmodel+xml"/></Types>\n')
        z.writestr('_rels/.rels',
                   '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/'
                   'package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.'
                   'microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>\n')
        z.writestr('3D/3dmodel.model', model)
    with zipfile.ZipFile(OUT) as z:  # self-check: two objects, two build items
        m = z.read('3D/3dmodel.model').decode('utf-8')
    assert m.count('<object ') == 2 and m.count('<item ') == 2
    print(f'{OUT}: base + lid, lid shifted {dx:.1f} mm')


if __name__ == '__main__':
    main()
