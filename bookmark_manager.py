#!/usr/bin/env python3
"""
URL Bookmark Manager
A simple, robust, and user-friendly command-line application to manage web bookmarks.
Stores bookmarks in bookmarks.json, validates URLs, formats output in a clean table,
and includes optional enhancements such as editing, sorting, exporting, and opening URLs.

Author: Antigravity AI
Date: June 2026
"""

import os
import sys
import json
import csv
import webbrowser
from datetime import datetime
from urllib.parse import urlparse

# Enable ANSI escape codes on Windows for beautiful console colors
if os.name == 'nt':
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32
        # ENABLE_PROCESSED_OUTPUT = 0x0001, ENABLE_WRAP_AT_EOL_OUTPUT = 0x0002, ENABLE_VIRTUAL_TERMINAL_PROCESSING = 0x0004
        # 0x0001 | 0x0002 | 0x0004 = 7
        kernel32.SetConsoleMode(kernel32.GetStdHandle(-11), 7)
    except Exception:
        # Fail silently if terminal customization isn't supported
        pass

# Terminal Colors
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'


class BookmarkManager:
    """Manages the database operations, including loading, validation, sorting, and editing."""

    def __init__(self, filename="bookmarks.json"):
        self.filename = filename
        self.bookmarks = []
        self.load_bookmarks()

    def load_bookmarks(self):
        """Loads bookmarks from the JSON file. Recreates it if missing or recovers if corrupted."""
        if not os.path.exists(self.filename):
            self.bookmarks = []
            self.save_bookmarks()
            return

        try:
            with open(self.filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if isinstance(data, list):
                    self.bookmarks = data
                else:
                    raise ValueError("Root element in JSON is not a list.")
        except (json.JSONDecodeError, ValueError, PermissionError) as e:
            backup_name = f"{self.filename}.bak"
            print(f"\n{Colors.WARNING}[Warning] The database file '{self.filename}' was corrupted or invalid.{Colors.ENDC}")
            try:
                if os.path.exists(self.filename):
                    # Rename corrupted file to preserve user's data
                    if os.path.exists(backup_name):
                        os.remove(backup_name)
                    os.rename(self.filename, backup_name)
                    print(f"{Colors.BLUE}A backup of the corrupted file has been saved as '{backup_name}'.{Colors.ENDC}")
            except Exception as backup_err:
                print(f"{Colors.FAIL}Failed to back up corrupted file: {backup_err}{Colors.ENDC}")
            
            # Re-initialize database
            self.bookmarks = []
            self.save_bookmarks()
            print(f"{Colors.GREEN}A new empty bookmark file has been initialized.{Colors.ENDC}\n")

    def save_bookmarks(self):
        """Saves current list of bookmarks to bookmarks.json."""
        try:
            with open(self.filename, 'w', encoding='utf-8') as f:
                json.dump(self.bookmarks, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"{Colors.FAIL}Error saving bookmarks to file: {e}{Colors.ENDC}")

    def validate_url(self, url):
        """
        Validates the structure of a URL.
        Must have a valid protocol (http, https, ftp) and a valid host domain.
        """
        try:
            parsed = urlparse(url)
            if not parsed.scheme or not parsed.netloc:
                return False
            if parsed.scheme.lower() not in ("http", "https", "ftp"):
                return False
            
            # Basic netloc checks to prevent URLs like 'https://.'
            netloc = parsed.netloc.split(":")[0]  # strip port if present
            if netloc.lower() == "localhost":
                return True
            if "." not in netloc or len(netloc.split(".")[-1]) < 2:
                return False
            return True
        except Exception:
            return False

    def add_bookmark(self, title, url, category):
        """Adds a new bookmark after validation. Returns tuple (success, message)."""
        title = title.strip()
        url = url.strip()
        category = category.strip() or "Uncategorized"

        if not title:
            return False, "Title cannot be empty."
        if not url:
            return False, "URL cannot be empty."
        if not self.validate_url(url):
            return False, "Invalid URL structure. Make sure to include http:// or https:// and a domain."

        new_bm = {
            "title": title,
            "url": url,
            "category": category,
            "date_added": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        self.bookmarks.append(new_bm)
        self.save_bookmarks()
        return True, "Bookmark added successfully!"

    def edit_bookmark(self, bookmark, title=None, url=None, category=None):
        """Edits fields of a bookmark. Returns tuple (success, message)."""
        if bookmark not in self.bookmarks:
            return False, "Bookmark not found in database."

        if title is not None:
            title = title.strip()
            if not title:
                return False, "Title cannot be empty."
            bookmark["title"] = title

        if url is not None:
            url = url.strip()
            if not url:
                return False, "URL cannot be empty."
            if not self.validate_url(url):
                return False, "Invalid URL structure. Must include http:// or https:// and a domain."
            bookmark["url"] = url

        if category is not None:
            bookmark["category"] = category.strip() or "Uncategorized"

        self.save_bookmarks()
        return True, "Bookmark updated successfully!"

    def delete_bookmark(self, bookmark):
        """Removes a bookmark object from the database."""
        if bookmark in self.bookmarks:
            self.bookmarks.remove(bookmark)
            self.save_bookmarks()
            return True
        return False

    def search_bookmarks(self, query):
        """Searches bookmarks where the query is in the title (case-insensitive)."""
        query = query.strip().lower()
        if not query:
            return self.bookmarks
        return [bm for bm in self.bookmarks if query in bm.get("title", "").lower()]

    def filter_bookmarks(self, category):
        """Filters bookmarks by exact or partial category match (case-insensitive)."""
        category = category.strip().lower()
        if not category:
            return self.bookmarks
        return [bm for bm in self.bookmarks if category in bm.get("category", "").lower()]

    def get_all_categories(self):
        """Returns a sorted list of unique categories currently in use."""
        categories = set(bm.get("category", "Uncategorized") for bm in self.bookmarks)
        return sorted(list(categories))

    def sort_bookmarks(self, bookmarks_list, key="title", reverse=False):
        """Returns a sorted copy of the provided list of bookmarks."""
        if key == "title":
            return sorted(bookmarks_list, key=lambda x: x.get("title", "").lower(), reverse=reverse)
        elif key == "date":
            return sorted(bookmarks_list, key=lambda x: x.get("date_added", ""), reverse=reverse)
        elif key == "category":
            return sorted(bookmarks_list, key=lambda x: x.get("category", "").lower(), reverse=reverse)
        return bookmarks_list

    def export_to_csv(self, filename):
        """Exports all bookmarks to a CSV file. Returns tuple (success, message)."""
        try:
            with open(filename, mode='w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(["Title", "URL", "Category", "Date Added"])
                for bm in self.bookmarks:
                    writer.writerow([
                        bm.get("title", ""),
                        bm.get("url", ""),
                        bm.get("category", ""),
                        bm.get("date_added", "")
                    ])
            return True, f"Successfully exported bookmarks to '{filename}'."
        except Exception as e:
            return False, f"Failed to export to CSV: {e}"


# --- Utility UI Functions ---

def clear_screen():
    """Clears the console screen."""
    os.system('cls' if os.name == 'nt' else 'clear')


def print_header(title):
    """Prints a styled header banner."""
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'=' * 50}")
    print(f" {title.center(48)} ")
    print(f"{'=' * 50}{Colors.ENDC}")


def print_table(bookmarks):
    """
    Renders a formatted ASCII table representing bookmarks.
    Calculates widths dynamically and clips long fields to keep the terminal layout organized.
    """
    if not bookmarks:
        print(f"\n{Colors.WARNING}No bookmarks to display.{Colors.ENDC}\n")
        return

    headers = ["ID", "Title", "URL", "Category", "Date Added"]
    
    # Maximum column configurations to fit nicely in common 80-120 column terminals
    max_widths = {
        "id": 5,
        "title": 25,
        "url": 35,
        "category": 15,
        "date": 19
    }
    
    # Track calculated widths, initialized with header lengths
    col_widths = {
        "id": len(headers[0]),
        "title": len(headers[1]),
        "url": len(headers[2]),
        "category": len(headers[3]),
        "date": len(headers[4])
    }

    # Internal helper to truncate field content neatly
    def format_field(text, max_len):
        text = str(text)
        if len(text) > max_len:
            return text[:max_len-3] + "..."
        return text

    # Pre-process rows and determine the exact dynamic column width required
    processed_rows = []
    for idx, bm in enumerate(bookmarks, 1):
        id_str = str(idx)
        title = format_field(bm.get("title", ""), max_widths["title"])
        url = format_field(bm.get("url", ""), max_widths["url"])
        category = format_field(bm.get("category", ""), max_widths["category"])
        date = format_field(bm.get("date_added", ""), max_widths["date"])

        col_widths["id"] = max(col_widths["id"], len(id_str))
        col_widths["title"] = max(col_widths["title"], len(title))
        col_widths["url"] = max(col_widths["url"], len(url))
        col_widths["category"] = max(col_widths["category"], len(category))
        col_widths["date"] = max(col_widths["date"], len(date))

        processed_rows.append((id_str, title, url, category, date))

    # Construct borders and dividers
    border = "+" + "+".join(["-" * (col_widths[k] + 2) for k in ["id", "title", "url", "category", "date"]]) + "+"
    header_row = "|" + "|".join([f" {headers[i].ljust(col_widths[k])} " for i, k in enumerate(["id", "title", "url", "category", "date"])]) + "|"

    print(f"{Colors.CYAN}{border}{Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.CYAN}{header_row}{Colors.ENDC}")
    print(f"{Colors.CYAN}{border}{Colors.ENDC}")
    
    for row in processed_rows:
        row_str = "|" + "|".join([f" {row[i].ljust(col_widths[k])} " for i, k in enumerate(["id", "title", "url", "category", "date"])]) + "|"
        print(row_str)
        
    print(f"{Colors.CYAN}{border}{Colors.ENDC}\n")


def prompt_action_on_list(manager, bookmarks):
    """
    Sub-menu allowing quick actions on the current filtered or displayed list.
    Saves users from having to navigate back to the main menu for basic operations.
    """
    if not bookmarks:
        input("Press Enter to return to the main menu...")
        return

    while True:
        print(f"{Colors.BOLD}Actions on displayed bookmarks:{Colors.ENDC}")
        print(f" [O] Open in Browser  [E] Edit  [D] Delete  [S] Sort  [R] Return to Main Menu")
        choice = input("Select an action (O/E/D/S/R): ").strip().lower()

        if choice == 'r':
            break

        elif choice == 'o':
            idx_str = input("Enter the ID of the bookmark to open: ").strip()
            try:
                idx = int(idx_str) - 1
                if 0 <= idx < len(bookmarks):
                    target = bookmarks[idx]
                    print(f"Opening '{target['title']}' in your browser...")
                    webbrowser.open(target['url'])
                else:
                    print(f"{Colors.FAIL}Invalid ID. Please enter an ID from the table.{Colors.ENDC}")
            except ValueError:
                print(f"{Colors.FAIL}Please enter a valid numeric ID.{Colors.ENDC}")
            print()

        elif choice == 'd':
            idx_str = input("Enter the ID of the bookmark to delete: ").strip()
            try:
                idx = int(idx_str) - 1
                if 0 <= idx < len(bookmarks):
                    target = bookmarks[idx]
                    confirm = input(f"Are you sure you want to delete '{target['title']}'? (y/n): ").strip().lower()
                    if confirm == 'y':
                        manager.delete_bookmark(target)
                        bookmarks.pop(idx) # Sync current view list
                        print(f"{Colors.GREEN}Bookmark deleted successfully.{Colors.ENDC}")
                        if not bookmarks:
                            print("No bookmarks left in this view.")
                            break
                        print_table(bookmarks)
                    else:
                        print("Delete cancelled.")
                else:
                    print(f"{Colors.FAIL}Invalid ID.{Colors.ENDC}")
            except ValueError:
                print(f"{Colors.FAIL}Please enter a valid numeric ID.{Colors.ENDC}")
            print()

        elif choice == 'e':
            idx_str = input("Enter the ID of the bookmark to edit: ").strip()
            try:
                idx = int(idx_str) - 1
                if 0 <= idx < len(bookmarks):
                    target = bookmarks[idx]
                    print(f"\n{Colors.BOLD}Editing Bookmark: {target['title']}{Colors.ENDC}")
                    print("Leave field blank to keep current value.")
                    
                    new_title = input(f"New Title [{target['title']}]: ").strip() or None
                    new_url = input(f"New URL [{target['url']}]: ").strip() or None
                    new_cat = input(f"New Category [{target['category']}]: ").strip() or None
                    
                    success, msg = manager.edit_bookmark(
                        target, 
                        title=new_title, 
                        url=new_url, 
                        category=new_cat
                    )
                    if success:
                        print(f"{Colors.GREEN}{msg}{Colors.ENDC}")
                        print_table(bookmarks)
                    else:
                        print(f"{Colors.FAIL}Edit failed: {msg}{Colors.ENDC}")
                else:
                    print(f"{Colors.FAIL}Invalid ID.{Colors.ENDC}")
            except ValueError:
                print(f"{Colors.FAIL}Please enter a valid numeric ID.{Colors.ENDC}")
            print()

        elif choice == 's':
            print(f"\n{Colors.BOLD}Sort Options:{Colors.ENDC}")
            print(" 1. Sort by Title (A-Z)")
            print(" 2. Sort by Title (Z-A)")
            print(" 3. Sort by Date Added (Oldest first)")
            print(" 4. Sort by Date Added (Newest first)")
            print(" 5. Sort by Category")
            sort_choice = input("Select sort option (1-5): ").strip()
            
            if sort_choice == '1':
                bookmarks = manager.sort_bookmarks(bookmarks, key="title", reverse=False)
            elif sort_choice == '2':
                bookmarks = manager.sort_bookmarks(bookmarks, key="title", reverse=True)
            elif sort_choice == '3':
                bookmarks = manager.sort_bookmarks(bookmarks, key="date", reverse=False)
            elif sort_choice == '4':
                bookmarks = manager.sort_bookmarks(bookmarks, key="date", reverse=True)
            elif sort_choice == '5':
                bookmarks = manager.sort_bookmarks(bookmarks, key="category", reverse=False)
            else:
                print(f"{Colors.FAIL}Invalid option. Sorting skipped.{Colors.ENDC}")
                continue
            
            clear_screen()
            print_header("Sorted Bookmarks")
            print_table(bookmarks)

        else:
            print(f"{Colors.FAIL}Invalid action selected.{Colors.ENDC}\n")


# --- Main CLI Flow ---

def main():
    manager = BookmarkManager()
    
    while True:
        clear_screen()
        print_header("URL Bookmark Manager")
        print(" 1. Add Bookmark")
        print(" 2. View All Bookmarks")
        print(" 3. Search Bookmarks by Title")
        print(" 4. Filter Bookmarks by Category")
        print(" 5. Delete Bookmark (Quick)")
        print(" 6. Export Bookmarks to CSV")
        print(" 7. Exit")
        print(f"{Colors.CYAN}{'=' * 50}{Colors.ENDC}")
        
        choice = input("Enter choice (1-7): ").strip()
        
        if choice == '1':
            clear_screen()
            print_header("Add New Bookmark")
            title = input("Enter Bookmark Title: ")
            url = input("Enter Bookmark URL (e.g. https://google.com): ")
            
            # Show list of existing categories to make input easier
            existing_cats = manager.get_all_categories()
            if existing_cats:
                print(f"Existing Categories: {', '.join(existing_cats)}")
            category = input("Enter Category (optional, press Enter for Uncategorized): ")
            
            success, message = manager.add_bookmark(title, url, category)
            if success:
                print(f"\n{Colors.GREEN}{message}{Colors.ENDC}")
            else:
                print(f"\n{Colors.FAIL}Error: {message}{Colors.ENDC}")
            input("\nPress Enter to return to main menu...")
            
        elif choice == '2':
            clear_screen()
            print_header("All Bookmarks")
            # Default sorting: alphabetical by title
            current_view = manager.sort_bookmarks(manager.bookmarks, key="title")
            print_table(current_view)
            prompt_action_on_list(manager, current_view)
            
        elif choice == '3':
            clear_screen()
            print_header("Search Bookmarks")
            query = input("Enter title keyword to search: ")
            results = manager.search_bookmarks(query)
            clear_screen()
            print_header(f"Search Results for: '{query}'")
            print_table(results)
            prompt_action_on_list(manager, results)
            
        elif choice == '4':
            clear_screen()
            print_header("Filter by Category")
            existing_cats = manager.get_all_categories()
            if not existing_cats:
                print(f"{Colors.WARNING}No categories exist yet.{Colors.ENDC}")
                input("\nPress Enter to return to main menu...")
                continue
            
            print("Available Categories:")
            for i, cat in enumerate(existing_cats, 1):
                print(f"  {i}. {cat}")
            
            cat_input = input("\nEnter category name (or number): ").strip()
            
            # Allow selecting by number or typing name
            selected_cat = ""
            try:
                cat_idx = int(cat_input) - 1
                if 0 <= cat_idx < len(existing_cats):
                    selected_cat = existing_cats[cat_idx]
            except ValueError:
                selected_cat = cat_input
                
            results = manager.filter_bookmarks(selected_cat)
            clear_screen()
            print_header(f"Bookmarks in Category: '{selected_cat}'")
            print_table(results)
            prompt_action_on_list(manager, results)
            
        elif choice == '5':
            clear_screen()
            print_header("Delete Bookmark")
            if not manager.bookmarks:
                print(f"{Colors.WARNING}No bookmarks available to delete.{Colors.ENDC}")
                input("\nPress Enter to return to main menu...")
                continue
                
            # Print table first so user knows the numbers
            print_table(manager.bookmarks)
            idx_str = input("Enter the ID of the bookmark to delete: ").strip()
            try:
                idx = int(idx_str) - 1
                if 0 <= idx < len(manager.bookmarks):
                    target = manager.bookmarks[idx]
                    confirm = input(f"Are you sure you want to delete '{target['title']}'? (y/n): ").strip().lower()
                    if confirm == 'y':
                        manager.delete_bookmark(target)
                        print(f"{Colors.GREEN}Bookmark deleted successfully.{Colors.ENDC}")
                    else:
                        print("Deletion cancelled.")
                else:
                    print(f"{Colors.FAIL}Invalid ID.{Colors.ENDC}")
            except ValueError:
                print(f"{Colors.FAIL}Please enter a numeric ID.{Colors.ENDC}")
            input("\nPress Enter to return to main menu...")
            
        elif choice == '6':
            clear_screen()
            print_header("Export Bookmarks to CSV")
            if not manager.bookmarks:
                print(f"{Colors.WARNING}No bookmarks available to export.{Colors.ENDC}")
                input("\nPress Enter to return to main menu...")
                continue
                
            filename = input("Enter output CSV filename [bookmarks_export.csv]: ").strip()
            if not filename:
                filename = "bookmarks_export.csv"
            if not filename.endswith(".csv"):
                filename += ".csv"
                
            success, message = manager.export_to_csv(filename)
            if success:
                print(f"\n{Colors.GREEN}{message}{Colors.ENDC}")
            else:
                print(f"\n{Colors.FAIL}Error: {message}{Colors.ENDC}")
            input("\nPress Enter to return to main menu...")
            
        elif choice == '7':
            clear_screen()
            print(f"\n{Colors.GREEN}Thank you for using URL Bookmark Manager! Goodbye.{Colors.ENDC}\n")
            break
            
        else:
            print(f"\n{Colors.FAIL}Invalid menu option. Please select 1-7.{Colors.ENDC}")
            input("\nPress Enter to continue...")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        # Handle ctrl+c gracefully
        print(f"\n\n{Colors.GREEN}Program interrupted. Goodbye!{Colors.ENDC}\n")
        sys.exit(0)
