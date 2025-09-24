# PostMind - AI Powered X Post Generator

## Introduction

In the pursuit of maintaining an active and impactful presence on X (formerly Twitter) to expand personal or professional reach, the challenge of consistently generating engaging post ideas can often lead to creative blocks and inconsistency. Recognizing this, I embarked on developing **PostMind**, an intelligent bot designed to streamline the content creation process. The core idea was to leverage local Large Language Models (LLMs) to not only generate dynamic post suggestions but also to learn from past engagement, thereby optimizing future content for maximum impact. This project was born out of a desire to overcome the inertia of content generation and transform it into an efficient, data-driven workflow.

## Features

-   **AI-powered Post Generation:** Generate multiple post ideas using a local LLM.
-   **Personalized Suggestions:** LLM suggestions are influenced by your best-performing past posts, adapting to your audience's preferences.
-   **Engagement Tracking:** Record likes, engagement, and views for your posts, providing valuable insights into content performance.
-   **System-aware Model Selection:** Automatically selects an appropriate Ollama model based on your PC's RAM and GPU, ensuring optimal performance across various hardware configurations.
-   **Manual Post Editing:** Craft and save custom posts when specific messaging is required.

## Installation and Setup (Recommended: Use `install.bat`)

The easiest way to get PostMind up and running is to use the `install.bat` script. This script will automate the installation of Ollama, Python (if needed), set up the virtual environment, install dependencies, pull the recommended Ollama model, and launch the application.

### Using the `install.bat` script (Windows Only)

1.  **Download PostMind:** If you haven't already, download or clone this repository to your local machine.
2.  **Run `install.bat`:** Open a Command Prompt or PowerShell, navigate to the PostMind project directory, and run the script:
    ```bash
    .\install.bat
    ```
3.  **Follow On-screen Instructions:** The script will guide you through the process. It will:
    *   Check your system specifications (RAM, CPU, GPU).
    *   Recommend and install the appropriate Ollama model (`gemma3`, `phi3`, or `llama3-small`).
    *   Install Python 3.9+ if it's not detected.
    *   Create and activate a Python virtual environment.
    *   Install all necessary Python dependencies (from `requirements.txt`).
    *   Pull the selected Ollama model.
    *   Finally, launch the Streamlit application in your default web browser.

### Manual Installation (Advanced Users / Other OS)

If you prefer a manual setup or are running on a non-Windows operating system, follow these steps:

#### Prerequisites

*   **Git:** (Optional, but recommended for cloning the repository)
    *   [Download Git](https://git-scm.com/downloads)
*   **Python 3.9+:**
    *   [Download Python](https://www.python.org/downloads/)
    *   Ensure Python is added to your system PATH during installation.
*   **Ollama:**
    *   [Download and Install Ollama](https://ollama.com/download)
    *   Make sure Ollama is running in the background before starting PostMind.

#### Steps

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/your_repo_link/PostMind.git # Replace with actual repo link
    cd PostMind
    ```
2.  **Create and activate a Python virtual environment:**
    ```bash
    python -m venv venv
    # On Windows:
    .\venv\Scripts\activate
    # On macOS/Linux:
    source venv/bin/activate
    ```
3.  **Upgrade pip and install dependencies:**
    ```bash
    pip install --upgrade pip
    pip install -r requirements.txt
    ```
4.  **Pull the Ollama model:**
    PostMind automatically selects a model based on your system. You can manually pull one:
    ```bash
    ollama pull gemma3 # Or phi3, llama3-small, etc.
    ```
    You can also set the `POSTMIND_MODEL` environment variable or use the `--force-model` CLI argument to override the auto-detected model (e.g., `streamlit run app.py -- --force-model llama3:8b`).

5.  **Run the Streamlit application:**
    ```bash
    streamlit run app.py
    ```
    The application will open in your default web browser.

## Usage

1.  **Generate Post Ideas:** Type your thoughts in the text area and click "Generate Post Ideas."
2.  **Save & Post:** Choose a generated idea, click "Save & Post" to save it to your local database and copy it to your clipboard.
3.  **Record Engagement:** In the "Recent Posts & Engagement" section, click "Record Engagement" for a post to update its likes, engagement, and views.
4.  **Manual Edit:** Use the "Edit Manually" expander to craft and save your own posts.

## Project Structure

*   `app.py`: The main Streamlit application.
*   `db.py`: Handles SQLite database interactions.
*   `analytics.py`: Contains functions for engagement analytics (e.g., `likes_per_hour`).
*   `prompt_templates.py`: Stores the system and generation prompts for the LLM.
*   `detect_system.py`: Detects system specifications and recommends an Ollama model.
*   `requirements.txt`: Python dependencies.
*   `launch_postmind.bat`: (Windows) Script to launch the Streamlit app after setup.
*   `install.bat`: (Windows) Automated installation script.
*   `postmind.db`: The SQLite database file (created on first run).

## Environment Variables

*   `POSTMIND_MODEL`: Set this to override the auto-detected Ollama model (e.g., `set POSTMIND_MODEL=llama3:8b`).

## My Experience and Skills Gained

Throughout the development of PostMind, I've acquired and honed a diverse set of skills, including:

*   **Python Development:** Gained proficiency in structuring Python applications, managing dependencies, and developing modular code.
*   **Streamlit Framework:** Mastered the use of Streamlit for rapidly building interactive web applications and creating intuitive user interfaces.
*   **Local LLM Integration:** Successfully integrated local Large Language Models (LLMs) via Ollama, demonstrating an understanding of how to leverage powerful AI models in a privacy-preserving local environment.
*   **Database Management (SQLite):** Developed skills in designing and interacting with SQLite databases for data storage, retrieval, and updates.
*   **System Information Retrieval:** Implemented logic to dynamically detect system specifications (RAM, CPU, GPU), showcasing an ability to build system-aware applications.
*   **Automated Scripting (Batch):** Created robust batch scripts for automated installation and setup, improving the user experience and deployment efficiency.
*   **Git Version Control:** Applied best practices in Git for version control, including repository initialization, `.gitignore` management, and committing changes.
*   **Problem Solving & Debugging:** Systematically identified and resolved various technical challenges, from environment setup issues to application-specific errors.
*   **UI/UX Considerations:** Focused on creating a smooth and professional user experience, from installation to application usage.

This project served as a valuable exercise in bringing a conceptual idea to a tangible, user-ready application, reinforcing my ability to learn and adapt to new technologies and build comprehensive solutions.

## Contributing

Feel free to fork the repository, make improvements, and submit pull requests.

## License

This project is licensed under the MIT License - see the `LICENSE` file for details.
