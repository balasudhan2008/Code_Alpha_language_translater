"""Task 1: Language Translation Tool (Flask backend)."""
import os
import requests
from flask import Flask, Response, jsonify, render_template, request

app = Flask(__name__)


@app.after_request
def allow_local_speech_origin(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    return response

LANGUAGES = {
    "en": "English", "ta": "Tamil", "hi": "Hindi", "te": "Telugu",
    "ml": "Malayalam", "kn": "Kannada", "bn": "Bengali", "mr": "Marathi",
    "fr": "French", "es": "Spanish", "de": "German", "it": "Italian",
    "pt": "Portuguese", "ru": "Russian", "ar": "Arabic", "ja": "Japanese",
    "ko": "Korean", "zh-CN": "Chinese (Simplified)",
}


def microsoft(text, source, target):
    fix = {"zh-CN": "zh-Hans"}
    params = {"api-version": "3.0", "to": fix.get(target, target)}
    if source != "auto":
        params["from"] = fix.get(source, source)
    headers = {"Ocp-Apim-Subscription-Key": os.environ["MS_TRANSLATOR_KEY"]}
    if os.getenv("MS_TRANSLATOR_REGION"):
        headers["Ocp-Apim-Subscription-Region"] = os.environ["MS_TRANSLATOR_REGION"]
    r = requests.post("https://api.cognitive.microsofttranslator.com/translate",
                      params=params, headers=headers, json=[{"Text": text}], timeout=15)
    r.raise_for_status()
    return r.json()[0]["translations"][0]["text"]


def google(text, source, target):
    body = {"q": text, "target": target, "format": "text"}
    if source != "auto":
        body["source"] = source
    r = requests.post("https://translation.googleapis.com/language/translate/v2",
                      headers={"X-goog-api-key": os.environ["GOOGLE_API_KEY"]},
                      json=body, timeout=15)
    r.raise_for_status()
    return r.json()["data"]["translations"][0]["translatedText"]


def mymemory(text, source, target):
    """Free service that needs no key, for demos. Limit: 500 bytes per request."""
    if len(text.encode("utf-8")) > 500:
        raise ValueError("The free service accepts short text only. Shorten it or add an API key.")
    pair = f"{'Autodetect' if source == 'auto' else source}|{target}"
    r = requests.get("https://api.mymemory.translated.net/get",
                     params={"q": text, "langpair": pair}, timeout=15)
    r.raise_for_status()
    data = r.json()
    if int(data.get("responseStatus", 0)) != 200:
        raise ValueError(data.get("responseDetails") or "Translation failed.")
    return data["responseData"]["translatedText"]


def provider():
    if os.getenv("MS_TRANSLATOR_KEY"):
        return "Microsoft Translator", microsoft
    if os.getenv("GOOGLE_API_KEY"):
        return "Google Cloud Translation", google
    return "MyMemory (free demo)", mymemory


@app.get("/")
def home():
    return render_template("index.html", languages=LANGUAGES, provider=provider()[0])

@app.get("/speak")
def speak():
    text = str(request.args.get("text", "")).strip()
    language = str(request.args.get("lang", "en")).strip().split("-")[0]
    if not text:
        return jsonify(error="Enter text to speak."), 400

    try:
        response = requests.get(
            "https://translate.google.com/translate_tts",
            params={"ie": "UTF-8", "tl": language, "client": "tw-ob", "ttsspeed": "1", "q": text[:200]},
            timeout=15,
        )
        response.raise_for_status()
        content_type = response.headers.get("Content-Type", "audio/mpeg")
        return Response(response.content, mimetype=content_type)
    except requests.RequestException:
        return jsonify(error="Could not generate target-language speech."), 502

@app.post("/translate")
def translate():
    data = request.get_json(silent=True) or {}
    text = str(data.get("text", "")).strip()
    source, target = data.get("source", "auto"), data.get("target")
    if not text:
        return jsonify(error="Enter some text to translate."), 400
    if len(text) > 5000:
        return jsonify(error="Keep the text under 5000 characters."), 400
    if target not in LANGUAGES or (source != "auto" and source not in LANGUAGES):
        return jsonify(error="Choose languages from the list."), 400
    if source == target:
        return jsonify(translation=text)
    try:
        return jsonify(translation=provider()[1](text, source, target))
    except ValueError as e:
        return jsonify(error=str(e)), 502
    except (requests.RequestException, KeyError, IndexError):
        return jsonify(error="Could not reach the translation service. Check your internet and API key."), 502


if __name__ == "__main__":
    app.run()
