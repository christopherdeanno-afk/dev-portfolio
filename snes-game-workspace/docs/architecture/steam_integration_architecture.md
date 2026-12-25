# Steam Integration Architecture

Steam is a platform adapter, not the game's internal architecture. Planned integrations include achievements/stats, Steam Cloud/remote storage, Steam Input, Steam Deck compatibility, rich presence/overlay where appropriate, Inventory Service, trading/Community Market where appropriate, developer item store/purchase flows, and build/depot release tooling.

Internal item/save/input/achievement models must not be shaped so tightly around Steam that another platform or offline mock cannot implement the same project interfaces.
