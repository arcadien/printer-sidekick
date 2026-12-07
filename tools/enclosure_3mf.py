"""Build mechanicals/enclosure.3mf with the base and the lid as two separate objects.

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


def main():
    openscad = sys.argv[1] if len(sys.argv) > 1 else 'openscad'
    with tempfile.TemporaryDirectory() as tmp:
        base = export(openscad, 'base', tmp)
        lid = export(openscad, 'lid', tmp)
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
