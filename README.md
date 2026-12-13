# SnapBudget OCR

SnapBudget turns receipt photos, voice notes and typed purchases into categorized expenses. Its Flutter app pairs with a FastAPI backend that offers two receipt workflows. One classifies purchases locally on the server. The other uses Gemini to help structure OCR text.

## How a receipt becomes an expense

1. **Read the receipt.** OpenCV prepares the image for PaddleOCR, which extracts the printed text.
2. **Identify the purchases.** The local parser pairs item names with prices and detects the vendor.
3. **Assign categories.** A product dictionary handles familiar items. For unfamiliar names, the classifier embeds phrases with MiniLM and compares them with category vectors using cosine similarity. Scores below 0.45 fall back to `other`.
4. **Return itemized data.** The local route returns the vendor, categorized items and subtotal. It currently assumes one unit per parsed line and leaves tax unset.

For example, a receipt can contain both groceries and household supplies. Classifying each line lets the app keep those expenses separate even when they come from the same shop.

## API guide

| Method and path | Input | Purpose |
| --- | --- | --- |
| `GET /` | None | Check that the backend is running |
| `POST /scan-receipt` | Image in multipart field `file` | Parse and categorize items locally on the backend |
| `POST /process_receipt` | Image in multipart field `file` | Structure extracted text with Gemini assistance |
| `POST /voice-expense` | Recording in multipart field `audio` | Transcribe speech with faster-whisper and parse purchases |
| `POST /manual-expense` | JSON matching `ManualExpense` | Process a typed expense |

Local classification still requires access to the backend. Models may need an initial download. Receipt and voice processing pass uploads in memory. Use synthetic examples because the Gemini route can send extracted text to an external service and diagnostic logs may include item names.

## Run locally

### Python backend

From the repository root, create and activate a virtual environment.

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`.

```bash
python -m pip install -r requirements-demo.txt
python -m pip check
python -m uvicorn main:app --reload
```

For Gemini processing, set `GEMINI_API_KEY` in the local environment before starting the server. Keep credentials out of version control. The [demo dependency list](backend/requirements-demo.txt) targets Python 3.11 and still needs a full model startup check on your platform. The original environment freeze remains available in `requirements.txt`.

### Test the receipt parser without a model download

From `backend/`, run `python -m unittest -v test_receipt_parser`. A sample containing Coffee 25.00, Bread 30.00 and Total 55.00 should yield two items. The total should never be counted as a third purchase.

```mermaid
flowchart TD
    A[Receipt image] --> B[OpenCV and PaddleOCR]
    B --> C[Local item parser]
    C --> D[Dictionary and MiniLM]
    B --> E[Gemini processing]
    F[Voice recording] --> G[Whisper and expense parser]
    H[Typed purchase] --> I[Manual entry service]
    D --> J[FastAPI responses]
    E --> J
    G --> J
    I --> J
```

Open [interactive API docs](http://127.0.0.1:8000/docs) to inspect request schemas or try a sample receipt from a second terminal.

```bash
curl http://127.0.0.1:8000/
curl -F "file=@sample-receipt.jpg" http://127.0.0.1:8000/scan-receipt
```

### Flutter app

Use a Flutter SDK with Dart compatible with `^3.9.2`. From the repository root, review the Firebase configuration and backend address for your device, then run:

```bash
cd SmartBudgetOCR
flutter pub get
flutter run
```

## Explore the code

| Component | Entry point |
| --- | --- |
| Flutter app and Riverpod initialization | [main.dart](SmartBudgetOCR/lib/main.dart) |
| API routes and response models | [main.py](backend/main.py) |
| Image preprocessing and OCR | [ocr_pipeline.py](backend/ocr_pipeline.py) |
| Local classification | [categorizer.py](backend/offline/categorizer.py) |
| Gemini processing | [gemini_service.py](backend/gemini_service.py) |
| Speech transcription | [voice_input_service.py](backend/voice_input_service.py) |

## Team

Built by **FullStack-Roasters** for the VICSTA Hackathon Grand Finale at VIT College, Kondhwa Campus, 5–6 March.

- Umesh Shinde
- Sanskruti Sathe
- Ritika Rambhad
- Rehan Khan
