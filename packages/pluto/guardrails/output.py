from packages.pluto.tools.youtube import url_autorisee


def valider_urls(
    urls: list[str], urls_autorisees: list[str] | None = None
) -> bool:
    for url in urls:
        if not url_autorisee(url):
            return False
        if urls_autorisees is not None and url not in urls_autorisees:
            return False
    return True


def filtrer_urls(
    urls: list[str], urls_autorisees: list[str] | None = None
) -> list[str]:
    return [
        url
        for url in urls
        if url_autorisee(url)
        and (urls_autorisees is None or url in urls_autorisees)
    ]