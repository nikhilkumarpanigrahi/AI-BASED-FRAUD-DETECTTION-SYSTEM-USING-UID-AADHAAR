# 🚀 Quick Start - Production Server

## Windows (Recommended for your system)

```bash
# 1. Install waitress
pip install waitress

# 2. Start production server
python start_production_windows.py
```

**That's it!** The server will run at `http://127.0.0.1:5000`

---

## Linux/Mac

```bash
# 1. Install gunicorn
pip install gunicorn

# 2. Start production server
python start_production_server.py
```

---

## Direct Gunicorn (Linux)

```bash
gunicorn wsgi:app --bind 0.0.0.0:5000 --workers 4 --timeout 120
```

---

## Quick Comparison

| Mode | Command | Use Case |
|------|---------|----------|
| Development | `python app.py` | Testing with auto-reload |
| Production (Windows) | `python start_production_windows.py` | Windows deployment |
| Production (Linux) | `python start_production_server.py` | Linux deployment |
| Production (Direct) | `gunicorn wsgi:app --bind 0.0.0.0:5000` | Advanced configuration |

---

## Configuration

### Environment Variables (Optional)

```bash
# For Windows (Waitress)
export HOST=0.0.0.0
export PORT=8080
export THREADS=8

# For Linux (Gunicorn)
export BIND_ADDRESS=0.0.0.0:8080
export WORKERS=4
export TIMEOUT=120
export LOG_LEVEL=info
```

---

## What's the Difference?

### Development (`python app.py`)
- ✅ Auto-reload on code changes
- ✅ Debug mode enabled
- ✅ Single-threaded
- ⚠️ Not secure for production
- ⚠️ Slower for multiple users

### Production (Gunicorn/Waitress)
- ✅ Multiple worker processes/threads
- ✅ Better performance
- ✅ More secure
- ✅ Suitable for real users
- ⚠️ No auto-reload (requires restart)

---

## Performance Tips

1. **Workers/Threads**: Use 2-4x CPU cores
2. **Memory**: At least 4GB RAM recommended
3. **Timeout**: 120 seconds for heavy processing
4. **GPU**: Use if available for faster OCR

---

**That's all you need to know!** See `DEPLOYMENT_GUIDE.md` for advanced options.

