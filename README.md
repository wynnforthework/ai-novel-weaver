# AI Novel Weaver

AI Novel Weaver is a web application designed to assist humans in writing novels with the help of AI. It follows a sophisticated, pipeline-based architecture to ensure long-term consistency and high-quality story generation.

## Project Overview

This project is based on the architecture outlined in the "AI 小说创作架构.pdf" document. The core of the system is an Orchestrator-driven loop that automates the creative process, from high-level planning (Volumes and Plot Arcs) to micro-level creation (Chapters).

### Key Features

-   **Automated Writing Pipeline**: A continuous loop of "Generate -> Validate -> Improve" ensures content quality.
-   **Hierarchical Planning**: The system makes automated decisions to generate new volumes, plot arcs, or chapters based on the story's progress.
-   **The Memory Fabric**: A sophisticated memory system maintains long-term story consistency across millions of words. It includes layers for episodic memory, semantic memory, world state, character arcs, plot tracking, and more.
-   **Modular Agent-Based Architecture**: The system is built with a series of specialized AI agents, each responsible for a specific task in the creative process (e.g., `StoryBlueprintAgent`, `ContentAgent`, `WorldStateAgent`).

## Tech Stack

-   **Backend**: Python with FastAPI
-   **Frontend**: Next.js (React) with TypeScript
-   **Database**: (To be decided - likely a relational DB like PostgreSQL and a vector DB for semantic search)
-   **AI**: Powered by Large Language Models (LLMs).

## Getting Started

Follow these instructions to set up and run the project locally.

### Prerequisites

-   Python 3.8+ and `pip`
-   Node.js 18+ and `npm` (or `yarn`)

### Backend Setup

1.  **Navigate to the backend directory:**
    ```bash
    cd backend
    ```

2.  **Create and activate a virtual environment:**
    ```bash
    # For Windows
    python -m venv venv
    .\venv\Scripts\activate

    # For macOS/Linux
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Install the required Python packages:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Run the backend server:**
    The API will be available at `http://localhost:8000`.
    ```bash
    uvicorn app.main:app --reload
    ```

### Frontend Setup

1.  **Navigate to the frontend directory (from the root):**
    ```bash
    cd frontend
    ```

2.  **Install the required Node.js packages:**
    ```bash
    npm install
    ```

3.  **Run the frontend development server:**
    The web application will be available at `http://localhost:3000`.
    ```bash
    npm run dev
    ``` 