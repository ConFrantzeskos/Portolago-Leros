"""Five stops in one day. Cameras in the building sheets, 36 mm gate.
Blender Python day.py querini [coffee ...]. CPU, no saved scene.
"""
from stage import Matrix, Vector, bpy, daylight, draw, life, link, m, s, sys
from importlib import import_module

# Local solar hours, one continuous spring day to check the directions of shadows.
HOURS = dict(querini=8, market=10+1/6, school=12.5, cinema=12.5, palazzine=16.5, hospital=18.)
VIEWS = {
    'querini': {
        'coffee': ((19.76,11.26,1.56),(18.56,10.70,1.32),35,3.2,-.86),
        'nickel': ((19.37,11.44,1.23),(18.57,10.74,1.19),50,3.6,-.88),
        'away': ((36.75,-.09,1.22),(9.0,1.82,1.71),54,4.5,-.60,.15,True),
    },
    'market': {
        'tipping': ((-12.72,6.53,1.655),(-11.96,6.05,1.396),45,4.0,-.16),
        'leaf': ((-11.74,7.14,1.527),(-11.88,6.03,1.431),47,4.0,-.19),
        'balance': ((-12.76,6.53,1.55),(-11.96,6.03,1.40),40,4.,-.10),
        'roof': ((-9.70,4.27,1.46),(.12,-.39,4.75),17,4.5,-.43),
        'weight': ((-12.51,6.82,1.70),(-11.72,6.24,1.55),38,3.5,-.43),
        'circle': ((-3.4,2.5,1.27),(.1,-.18,11.2),15,5.6,-.57),
    },
    'school': {
        'ink': ((22.55,8.42,1.76),(21.65,7.94,1.55),43,3.2,-.72),
        'bell': ((22.83,8.44,1.60),(21.46,7.91,1.51),28,3.2,-.66),
    },
    'cinema': {
        'bend': ((-3.02,35.55,2.8),(-2.61,34.37,3.01),32,3.6,-.85),
        'palm': ((-2.96,35.37,2.53),(-2.68,34.53,2.67),48,3.2,-.87),
    },
    'palazzine': {
        'letter': ((17.99,3.64,4.89),(17.41,3.52,4.66),35,4,-.66),
        'unfinished': ((17.93,3.49,4.73),(17.43,3.565,4.62),58,2.5,-.61),
    },
    'hospital': {
        'key': ((14.20,-15.75,1.38),(13.84,-17.52,.83),33,5,-.68),
        'heel': ((14.2,-15.92,.89),(13.69,-17.71,.65),43,4,-.65),
    },
}


def ring(group):
    # The working town predates the lighter columns. Use the current town finish in memory.
    cream=m.plaster("Wall columns", "e8dfcc")
    for o in group.all_objects:
        if o.type=='MESH' and 'market_column_' in o.name:
            for slot in o.material_slots:
                if slot.material and 'column' in slot.material.name.lower():
                    slot.material=cream


def parcel(key):
    if key == 'market':
        import mercato, moves
        from stage import root
        with bpy.data.libraries.load(str(root.parent/'town/town.blend')) as (src,dst):
            dst.objects=[o for o in src.objects if o.startswith('Court ') or ' of the court' in o]
            dst.collections=[n for n in src.collections if n.endswith('Mercato di Portolago')]
        group, = dst.collections
        s.collection.children.link(group)
        for o in dst.objects:
            if o not in list(group.all_objects): group.objects.link(o)
        print('GARDEN', [o.name for o in dst.objects], flush=True)
        bpy.context.view_layer.update()
        local=Matrix(moves.PLACES["market"]).inverted()
        for o in group.all_objects:
            o.matrix_world=local@o.matrix_world
        bpy.context.view_layer.update()
        ring(group)
        stock=mercato.stock(s,Matrix())
        bpy.context.view_layer.update()
        for o in stock.objects:
            if "balance" in o.name.lower() or "scale" in o.name.lower(): print('SCALE',o.name,tuple(o.location),flush=True)
        return 17.1
    module = import_module(key)
    site = 'palazzina-06' if key=='palazzine' else key
    module.build(site)
    return module.SITES[site]['turn']


def rail_detail():
    """Use the actual top of the handrail for focus. Stay on the existing stair mark."""
    from stage import shoot
    eye,target,lens,*_=VIEWS['cinema']['bend']
    eye=Vector(eye)
    matrix=(Vector(target)-eye).to_track_quat('-Z','Y')
    bpy.context.view_layer.update()
    graph=bpy.context.evaluated_depsgraph_get()
    # Measure a strip across the picture at the height of the glint.
    hits=[]
    for i in range(36,98):
        direction=matrix@Vector(((i/100-.5)*36/lens,-.028,-1))
        ok,p,n,face,ob,_=s.ray_cast(graph,eye,direction,distance=5)
        if not ok or ob.type!='MESH' or face<0: continue
        mesh=ob.evaluated_get(graph).data
        if face>=len(mesh.polygons):continue
        mat=mesh.materials[mesh.polygons[face].material_index]
        if not mat or 'stair rail walnut' not in mat.name.lower():continue
        hits.append((i,p,mat.name,mesh.attributes.get('laid') is not None))
    print('RAIL',len(hits),flush=True)
    if not hits:raise ValueError('No visible walnut under the chosen scan line')
    x,p,mat,laid=hits[len(hits)//2]
    print('FOCUS',x,tuple(p),round((p-eye).length,3),mat,laid,flush=True)
    assert laid
    shoot.quality(s,960,32)
    # Two lenses on the same point, one for the curve and one for the pores.
    return {'follow':(tuple(eye),tuple(p),34,5.6,-.85),
            'pores':(tuple(eye),tuple(p),72,6.3,-.84)}


if __name__=='__main__':
    key,*names=sys.argv[1:]
    if key in ('market','palazzine'):
        from stage import shoot
        shoot.quality(s,576,26)
    turn=parcel(key)
    k=life.Kit()
    k.box(-160,160,-160,160,-.39,-.03,m.surface('Paving','gravel_concrete','bead97',.4,.4,.009))
    link(k.object('Ground for reflected light'))
    daylight(HOURS[key],turn=turn,day='1939-04-06',skyname='clear low' if HOURS[key]>=16 else 'high' if key=='market' else 'blue')
    assert s.cycles.device=='CPU' and s.render.threads==3
    if key=='cinema' and any(q in names for q in ['follow','pores']):
        VIEWS[key].update(rail_detail())
    for name in names or VIEWS[key]:
        draw('day-'+name,*VIEWS[key][name])
