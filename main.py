from fastmcp import FastMCP

app = FastMCP(name="Pokedex-lite")

STARTERS = {
  "1": "Bulbasaur",
  "4": "Charmander",
  "7": "Squirtle"
}

@app.resource("poke://starters")
async def list_starters(request) -> dict:
  """List all starter Pokémon. available in this demo"""
  return {
    "starters": [
      {"pid": pid, "name": name.capitalize(), "url": f"poke://pokemon/{pid}"}
      for pid, name in STARTERS.items()
    ],
    "total": len(STARTERS)
  }
