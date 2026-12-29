# Task 1: Language Translation Tool

## Task requirements and where they are met
| Requirement | Implementation |
|---|---|
| Create a user interface where the user can enter text and select source and target languages | `templates/index.html`, `static/style.css` |
| Use a translation API like Google Translate API or Microsoft Translator to process the input | `app.py`: `microsoft()` and `google()` |
| Send the text to the API and get the translated response | `static/script.js` calls `/translate`, which calls the API |
| Display the translated text clearly on the screen | Highlighted result box |
| Optional: copy button or text-to-speech | Both included (Copy and Listen) |

## Run
    pip install -r requirements.txt
    python app.py

Open http://127.0.0.1:5000

## API keys
Without a key, the app uses MyMemory, a free service for demos (500 bytes per request).
To meet the Google or Microsoft requirement in your submission, set a key before running.

Windows PowerShell:

    $env:MS_TRANSLATOR_KEY="your-key"
    $env:MS_TRANSLATOR_REGION="your-region"
    # or: $env:GOOGLE_API_KEY="your-key"

macOS / Linux: use `export NAME="your-key"`.

Keys stay on the server and are never sent to the browser.

## How it works
Browser -> Flask `/translate` -> translation API -> Flask -> browser

## Notes
- Listen depends on the voices installed on your device; some languages may be silent.
- Do not translate private information with the free service.
