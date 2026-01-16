"""
Test script for Phase 1 Data Processor
Creates sample data and validates the processing pipeline.
"""

import pandas as pd
from data_processor import DataProcessor
import json


def create_sample_data():
    """
    Create sample CSV data matching the specified structure.
    """
    sample_data = {
        'asin': ['B09946C4M8', 'B123456789', 'B987654321'],
        'title': [
            'Set of 2 books on Sex Education books in Hindi | सेक्स एजुकेशन',
            'Clean Romance Novel',
            'Islamic History Guide'
        ],
        'author': ['Manoj Publications', 'Jane Smith', 'Ahmad Khan'],
        'publisher': ['Manoj Publications', 'Romance Pub', 'Islamic Press'],
        'description': [
            'Sawan presets the books on SMS and jokes that laugh your blues away...',
            'A heartwarming tale of love and family in small town America.',
            'Comprehensive guide to Islamic history and teachings.'
        ],
        'category_lvl_1': ['Books', 'Books', 'Books'],
        'category_lvl_2': ['Health, Family & Personal Development', 'Literature & Fiction', 'Religion'],
        'category_lvl_3': ['Healthy Living & Wellness', 'Romance', 'Islam'],
        'category_lvl_4': ['', 'Contemporary', '']
    }
    
    df = pd.DataFrame(sample_data)
    df.to_csv('sample_books.csv', sep='\t', index=False)
    print("Created sample_books.csv")


def test_processing():
    """
    Test the data processing pipeline.
    """
    print("=== Phase 1 Data Processing Test ===\n")
    
    # Create sample data
    create_sample_data()
    
    # Initialize processor
    processor = DataProcessor()
    
    # Process the file
    books = processor.process_file('sample_books.csv')
    
    print(f"✅ Processed {len(books)} books\n")
    
    # Validate Phase 1 completion checklist
    print("=== Phase 1 Completion Checklist ===")
    
    checklist_passed = True
    
    # Check 1: Every row has book_id
    book_ids_present = all(book.get('book_id') for book in books)
    print(f"✅ Every row has book_id: {book_ids_present}")
    if not book_ids_present:
        checklist_passed = False
    
    # Check 2: raw_text_blob exists for all rows
    raw_text_exists = all(book.get('raw_text_blob') for book in books)
    print(f"✅ raw_text_blob exists for all rows: {raw_text_exists}")
    if not raw_text_exists:
        checklist_passed = False
    
    # Check 3: Categories are merged correctly
    categories_correct = True
    for book in books:
        if isinstance(book.get('categories'), list):
            # Check no empty values
            if any(not cat for cat in book['categories']):
                categories_correct = False
                break
        else:
            categories_correct = False
            break
    print(f"✅ Categories are merged correctly: {categories_correct}")
    if not categories_correct:
        checklist_passed = False
    
    # Check 4: Missing descriptions are flagged
    missing_flags_correct = True
    for book in books:
        has_desc = bool(book.get('description'))
        has_cats = bool(book.get('categories'))
        missing_flag = book.get('metadata_missing')
        
        # Should be missing if no description OR no categories
        expected_missing = not (has_desc and has_cats)
        if missing_flag != expected_missing:
            missing_flags_correct = False
            break
    print(f"✅ Missing descriptions are flagged: {missing_flags_correct}")
    if not missing_flags_correct:
        checklist_passed = False
    
    # Check 5: No text meaning altered (mechanical normalization only)
    meaning_preserved = True
    for book in books:
        # Check that sensitive words are preserved
        if 'sex' in book['title'].lower() and 'sex' not in book['raw_text_blob']:
            meaning_preserved = False
            break
    print(f"✅ No text meaning altered: {meaning_preserved}")
    if not meaning_preserved:
        checklist_passed = False
    
    print(f"\n=== Phase 1 Status: {'✅ COMPLETE' if checklist_passed else '❌ INCOMPLETE'} ===")
    
    # Show example output
    print("\n=== Example Processed Book (First) ===")
    if books:
        print(json.dumps(books[0], ensure_ascii=False, indent=2))
    
    # Save processed data
    processor.save_processed_data('test_processed_books.json')
    print(f"\n✅ Saved processed data to test_processed_books.json")
    
    return checklist_passed


if __name__ == "__main__":
    test_processing()
