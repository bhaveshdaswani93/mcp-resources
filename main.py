from fastmcp import FastMCP
from fastmcp.exceptions import ResourceError
from fastmcp.resources import TextResource
import httpx
import json

app = FastMCP(name="Pokedex-lite")

STARTERS = {
  "1": "Bulbasaur",
  "4": "Charmander",
  "7": "Squirtle"
}

# Static resource for starters list
starters_data = {
  "starters": [
    {"pid": pid, "name": name.capitalize(), "url": f"poke://pokemon/{pid}"}
    for pid, name in STARTERS.items()
  ],
  "total": len(STARTERS)
}

starters_resource = TextResource(
  uri="poke://starters",
  name="Starter Pokémon",
  text=json.dumps(starters_data, indent=2),
  description="List all starter Pokémon available in this demo",
  mime_type="application/json"
)
app.add_resource(starters_resource)

@app.resource("poke://pokemon/{pokemon_id_or_name}")
async def get_pokemon(pokemon_id_or_name: str) -> dict:
  """
  Get details about a specific Pokémon by its ID or name.

  Example:
    - poke://pokemon/1
    - poke://pokemon/Bulbasaur
  """

  async with httpx.AsyncClient(timeout=10.0) as client:
    try: 
      response = await client.get(f"https://pokeapi.co/api/v2/pokemon/{pokemon_id_or_name.lower()}")

      if response.status_code == 404:
        raise ResourceError(f"Pokémon '{pokemon_id_or_name}' not found.")
      elif response.status_code != 200:
        raise ResourceError(f"Failed to fetch data for Pokémon '{pokemon_id_or_name}'.")


      data = response.json()
      return {
        "id": data["id"],
        "name": data["name"].capitalize(),
        "height": data["height"] / 10.0,  # Convert decimeters to meters
        "weight": data["weight"] / 10.0,  # Convert hectograms to kilograms
        "types": [t["type"]["name"] for t in data["types"]],
        "abilities": [a["ability"]["name"] for a in data["abilities"]],
        "base_stats": {
          stat["stat"]["name"]: stat["base_stat"] for stat in data["stats"]
        },
        "sprite_url": data["sprites"]["front_default"],
        "api_url": f"https://pokeapi.co/api/v2/pokemon/{data['id']}/"
      }
    except httpx.RequestError as e:
      raise ResourceError(f"An error occurred while fetching data for Pokémon '{pokemon_id_or_name}': {str(e)}")
    except (KeyError, ValueError) as e:
      raise ResourceError(f"An unexpected error occurred: {str(e)}")
    
@app.resource("poke://type/{type_name}")
async def get_pokemon_by_type(type_name: str) -> dict:
  """
  Get a list of Pokémon by their type.

  Example:
    - poke://type/fire
    - poke://type/water
  """
  async with httpx.AsyncClient(timeout=10.0) as client:
    try:
      response = await client.get(f"https://pokeapi.co/api/v2/type/{type_name.lower()}")

      if response.status_code == 404:
        raise ResourceError(f"Type '{type_name}' not found.")
      elif response.status_code != 200:
        raise ResourceError(f"Failed to fetch data for type '{type_name}'.")
      
      data = response.json()

      pokemon_list = data["pokemon"][:10]  # Limit to first 10 Pokémon of this type for brevity

      return {
        "type": data["name"],
        "type_id": data["id"],
        "pokemon": [
          {
            "name": p["pokemon"]["name"].capitalize(),
            "url": f"poke://pokemon/{p['pokemon']['name']}"
          }
          for p in pokemon_list
        ],
        "pokemon_count": len(data["pokemon"]),
        "showing": len(pokemon_list)
      }

    except httpx.RequestError as e:
      raise ResourceError(f"An error occurred while fetching data for type '{type_name}': {str(e)}")
    except (KeyError, ValueError) as e:
      raise ResourceError(f"An unexpected error occurred: {str(e)}")
    
if __name__ == "__main__":
  """Run the MCP server."""
  print("🔥 Starting Mini Pokédex Lite MCP Server (Async)...")
  print("📡 Server running on stdio - connect with your MCP client!")
  print("🎯 Try these resources:")
  print("   • poke://starters")
  print("   • poke://pokemon/1")
  print("   • poke://pokemon/pikachu")
  print("   • poke://types/fire")
  app.run(transport='http')