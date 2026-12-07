# anki-sentence-mining
A Python script that script uses [Anki-Connect](https://github.com/FooSoft/anki-connect) to automate creating [Anki](https://apps.ankiweb.net/) notes for [sentence mining](https://refold.la/roadmap/library/sentence-mining). The script scrapes online sites for word meanings, IPA, gender, images, etc. and includes everything in the Anki note as properly formatted HTML.
## Usage
<code>uv run <i>language</i> <i>sentence</i> <i>word</i></code>
### Arguments
- **language**: A two-letter ISO 639 language [code](https://en.wikipedia.org/wiki/List_of_ISO_639_language_codes) specifying the language of the sentence. Must be one of the [supported languages](#supported-languages).
- **sentence**: The sentence containing the unknown word
- **word**: The unknown word
### Options
- `-t`, `--nested-tag`: Extra nested tag to add to the note indicating the source. For example, `-t My-Book` could result in the tag **French::Sentence-Mining::My-Book**.
### Examples
- `uv run fr "Apprendre une langue c'est bon!" langue`
- `uv run fr "Pour ceux qui viendront après." après -t Clair-Obscur`
## Supported Languages
- French (fr)
- _Portuguese coming soon_
