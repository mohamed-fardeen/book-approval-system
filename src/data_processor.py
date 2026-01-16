"""
Phase 1: Data Preparation
Content Compliance Screening Engine

This module handles the mechanical transformation of raw CSV/TSV data
into the internal canonical structure without any judgment logic.
"""

import pandas as pd
import uuid
import re
from typing import List, Dict, Any, Optional


class DataProcessor:
    """
    Handles data preparation according to Phase 1 specifications.
    Mechanical transformation only - no content analysis.
    """
    
    def __init__(self):
        self.processed_books = []
    
    def load_csv(self, file_path: str, separator: str = ",") -> pd.DataFrame:
        """
        Step 1.1: Load the CSV with no logic yet.
        Keep every row, empty fields remain null, do not normalize meaning.
        """
        try:
            return pd.read_csv(file_path, sep=separator, dtype=str, keep_default_na=False, encoding='cp1252')
        except UnicodeDecodeError:
            try:
                return pd.read_csv(file_path, sep=separator, dtype=str, keep_default_na=False, encoding='utf-8')
            except UnicodeDecodeError:
                return pd.read_csv(file_path, sep=separator, dtype=str, keep_default_na=False, encoding='latin-1')
    
    def normalize_text_mechanical(self, text: str) -> str:
        """
        Step 1.2: Mechanical text normalization only.
        - lowercase
        - strip leading/trailing spaces
        - collapse multiple spaces
        """
        if pd.isna(text) or text == "":
            return ""
        
        # Convert to lowercase
        text = str(text).lower()
        
        # Strip leading/trailing spaces
        text = text.strip()
        
        # Collapse multiple spaces to single space
        text = re.sub(r'\s+', ' ', text)
        
        return text
    
    def generate_book_id(self, asin: str, title: str) -> str:
        """
        Step 1.3: Generate internal book_id.
        Using UUID4 for uniqueness.
        """
        return str(uuid.uuid4())
    
    def build_categories_array(self, row: pd.Series) -> List[str]:
        """
        Step 1.4: Build categories array from category1 to 4.
        - Drop null/empty values
        - Preserve original wording
        - Preserve order
        """
        categories = []
        
        for level in range(1, 5):
            category_col = f'category{level}'
            if category_col in row and row[category_col] and row[category_col].strip():
                normalized = self.normalize_text_mechanical(row[category_col])
                if normalized:
                    categories.append(normalized)
        
        return categories
    
    def detect_language_lightweight(self, text_blob: str) -> str:
        """
        Step 1.5: Lightweight language detection.
        - If non-Latin script → non_english
        - If Hindi words detected → hindi
        - Else → english (default)
        """
        if not text_blob:
            return "english"
        
        # Check for Hindi characters (Devanagari script range)
        hindi_pattern = re.compile(r'[\u0900-\u097F]')
        if hindi_pattern.search(text_blob):
            return "hindi"
        
        # Check for non-Latin characters
        non_latin_pattern = re.compile(r'[^\x00-\x7F]')
        if non_latin_pattern.search(text_blob):
            return "non_english"
        
        return "english"
    
    def define_metadata_missing(self, description: str, categories: List[str]) -> bool:
        """
        Step 1.6: Define metadata_missing flag.
        True if description is null/empty OR categories list is empty.
        """
        return (not description or description.strip() == "") or len(categories) == 0
    
    def build_raw_text_blob(self, title: str, description: str, categories: List[str]) -> str:
        """
        Step 1.7: Build raw_text_blob for feeding later phases.
        Concatenate: title + description + categories (joined with spaces)
        - Lowercase
        - Preserve all words
        - DO NOT clean sensitive terms
        - DO NOT remove sexual/religious words
        """
        parts = []
        
        if title:
            parts.append(self.normalize_text_mechanical(title))
        
        if description:
            parts.append(self.normalize_text_mechanical(description))
        
        if categories:
            parts.append(" ".join(categories))
        
        return " ".join(parts)
    
    def process_row(self, row: pd.Series, source_file: str) -> Dict[str, Any]:
        """
        Process a single row according to Phase 1 specifications.
        """
        # Extract and normalize basic fields
        sku = self.normalize_text_mechanical(row.get('sku', ''))
        title = self.normalize_text_mechanical(row.get('title', ''))
        author = self.normalize_text_mechanical(row.get('author', '')) if row.get('author') and row.get('author').strip() else None
        publisher = self.normalize_text_mechanical(row.get('publisher', '')) if row.get('publisher') and row.get('publisher').strip() else None
        description = self.normalize_text_mechanical(row.get('description', '')) if row.get('description') and row.get('description').strip() else None
        
        # Build categories array
        categories = self.build_categories_array(row)
        
        # Generate book_id
        book_id = self.generate_book_id(sku, title)
        
        # Detect language
        raw_text_for_lang = f"{title} {description if description else ''} {' '.join(categories)}"
        language = self.detect_language_lightweight(raw_text_for_lang)
        
        # Define metadata_missing
        metadata_missing = self.define_metadata_missing(description, categories)
        
        # Build raw_text_blob
        raw_text_blob = self.build_raw_text_blob(title, description, categories)
        
        return {
            "book_id": book_id,
            "asin": sku,  # Map sku to asin for compatibility
            "title": title,
            "author": author,
            "publisher": publisher,
            "description": description,
            "categories": categories,
            "language": language,
            "metadata_missing": metadata_missing,
            "raw_text_blob": raw_text_blob,
            "source_file": source_file
        }
    
    def process_file(self, file_path: str, separator: str = ",") -> List[Dict[str, Any]]:
        """
        Main processing pipeline for entire file.
        """
        # Load raw data
        df = self.load_csv(file_path, separator)
        
        processed_books = []
        
        for _, row in df.iterrows():
            processed_book = self.process_row(row, file_path.split('/')[-1])
            processed_books.append(processed_book)
        
        self.processed_books = processed_books
        return processed_books
    
    def save_processed_data(self, output_path: str):
        """
        Save processed data to JSON file for next phase.
        """
        import json
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(self.processed_books, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    # Example usage
    processor = DataProcessor()
    
    # Process the file
    books = processor.process_file("books.csv")
    
    # Save processed data
    processor.save_processed_data("processed_books.json")
    
    print(f"Processed {len(books)} books")
    
    # Print first example
    if books:
        print("\nExample processed book:")
        print(json.dumps(books[0], ensure_ascii=False, indent=2))
