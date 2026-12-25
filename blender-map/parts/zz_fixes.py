"""Small cross-area fixes, applied after every other part."""
def build(g):
    # the front palms of the games room poked through the front wall
    for o in g['bpy'].data.objects:
        if 27 < o.location.x < 40.5 and abs(o.location.y - 1.9) < .05 and o.users_collection and o.users_collection[0].name == 'GamesRoom':
            print("PART zz moved", o.name)
            o.location.y += .55
            o.location.x += .3 if o.location.x < 30 else -.3
