# 🔬 ResearchPal 

<div align="center">
  <img src="https://img.shields.io/badge/Python-3.9+-blue.svg" alt="Python Version">
  <img src="https://img.shields.io/badge/Streamlit-1.32+-red.svg" alt="Streamlit">
  <img src="https://img.shields.io/badge/AI-Letta_Cloud-green.svg" alt="Platform">
  <img src="https://img.shields.io/badge/License-MIT-purple.svg" alt="License">
</div>

<br/>

**ResearchPal** is a next-generation conversational research assistant powered by **Letta AI / Cloud** and **Streamlit**. Designed to help academics, students, and professionals manage papers, take notes, generate AI summaries, and explore topics through intuitive natural language.

---

## ✨ Features

- **💬 Conversational UI**: A sleek, native chat interface to interact with your AI assistant.
- **📚 Smart Paper Library**: Add papers via URLs, manual entry, or direct arXiv searches.
- **🧠 Letta AI Powered**: Uses Letta Cloud agents to intelligently extract intents, generate summaries, and maintain contextual memory.
- **🔍 ArXiv Integration**: Search and import the latest academic papers directly from the arXiv database.
- **📝 Contextual Notes**: Attach timestamped, tagged notes to specific papers or general topics.
- **📊 Analytics Dashboard**: Visualize your research trends, paper topics, and library growth over time.
- **☁️ Cloud Ready**: Easy to deploy to Streamlit Community Cloud, Render, or Heroku.

---

## 🚀 Quick Setup

### 1. Clone the repository
```bash
git clone https://github.com/yourusername/ResearchPal.git
cd ResearchPal
```

### 2. Create a virtual environment & install dependencies
```bash
python -m venv venv
source venv/bin/activate  # On Windows use `venv\Scripts\activate`
pip install -r requirements.txt
```

### 3. Configure Environment Variables
Create a `.env` file in the root directory and add your Letta Cloud credentials:
```env
LETTA_API_KEY=your_api_key_here
LETTA_PROJECT=your_project_name
LETTA_AGENT_ID=your_agent_id_here
```
*(Alternatively, you can configure these directly in the App's Settings tab UI).*

### 4. Run the Application
```bash
streamlit run streamlit_app.py
```

---

## 🌐 Deployment (Streamlit Community Cloud)

Deploying ResearchPal is completely free using Streamlit Community Cloud:

1. Push your code to a public or private GitHub repository.
2. Go to [share.streamlit.io](https://share.streamlit.io/) and log in.
3. Click **"New app"**.
4. Select your repository, branch, and set the **Main file path** to `streamlit_app.py`.
5. Click **"Advanced settings"** and input your `.env` variables into the **Secrets** section:
    ```toml
    LETTA_API_KEY = "your_api_key_here"
    LETTA_PROJECT = "your_project_name"
    LETTA_AGENT_ID = "your_agent_id_here"
    ```
6. Click **Deploy!**

---

## 📂 Project Structure

```text
├── streamlit_app.py        # Streamlit frontend & UI routing
├── research_assistant.py   # Core logic, Letta agent integration, arXiv API
├── research_db.json        # Local JSON database for papers and notes
├── requirements.txt        # Python dependencies
├── .env.example            # Example environment variables
└── .gitignore              # Git ignore rules
```

---

## 🤖 How the AI Works

ResearchPal leverages **Letta Cloud** agents to perform complex reasoning tasks:
1. **Intent Classification**: The agent determines if you want to search arXiv, summarize a local paper, or add a note.
2. **Data Extraction**: It parses natural language (e.g., *"Add that new paper on federated learning by Smith (2023)"*) into structured JSON to save in your local `research_db.json`.
3. **Contextual Memory**: The wrapper maintains recent conversation history so the agent remembers which paper you are currently discussing.

---

## 📜 License
This project is licensed under the MIT License - see the LICENSE file for details.
