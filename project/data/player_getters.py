def get_hp(p):
  return p["resources"]["hp"], p["limits"]["max_hp"]

def get_mp(p):
  return p["resources"]["mp"], p["limits"]["max_mp"]

def get_ap(p):
  return p["resources"]["ap"], p["limits"]["max_ap"]

def get_ability(p, key):
  return p["abilities"].get(key, 0)

def get_combat(p, key):
  return p["combat"].get(key, 0)
