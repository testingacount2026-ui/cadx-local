import os, traceback
from flask import Flask, request, jsonify, render_template, send_file
import cadquery as cq
import requests

app = Flask(__name__)
MODELS_DIR = os.path.join(os.path.dirname(__file__), "models")
os.makedirs(MODELS_DIR, exist_ok=True)

OLLAMA_URL   = "http://localhost:11434/api/generate"
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "qwen2.5-coder:14b")

SYSTEM_PROMPT = """You are an expert CadQuery engineer. Convert the user description into executable Python CadQuery code.
STRICT RULES:
1. Output ONLY valid Python code. No markdown fences, no explanations, no comments.
2. First line must be: import cadquery as cq
3. Also import math if needed.
4. Store the FINAL solid in a variable named exactly: result
5. For assemblies use cq.Assembly() and end with: result = assembly.toCompound()
6. Use mm units. Assume realistic dimensions if unspecified.
7. NEVER use show_object(), display(), or print().
8. Every parenthesis, bracket and quote must be properly closed.
9. Keep code concise — avoid unnecessary loops over 20 iterations.
"""

def generate_cadquery_code(prompt):
    payload = {
        "model": OLLAMA_MODEL,
        "prompt": f"{SYSTEM_PROMPT}\nUser: {prompt}\nCode:",
        "stream": False,
        "options": {
            "temperature":    0.05,
            "num_predict":    4096,
            "top_p":          0.9,
            "repeat_penalty": 1.1
        }
    }
    resp = requests.post(OLLAMA_URL, json=payload, timeout=600)
    resp.raise_for_status()
    raw = resp.json().get("response", "").strip()
    if "```" in raw:
        lines = raw.split("\n")
        raw = "\n".join(l for l in lines if not l.strip().startswith("```"))
    return raw.strip()

def execute_cadquery(code):
    namespace = {}
    exec(compile(code, "<string>", "exec"), namespace)
    result = namespace.get("result")
    if result is None:
        raise ValueError("Code did not produce a variable named 'result'.")

    filename  = f"model_{os.urandom(4).hex()}"
    stl_path  = os.path.join(MODELS_DIR, filename + ".stl")
    step_path = os.path.join(MODELS_DIR, filename + ".step")

    if isinstance(result, cq.Assembly):
        shape = result.toCompound()
        cq.exporters.export(shape, stl_path)
        cq.exporters.export(shape, step_path)
    elif hasattr(result, 'val'):
        cq.exporters.export(result, stl_path)
        cq.exporters.export(result, step_path)
        shape = result.val()
    else:
        cq.exporters.export(result, stl_path)
        cq.exporters.export(result, step_path)
        shape = result

    bb = shape.BoundingBox()
    return {
        "stl":  filename + ".stl",
        "step": filename + ".step",
        "properties": {
            "volume_mm3":       round(shape.Volume(), 4),
            "surface_area_mm2": round(shape.Area(),   4),
            "bbox_x_mm": round(bb.xmax - bb.xmin, 3),
            "bbox_y_mm": round(bb.ymax - bb.ymin, 3),
            "bbox_z_mm": round(bb.zmax - bb.zmin, 3),
        }
    }

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/generate", methods=["POST"])
def api_generate():
    data   = request.json or {}
    prompt = data.get("prompt", "").strip()
    if not prompt:
        return jsonify({"error": "Prompt is empty."}), 400
    try:
        code = generate_cadquery_code(prompt)
        print(f"\n── Generated Code ──\n{code}\n────────────────────")
        out  = execute_cadquery(code)
        return jsonify({"success": True, "code": code, **out})
    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"success": False, "error": str(e), "trace": traceback.format_exc()}), 500

@app.route("/api/run_code", methods=["POST"])
def api_run_code():
    data = request.json or {}
    code = data.get("code", "")
    if not code.strip():
        return jsonify({"error": "No code provided."}), 400
    try:
        out = execute_cadquery(code)
        return jsonify({"success": True, **out})
    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"success": False, "error": str(e), "trace": traceback.format_exc()}), 500

@app.route("/api/tweak", methods=["POST"])
def api_tweak():
    data   = request.json or {}
    code   = data.get("code",   "")
    change = data.get("change", "")
    prompt = f"Modify this CadQuery code:\n{code}\n\nChange requested: {change}\n\nReturn ONLY the modified Python code."
    try:
        new_code = generate_cadquery_code(prompt)
        print(f"\n── Tweaked Code ──\n{new_code}\n──────────────────")
        out = execute_cadquery(new_code)
        return jsonify({"success": True, "code": new_code, **out})
    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"success": False, "error": str(e), "trace": traceback.format_exc()}), 500

@app.route("/api/models/<path:filename>")
def serve_model(filename):
    return send_file(os.path.join(MODELS_DIR, filename))

@app.route("/api/export/<path:filename>")
def export_model(filename):
    return send_file(os.path.join(MODELS_DIR, filename), as_attachment=True)

@app.route("/api/ollama_models")
def list_models():
    try:
        r      = requests.get("http://localhost:11434/api/tags", timeout=5)
        models = [m["name"] for m in r.json().get("models", [])]
        return jsonify({"models": models})
    except:
        return jsonify({"models": [], "error": "Ollama not reachable"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5050, debug=True, threaded=True)
