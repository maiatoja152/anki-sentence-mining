import argparse
import re
from bs4 import BeautifulSoup

from languages import french
import anki_connect
from config import config


module_by_language = {
    "fr": french,
}


def get_args() -> argparse.Namespace:
    """Get the command-line arguments as an argparse Namespace"""
    parser = argparse.ArgumentParser(
        description="Automate creating Anki notes for sentence mining",
    )
    parser.add_argument(
        "language",
        choices=module_by_language.keys(),
        help="A two-letter ISO 639 language code specifying the language of "
        "the sentence",
    )
    parser.add_argument(
        "sentence",
        help="The sentence containing the unknown word",
    )
    parser.add_argument(
        "word",
        help="The unknown word",
    )
    parser.add_argument(
        "-t", "--nested-tag",
        help="Extra nested tag to add to the note indicating the source. "
        "For example: -t My-Book could result in the tag "
        "French::Sentence-Mining::My-Book",
    )
    return parser.parse_args()


def get_word_info(language: str, word: str) -> dict:
    """Get information about a word from a specific language"""
    language_module = module_by_language[language]
    return language_module.get_info_from_word(word)


def get_definition_as_html(definition: dict) -> str:
    html = '<div class="word-def">'
    html += f'<span class="word-def-word">{definition["word"]}</span>'
    if "type" in definition:
        html += f'<span class="word-def-type">({definition["type"]})</span>'
    if "ipa" in definition:
        html += f'<span class="word-def-ipa">/{definition["ipa"]}/</span>'
    if "gender" in definition:
        html += f'<span class="word-def-gender">{definition["gender"]}</span>'
    html += '<ol class="word-def-meanings">'
    for meaning in definition["meanings"]:
        html += f"<li>{meaning}</li>"
    html += "</ol>"
    html += "</div>"
    # prettify for proper indentation and line breaks
    return BeautifulSoup(html, "lxml").prettify()


def store_media_from_url(filename: str, source_url) -> str:
    """Store media in Anki from a URL and return the name of the saved file"""
    handle = anki_connect.call(
        "media.store",
        filename=filename,
        source={
            "url": source_url,
        },
    )
    result = anki_connect.wait_for_operation(handle)
    if result["status"] == "skipped":
        return filename
    else:
        return result["filename"]


def underline_word_in_sentence(sentence: str, word: str) -> str:
    """Return a sentence with a word underlined using <u></u>"""
    i = sentence.index(word)
    return f"{sentence[:i]}<u>{word}</u>{sentence[i + len(word):]}"


def get_note_fields(sentence: str, word_info: dict) -> dict:
    """Create the Anki note fields"""
    word = word_info["definitions"][0]["word"]
    html_definitions = []
    for definition in word_info["definitions"]:
        html_definitions.append(get_definition_as_html(definition))
    html_images = []
    for i, image in enumerate(word_info.get("images", [])):
        # Use ? to make the quantifier non-greedy
        file_extension = image["src"][image["src"].rindex("."):]
        filename = f"fr-{word}-{i}{file_extension}"
        filename = store_media_from_url(filename, image["src"])
        html_images.append(f'<img src="{filename}" alt="{image["alt"]}">')
    html_links = []
    for link in word_info.get("links", []):
        html_links.append(f'<a href="{link["url"]}">{link["label"]}</a>')
    return {
        "Front": underline_word_in_sentence(sentence, word),
        "Back": "\n".join(
            html_definitions
            + ['<div class="gallery">']
            + html_images
            + ['</div>']
        ),
        "Links": "\n".join(html_links),
    }


def create_note(
    language: str,
    sentence: str,
    word_info: dict,
    nested_tag: str | None=None,
) -> int:
    """Create an Anki note for sentence mining and return its note ID"""
    language_name_by_code = {
        "fr": "French",
    }
    language_name = language_name_by_code[language]
    tag = config["tag"].format(language=language_name)
    if nested_tag:
        tag += f"::{nested_tag}"
    return anki_connect.call(
        "notes.create",
        noteType={ "name": config["note_type"]},
        deck={ "name": config["deck"].format(language=language_name) },
        fields=get_note_fields(sentence, word_info),
        tags=(tag,),
    )["noteId"]
            


def main() -> None:
    args: argparse.Namespace = get_args()
    note_id: int = create_note(
        args.language,
        args.sentence,
        get_word_info(args.language, args.word),
        args.nested_tag,
    )
    print(f"Note created (nid: {note_id})")
    if config["open_note_in_browser"]:
        anki_connect.call("browser.open", query=f"nid:{note_id}")


if __name__ == "__main__":
    main()
