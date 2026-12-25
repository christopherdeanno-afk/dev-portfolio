# Extension Architecture

The scaffold deliberately reserves expansion owners for unforeseen gameplay, world, dungeon, NPC, narrative, item, presentation, online, economy, liveops, modding, platform, DLC, cooperative/multiplayer, services, and experimental capabilities.

Reserved folders are not promises to implement those features. They are architectural pressure valves. A new feature still routes to the most appropriate existing owner first; `extensions/` is used when no existing semantic owner reasonably fits and topology change is genuinely necessary.
