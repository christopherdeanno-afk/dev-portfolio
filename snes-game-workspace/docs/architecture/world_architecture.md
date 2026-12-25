# World Architecture

The world supports approximately 25 major regions with associated towns and major dungeons arranged over an overworld of roughly A Link to the Past practical traversal scale. The overworld is generated at new-game creation from deterministic versioned streams and then becomes persistent world identity.

World runtime owns coordinates, chunks, tiles/terrain, region boundaries, landmarks, roads/paths, transitions, portals, environment, discovery/minimap state, and optional later systems such as weather/day-night. Generation owns creation rules; world runtime owns instantiated state.
