from annotation.atlas import C
from .analyse import *
COL=dict(boundary=C['boundary'],land='#203344',water='#0A455E',coastline=C['coastline'],buildings='#BCCAD6',
         motorway='#FFE18A',trunk='#FFD260',primary='#ECAA34',secondary='#CAA2FF',tertiary='#A37AF5',residential='#9BAABD',
         service='#72869C',unclassified='#91A6B5',parking_aisles='#BCC6CB',parking='#FF922E',roundabouts='#FFEA48',
         mini_roundabouts='#FFEA48',t_junctions='#88D9FF',four_way='#3DF0C3',signals='#FFFFFF',crossings='#F5ACD9',crossing_ways='#F5ACD9',
         candidates='#FF4055',places='#A3D2EA',landmarks='#E1F5FF',previous='#FFAC4E')
ORDER=['land','water','buildings','parking','service','parking_aisles','residential','unclassified','tertiary','secondary','primary','trunk','motorway','coastline','roundabouts','mini_roundabouts','crossing_ways','crossings','t_junctions','four_way','signals','candidates','landmarks','places','previous','boundary']
NAMES={k:k.replace('_',' ').title() for k in ORDER}
NAMES.update(previous='Waterfront tile',t_junctions='Inferred T nodes',four_way='Four-arm nodes',signals='Signal nodes',crossings='Crossing nodes',candidates='Parking review sites',roundabouts='Roundabouts',parking='Parking areas',parking_aisles='Parking aisles',places='Place points',boundary='City extent')
def split(layers):
    data={k:layers.get(k,[]) for k in ORDER}
    for g,p in layers['roads']:
        data[p['highway'].removesuffix('_link')].append((g,p))
    data['previous']=[(TILE,{'name':'Previous 1.408 km² waterfront study'})]
    return data
def view():
    a,b,c,d=verify()[0].bounds
    return (a+c)/2,(b+d)/2
