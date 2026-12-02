# Happenly — Python Flask MVP

## Run on Mac / Windows
1. Install Python 3 if needed.
2. Open this folder in VS Code.
3. Open Terminal and run:

```bash
python3 -m pip install -r requirements.txt
python3 app.py
```

On Windows, if `python3` doesn't work, use `python`.

4. Open the address shown in Terminal, normally `http://127.0.0.1:5000`.

## Working MVP features
- Premium responsive landing page
- Discover/search/filter plans
- Join/leave a plan
- Create and publish a plan
- Add Someday items
- Complete Someday items
- Completed items automatically enter Happenly Journal
- SQLite database stores the data locally

This version is intentionally simple for classroom MVP testing. It does not fake authentication or social features that are not implemented.
