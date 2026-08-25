def normalize_ingredient(name: str) -> str:
    return name.strip().replace(" ", "")


def match_recipes(owned_ingredients: list[str], recipes: list[dict]) -> list[dict]:
    owned = {normalize_ingredient(item) for item in owned_ingredients if item.strip()}
    if not owned:
        return []

    results = []
    for recipe in recipes:
        required = [normalize_ingredient(item) for item in recipe["ingredients"]]
        matched = [item for item in required if item in owned]
        missing = [item for item in recipe["ingredients"] if normalize_ingredient(item) not in owned]
        match_ratio = len(matched) / len(required) if required else 0

        results.append(
            {
                **recipe,
                "match_ratio": match_ratio,
                "matched_ingredients": matched,
                "missing_ingredients": missing,
            }
        )

    results.sort(key=lambda item: (-item["match_ratio"], item["time_min"], item["name"]))
    return results
