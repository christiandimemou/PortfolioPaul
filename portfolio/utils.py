def split_list(text):
    """Transforme un champ texte saisi dans l'admin en liste.

    Accepte un élément par ligne ou, sur une seule ligne, des éléments
    séparés par des virgules.
    """
    if not text:
        return []

    items = [
        line.strip().lstrip("•-–").strip()
        for line in text.splitlines()
        if line.strip()
    ]

    if len(items) == 1 and "," in items[0]:
        items = [part.strip() for part in items[0].split(",") if part.strip()]

    return items
