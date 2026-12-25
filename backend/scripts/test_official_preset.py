import sys
sys.path.insert(0, ".")
import json
from app.core.state import state
from app.core.teams_data import ALL_TEAMS

def test():
    state.initialize_baseline(50)
    print("Is initialized:", state.is_initialized)
    print("Drawn teams count:", len(state.live_drawn_teams))
    print("Allocated matches count:", len(state.live_allocated_matches))
    
    live_state = state.get_live_state_dict()
    print("\nReal Madrid fixtures:")
    print(json.dumps(live_state["team_fixtures"]["Real Madrid"], indent=2))
    
    print("\nMan City fixtures:")
    print(json.dumps(live_state["team_fixtures"]["Man City"], indent=2))
    
    print("\nBarcelona fixtures:")
    print(json.dumps(live_state["team_fixtures"]["Barcelona"], indent=2))
    
    print("\nGalatasaray fixtures:")
    print(json.dumps(live_state["team_fixtures"]["Galatasaray"], indent=2))

if __name__ == "__main__":
    test()
