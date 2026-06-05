# 🔖 CLI URL Bookmark Manager

A lightweight, robust, offline CLI tool written in Python to organize, search, filter, and open web bookmarks. It runs with zero external dependencies and uses a clean local JSON file (`bookmarks.json`) to persist data.

---

## ✨ Features

- **📂 Grouping & Categorization**: Save bookmarks with titles, URLs, and custom category tags.
- **⚡ Quick Browser Open**: Open any bookmark directly in your default web browser from the command line interface.
- **🔍 Search & Filter**: Find bookmarks instantly by title keyword or filter by category.
- **🗃️ Sorting Options**: Sort your list alphabetically, by category, or by date added (oldest/newest first).
- **📝 Live Inline Editing**: Edit the title, URL, or category of any bookmark without leaving the current view.
- **📊 Table Formatting**: Dynamic ASCII table that automatically adjusts to fit your terminal and gracefully truncates long text.
- **💾 Automatic Backups**: Graceful JSON corruption handling. If the database file gets corrupted, the tool creates a `.bak` copy of it before resetting, ensuring no loss of recoverable data.
- **📥 CSV Export**: Export your bookmark collection to a standard CSV file with a single click.

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.6** or higher is required.

### Installation

Clone the repository to your local system:

```bash
git clone https://github.com/Soutikkk/URL_Bookmark_Manager.git
cd URL_Bookmark_Manager
```

### Running the App

No additional package installation (`pip`) is needed. Simply run:

```bash
python bookmark_manager.py
```

---

## 🛠️ How it Works

The project is structured around a central `BookmarkManager` class to cleanly isolate business logic from presentation layer code.

### File Structure

```text
URL_Bookmark_Manager/
├── bookmark_manager.py      # Main executable application
├── bookmarks.json           # JSON Database (Automatically generated)
└── README.md                # Documentation
```

### Core Operations

- **URL Validation**: Done using Python's standard `urllib.parse` module to verify syntax and check for valid protocols (`http`, `https`, or `ftp`).
- **ANSI Terminal Enhancements**: Automatically activates Windows virtual terminal sequences for console colors, making the CLI visually appealing.
- **CSV Handling**: Uses Python's native `csv` library to export rows with title headers.

---

## 📄 License

This project is licensed under the MIT License. Feel free to use and adapt it for your personal use!
