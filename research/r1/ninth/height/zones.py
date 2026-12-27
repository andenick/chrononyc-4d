"""2017 study hypotheses drawn from training profiles in the R1H scene axes."""
from shapely import Polygon, MultiPolygon, orient_polygons, union_all, get_parts
from returns import AREAS, DESIGN, scene
from pathlib import Path
import sys
import json


def zones(slug):
    if slug=='charlotte_st':
        yield 'south_tip',14.4,[(48,50),(75,50),(75,57.0),(48,55.4)]
        yield 'south_roof',10.1,[(48,49),(75,49),(75,68.2),(48,66.6)]
        yield 'west_rise',25.6,[(29,67.1),(34.2,67.4),(34.1,69.5),(36.8,69.7),(36.1,80.3),(29,79.9)]
        yield 'east_rise',25.6,[(84.1,73.4),(92,73.9),(92,84.6),(83.4,84.1)]
        yield 'central_rise',27.1,[(49.8,74.8),(75.7,76.4),(75.3,82.1),(49.4,80.5)]
        yield 'main',23.2,None
    else:
        yield 'north_tower',29.1,[(42.4,-114.0),(49.5,-114.6),(50.2,-106.6),(43.1,-106.0)]
        yield 'south_tower',29.1,[(15.1,-148.3),(18.7,-154.8),(26.1,-150.7),(22.5,-144.2)]
        yield 'rear_arc',9.9,[(22,-145.8),(29,-141.1),(35.9,-133.4),(40.8,-125.4),
                               (44.4,-113.2),(49.5,-114.6),(49.2,-116.1),(70,-117.5),(71,-160),
                               (34,-160),(31.4,-152.4),(26.1,-150.7)]
        yield 'south_end',14.1,[(20,-201.3),(40,-190.2),(33.4,-178),(35.3,-167.5),(64,-175.6),(57,-220),(20,-220)]
        yield 'north_front',23.1,[(6,-96.4),(27.5,-98.2),(26.9,-105.1),(10.1,-103.7)]
        yield 'west_front',23.1,[(-6.7,-122.8),(1.7,-138.1),(8.1,-134.5),(-1.1,-117.8)]
        yield 'west_return',19.9,[(1.3,-137.6),(10,-153.1),(19.9,-147.7),(11.6,-132.6)]
        yield 'entry',18.4,[(-6,-115),(4,-119.6),(8,-119.3),(14,-111.4),(12,-101.7),(4,-103)]
        yield 'inner_rise',21.9,[(7,-124),(11,-131.5),(19.9,-124.4),(16.8,-118.9),(10,-120.7)]
        yield 'center',15.7,[(-3,-118.3),(11.3,-95.9),(44.6,-98.7),(44.0,-105.6),
                             (57,-106.7),(56,-121),(40,-142),(20.9,-148.4),
                             (16,-149)]
        yield 'wings',17.5,None


def build(full,slug):
    sc,row,footprint = scene(full,slug)
    remain = footprint
    solids = []
    for name, height, ring in zones(slug):
        if ring:
            clip = Polygon(ring)
            assert clip.is_valid, name
            zone,remain = remain.intersection(clip), remain.difference(clip)
        else:
            zone = remain
        parts = []
        for p in get_parts(orient_polygons(zone)):
            if p.area<1e-6:
                continue
            parts.append([list(r.coords) for r in [p.exterior,*p.interiors]])
        assert parts, name
        print(slug,name,round(zone.area,3),len(parts))
        solids.append(dict(name=name,height=height,parts=parts))
    shapes = [Polygon(r[0],r[1:]) for s in solids for r in s['parts']]
    assert all(p.is_valid for p in shapes)
    assert abs(sum(p.area for p in shapes)-footprint.area)<1e-5
    assert union_all(shapes).symmetric_difference(footprint).area<1e-5
    return dict(bin=row['bin'],ground=29.05 if slug=='charlotte_st' else 46.19,solids=solids)


if __name__=='__main__':
    payload=dict(public=False,accepted=False,layer='9306',areas={s:build(Path(sys.argv[1]),s) for s in AREAS})
    Path(sys.argv[2]).write_text(json.dumps(payload,allow_nan=False,separators=(',',':'))+'\n')
