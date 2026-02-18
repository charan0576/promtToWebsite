# 🤖 Coder Buddy

Your AI Programming Assistant powered by **GROQ** + **Llama 3.3 70B**.

---

## ✅ How to Run on Your Laptop

### Step 1: Make sure Python is installed
You need **Python 3.9 or higher**.

Check with:
```
python --version
```
If not installed, download from: https://www.python.org/downloads/

---

### Step 2: Extract the zip file
Unzip `coder-buddy.zip` to a folder on your computer.

---

### Step 3: Open Terminal / Command Prompt
Navigate into the project folder:
```
cd coder-buddy
```

---

### Step 4: Create a virtual environment (recommended)
```
python -m venv .venv
```

Activate it:
- **Windows:** `.venv\Scripts\activate`
- **Mac/Linux:** `source .venv/bin/activate`

---

### Step 5: Install dependencies
```
pip install -r requirements.txt
```

---

### Step 6: Run the app!
```
python main.py
```

---

## 💬 How to Use

Once running, you'll see a chat interface. Just type your coding questions!

**Examples:**
- `Write a Python function to sort a list of dictionaries by a key`
- `Explain what this code does: [paste your code]`
- `Debug this error: [paste your error message]`
- `Read the file main.py and explain it`
- `Write a hello world in JavaScript`
- `Run this code: print(sum([1,2,3,4,5]))`

**Special commands:**
- `clear` — Clear conversation history (start fresh)
- `exit` or `quit` — Exit the program

---

## 🛠️ Tools Available

Coder Buddy can:
- 📖 **Read files** from your computer
- ✏️ **Write files** to your computer
- ▶️ **Run Python code** and show you the output
- 📁 **List files** in a directory
- 🔍 **Search code** for patterns across files

---

## ⚙️ Configuration

The `.env` file contains your GROQ API key. It's already set up!

If you need a new API key, get one free at: https://console.groq.com/

```
GROQ_API_KEY=your_key_here
```

---

## 📋 Requirements

- Python 3.9+
- Internet connection (for GROQ API calls)
- `groq` Python package
- `python-dotenv` package
