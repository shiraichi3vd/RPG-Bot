def add_clue(p: dict, clue_id: str, note: str):
  clues = p.setdefault("clues", {})

  if clue_id not in clues:
      clues[clue_id] = {
          "level": 1,
          "notes": [note],
          "flags": {}
      }
  else:
      clues[clue_id]["level"] += 1
      clues[clue_id]["notes"].append(note)
