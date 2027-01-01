# SPDX-License-Identifier: MIT
"""Biome bands and surface rules for Barnarda C. See port_gto_worlds.py."""

PREFIX = "stellaris_far_orbits:barnarda_c/"


def climate():
    """Use the planet's existing noise fields. No vertical biome changes or cave biomes."""
    zones = []
    full = [-2, 2]

    def zone(biome, coast, ridges=full, erosion=full, humidity=full):
        zones.append({'biome': PREFIX + biome, 'parameters': {
            'continentalness': coast, 'weirdness': ridges, 'erosion': erosion, 'humidity': humidity,
            'temperature': full, 'depth': full, 'offset': 0}})

    zone('deep_lukewarm_ocean', [-2, -0.455])
    zone('lukewarm_ocean', [-0.455, -0.19])
    zone('beach', [-0.19, -0.11])
    land = [-0.11, 2]
    zone('warm_river', land, [-0.05, 0.05])
    for ridges in ([-2, -0.05], [0.05, 2]):
        zone('cloud_forest', land, ridges, [-2, -0.28])
        zone('orchid_swamp', land, ridges, [0.35, 2], [0.04, 2])
        zone('blooming_valley', land, ridges, [-0.28, 0.35], [0.18, 2])
        zone('yosemite_lowlands', land, ridges, [-0.28, 0.35], [-2, 0.18])
        zone('yosemite_lowlands', land, ridges, [0.35, 2], [-2, 0.04])
    return {'type': 'minecraft:multi_noise', 'biomes': zones}


def surface():
    """Cap floors above the preliminary surface, leaving the original bedrock and cave floors alone."""
    def at(condition, rule):
        return {'type': 'minecraft:condition', 'if_true': condition, 'then_run': rule}

    def sequence(*rules):
        return {'type': 'minecraft:sequence', 'sequence': list(rules)}

    def block(name):
        return {'type': 'minecraft:block', 'result_state': {'Name': 'minecraft:' + name}}

    def region(*biomes):
        return {'type': 'minecraft:biome', 'biome_is': [PREFIX + b for b in biomes]}

    def floor(under):
        return {'type': 'minecraft:stone_depth', 'surface_type': 'floor', 'offset': 0,
                'add_surface_depth': under, 'secondary_depth_range': 0}

    dry = {'type': 'minecraft:water', 'offset': 0, 'surface_depth_multiplier': 0, 'add_stone_depth': False}
    # Keep the sand on the lower slopes. Islands and cliffs rising above the beach can support trees.
    shore = {'type': 'minecraft:not', 'invert': {'type': 'minecraft:y_above', 'anchor': {'absolute': 68},
                                                'surface_depth_multiplier': 0, 'add_stone_depth': False}}
    return at({'type': 'minecraft:above_preliminary_surface'}, at(floor(True), sequence(
        at(shore, at(region('beach'), block('sand'))),
        at(floor(False), sequence(
            at(dry, block('grass_block')),
            at(region('deep_lukewarm_ocean'), block('gravel')),
            at(region('orchid_swamp'), block('mud')),
            block('sand'))),
        at(region('lukewarm_ocean', 'deep_lukewarm_ocean'), block('sandstone')),
        block('dirt'))))
