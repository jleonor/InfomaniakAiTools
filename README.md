# InfomaniakAiTools

A small demo/test harness for Infomaniak's **AI Tools** product - a managed, OpenAI-compatible inference API. It exists to evaluate Infomaniak as a possible alternative to the Modal.com GPU services that power VidSearch (a video transcription/search product): Whisper transcription, pyannote speaker diarization, and BAAI/bge-m3 embedding, each currently its own Modal app. This project exercises Infomaniak's chat, embedding, and transcription endpoints against real inputs and records what actually works.

## Purpose & Objective

Given VidSearch's three Modal-hosted models, this project:

1. Wraps Infomaniak's AI Tools OpenAI-compatible API - chat completions, text embeddings, and audio transcription - in a small reusable client
2. Exercises each endpoint against real test data (a local audio file, a short text, a prompt) to confirm it works end to end and to pin down request/response details that Infomaniak's public docs leave incomplete or mark deprecated
3. Surfaces where Infomaniak's managed catalog diverges from VidSearch's actual models - it has no diarization offering at all, and no bge-m3 (see [Known limitations](#known-limitations))

## Requirements

- Python 3.12+ (only dependencies: `requests`, `python-dotenv`)
- An Infomaniak account with an **AI Tools** product activated under Cloud Computing (a valid credit card is required to activate it, though the first 1M credits are free)

## Set up

### 1. Install dependencies

```powershell
pip install -r requirements.txt
```

### 2. Create an AI Tools product and API token

In the [Infomaniak Manager](https://manager.infomaniak.com):

1. **Cloud Computing -> AI Tools** - activate the product if you haven't already (this is also where the free credits apply).
2. Open the product and note its numeric **Product ID**.
3. Under the developer/API token section, create a token scoped to **ai-tools**. Copy it immediately - it's shown once.

### 3. Configure environment variables

```powershell
cp .env.example .env
```

Fill in the three values from step 2:

```env
INFOMANIAK_API_TOKEN=your-api-token
INFOMANIAK_PRODUCT_ID=your-numeric-product-id
INFOMANIAK_BASE_URL=https://api.infomaniak.com
```

`.env` is gitignored - your real values never get committed.

### 4. Drop in test fixtures

```
data/sample_prompt.txt    a prompt for the chat demo
data/sample_text.txt      a short text for the embedding demo
data/sample_audio.mp3     an audio file for the transcription demo
```

`data/` is gitignored except `.gitkeep`, since these are local test fixtures, not project content.

## Project structure

```
core/               reusable library - nothing here talks to the command line
  client.py           base URL, auth headers, v1 vs v2 route helpers
  llm.py               chat() -> POST /2/.../openai/v1/chat/completions
  embeddings.py        embed() -> POST /2/.../openai/v1/embeddings
  transcription.py     submit()/poll_result()/transcribe() - Whisper is async:
                        submitting returns a batch_id, which you then poll

demo/               one script per endpoint, each reads its input from data/
  test_llm.py          reads data/sample_prompt.txt
  test_embedding.py    reads data/sample_text.txt
  test_transcription.py  reads data/sample_audio.mp3

data/
  sample_prompt.txt   tracked - short default prompt, edit freely
  sample_text.txt     tracked - short default text, edit freely
  sample_audio.mp3    (gitignored) drop in your own test audio
```

## Examples

### Chat completion

```powershell
python demo/test_llm.py
```
```
OpenAI's Whisper model is a robust multilingual speech-to-text system that transcribes and
translates audio from over 90 languages into English with high accuracy. When processing
multilingual conference audio, you must be cautious of language switching within the model's
context window, as it may default to a single language or produce inconsistent transcription
quality if the audio abruptly switches between languages without clear segmentation.
```

### Embedding

```powershell
python demo/test_embedding.py
```
```
model: Qwen/Qwen3-Embedding-8B-ai-service
dimensions: 4096
usage: {'prompt_tokens': 44, 'total_tokens': 44}
```

### Transcription

```powershell
python demo/test_transcription.py
```
```
{'status': 'success', 'url': 'https://api.infomaniak.com/1/ai/<product_id>/results/<batch_id>/download',
 'file_name': 'transcription_<batch_id>.txt', 'file_size': 1186,
 'data': "One of the objectives of the trade dialogues is to facilitate the conversation with
the stakeholders themselves. Consumers must be heard in the trade debate, especially in this
very critical moment where trade tensions are rising. ..."}
```

## Known limitations

- **No diarization offering at all.** Infomaniak's AI Tools catalog has no pyannote-equivalent model - LLM, embedding, speech-to-text (Whisper), and image generation only. Reproducing VidSearch's diarization step would mean self-hosting pyannote on an Infomaniak Public Cloud GPU instance (OpenStack-based, billed hourly), the same shape as the Modal app it replaces, not a managed API call.
- **No bge-m3.** The closest managed embedding models are `bge_multilingual_gemma2`, `mini_lm_l12_v2` (free), and `Qwen/Qwen3-Embedding-8B` - a different, newer, much larger model than VidSearch's bge-m3. `embed()` defaults to Qwen3-Embedding-8B for this demo, but its vectors are **not** compatible with VidSearch's existing bge-m3 embeddings.
- **Embedding model slugs aren't documented.** The developer docs show `bge_multilingual_gemma2` as the example, but the actual accepted values (`bge_multilingual_gemma2`, `mini_lm_l12_v2`, `Qwen/Qwen3-Embedding-8B`) were only discoverable by sending an invalid model name and reading the API's own 400 validation error.
- **Transcription's polling response shape is undocumented.** Infomaniak's docs cover the submit request/response (`POST .../audio/transcriptions` -> `{"batch_id": ...}`) but not what `GET /1/ai/{id}/results/{batch_id}` returns while pending vs. done. `poll_result()`'s status checks (`"success"`, `"failed"`, etc.) were pinned down by calling the live endpoint, not from the docs.
- **Chat and embeddings use the v2 routes** (`/2/ai/{id}/openai/v1/...`); the docs' example payloads are only shown on the older, explicitly deprecated v1 routes (`/1/ai/{id}/openai/...`). Transcription has no v2 route yet, so it stays on v1.
- **No retry or rate-limit handling.** Each `core/` call does a single request and `raise_for_status()`s on failure - fine for this demo, not production-ready.
