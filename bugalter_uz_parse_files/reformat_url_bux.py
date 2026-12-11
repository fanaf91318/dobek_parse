from urllib.parse import urlparse, parse_qs

def convert_bux_url(url: str, number=1) -> str:
    """
    Eski buxgalter.uz URLni yangi formatga o'tkazadi.
    Misol:
    https://buxgalter.uz/ru/question/group/321
    -> https://buxgalter.uz/question/group/321?page=1&limit=400
    """
    parsed = urlparse(url)
    path_parts = parsed.path.split("/")

    # ID har doim oxirgi bo‘ladi
    group_id = path_parts[-1]
    if number is None:
        number = 1
    # Yangi URL yaratamiz
    new_url = f"https://buxgalter.uz/question/group/{group_id}?page=1&limit={number*15}"
    return new_url