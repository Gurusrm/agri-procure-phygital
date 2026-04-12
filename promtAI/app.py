from flask import Flask, render_template, request, jsonify
from promptlang.compiler import PromptCompiler

app = Flask(__name__)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/compile', methods=['POST'])
def compile_code():
    data = request.get_json()
    if not data or 'source' not in data:
        return jsonify({"success": False, "error": "No source code provided."})
        
    source = data['source']
    compiler_result = PromptCompiler.compile(source)
    
    return jsonify(compiler_result)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
