# anki-sentence-mining
A Python script that script uses [Anki-Connect](https://github.com/FooSoft/anki-connect) to automate creating [Anki](https://apps.ankiweb.net/) notes for [sentence mining](https://refold.la/roadmap/library/sentence-mining). The script scrapes online sites for word meanings, IPA, gender, images, etc. and includes everything in the Anki note as properly formatted HTML.
## Dependencies
- **Astral uv**: This project uses [uv](https://docs.astral.sh/uv/) for project and Python package management.
- **Anki-Connect**: The script requires that an Anki-Connect API server is running. By default, it will send requests to `localhost` on port `8765` which is the default port used by Anki-Connect, but this can be [configured](#configuration). [Install](https://ankiweb.net/shared/info/2055492159) Anki-Connect as an Anki add-on on the local machine and the server will run while Anki is running.
## Usage
<code>uv run <i>language</i> <i>sentence</i> <i>word</i></code>
### Arguments
- **language**: A two-letter ISO 639 language [code](https://en.wikipedia.org/wiki/List_of_ISO_639_language_codes) specifying the language of the sentence. Must be one of the [supported languages](#supported-languages).
- **sentence**: The sentence containing the unknown word
- **word**: The unknown word
### Options
- `-t`, `--nested-tag`: Extra nested tag to add to the note indicating the source. For example, `-t My-Book` could result in a tag like **French::Sentence-Mining::My-Book** depending on your [configuration](#configuration).
### Examples
- `uv run anki_sentence_mining.py fr "Je ne connais pas ce mot" mot`
- `uv run anki_sentence_mining.py fr "Pour ceux qui viendront après." après -t Clair-Obscur`
## Supported Languages
- French (fr)
- _Portuguese coming soon_
## Configuration
You can provide your own values for the deck, Anki-Connect host/port, and more in the `config.yaml` file which is read when you run the script. Just change the default values.
## Reflection (for college assignment)
Clearly, I have used Git for version control while developing this project. The part I mainly found challenging was scraping data from Le Dictionnaire because, as I realized while working on it, every page does not follow the same format! However, Beautiful Soup (bs4) was great to work with as usual and I was able to overcome that. It was quite rewarding using the (new and improved) Anki-Connect API because it really lets you accomplish a lot with simple API calls. None of this would be possible without Anki-Connect. I have not learned much in this course but I learned a bunch while working on this project and it was very enjoyable!
