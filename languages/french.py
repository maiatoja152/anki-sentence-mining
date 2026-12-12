import requests
from bs4 import BeautifulSoup
from bs4.element import Tag
import re
import logging


logger = logging.getLogger(__name__)


def ledictionnaire_get_word_and_type(container: Tag) -> dict:
    """Get the word and word type of a word on Le Dictionnaire"""
    word_span = container.span
    assert word_span is not None
    match: re.Match | None = re.search(
        r"<b>(?P<word>.+)</b> \((?P<type>.+)\)",
        str(word_span).lower()
    )
    if match:
        return match.groupdict()
    else:
        raise RuntimeError("Couldn't find the word and word type")


def ledictionnaire_get_ipa_and_gender(container: Tag) -> dict:
    """Get the IPA and gender of a word on Le Dictionnaire"""
    ipa_and_gender_container = container.find(class_="motboxinfo")
    result = {}
    if ipa_and_gender_container is not None:
        ipa_gender_string = str(ipa_and_gender_container)
        ipa_match = re.search(r"\[(.*)\]", ipa_gender_string)
        if ipa_match:
            result["ipa"] = ipa_match.group(1)
        gender_match = re.search(r"(masculin|féminin)", ipa_gender_string.lower())
        if gender_match:
            result["gender"] = gender_match.group()
    return result


def ledictionnaire_get_meanings(container: Tag) -> dict:
    """Get the meanings of a word on Le Dictionnaire"""
    meaning_list = container.find("ul")
    assert meaning_list is not None
    meanings = []
    for element in meaning_list.find_all("li"):
        meanings.append(element.string)
    assert len(meanings) > 0
    return { "meanings": meanings }


def ledictionnaire_get_definitions(soup: Tag) -> list[dict]:
    """Get definition data for a word on Le Dictionnaire"""
    definition_containers = []
    for container in soup.find_all(class_="defbox"):
        # Exclude little definition boxes at the bottom of some pages
        if "defbox-web" not in container["class"]:
            definition_containers.append(container)
    definitions = []
    for container in definition_containers:
        try:
            definitions.append (
                ledictionnaire_get_word_and_type(container)
                | ledictionnaire_get_ipa_and_gender(container)
                | ledictionnaire_get_meanings(container)
            )
        except Exception:
            logger.exception(
                f"Error while parsing the definition:\n{container.prettify()}"
            )
            raise
    return definitions


def ledictionnaire_get_images(soup: Tag) -> list[dict[str, str]]:
    """
    Get the gallery images on Le Dictionnaire.
    Returns a list of dicts containing a src and alt for each image.
    """
    imgs = (
        soup.find_all(class_="imggal-large")
        + soup.find_all(class_="imggal-small")
    )
    return [{"src": str(i["src"]), "alt": str(i["alt"])} for i in imgs]


def scrape_ledictionnaire(url: str) -> dict:
    """Scrape Le Dictionnaire for information about a word"""
    response = requests.get(url)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "lxml")
    return {
        "definitions": ledictionnaire_get_definitions(soup),
        "images": ledictionnaire_get_images(soup),
    }


def get_info_from_word(word: str) -> dict:
    ledictionnaire_url = f"https://www.le-dictionnaire.com/definition/{word}"
    info = scrape_ledictionnaire(ledictionnaire_url)
    info["links"] = [
        { "url": ledictionnaire_url, "label": "Le Dictionnaire" }
    ]
    return info
