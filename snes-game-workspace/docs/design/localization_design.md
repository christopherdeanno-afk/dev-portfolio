# Localization Design

Player-facing text uses stable string/content identifiers, locale-aware formatting/plurals, font fallback, and pseudo-localization tests. Procedural naming/dialogue composition must remain localizable; generators should compose structured localized units rather than concatenate English-specific fragments blindly.
