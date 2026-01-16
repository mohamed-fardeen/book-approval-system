"""
Test script for Phase 2 Genre Filter
Tests all specified scenarios and validates safety rules.
"""

import json
from genre_filter import GenreFilter
from data_processor import DataProcessor


def create_test_scenarios():
    """
    Create test scenarios matching the Phase 2 specifications.
    """
    test_books = [
        # 🔹 Sample Row 1: Safe educational
        {
            "book_id": "test-001",
            "title": "Mathematics Textbook",
            "categories": ["books", "school books", "cbse", "textbooks"],
            "raw_text_blob": "mathematics textbook for cbse students"
        },
        
        # 🔹 Sample Row 2: Safe educational
        {
            "book_id": "test-002", 
            "title": "Accounting Guide",
            "categories": ["books", "exam preparation", "finance & accounting", "icwa"],
            "raw_text_blob": "accounting guide for icwa exam"
        },
        
        # 🔹 Sample Row 3: Sex Education (Ambiguous)
        {
            "book_id": "test-003",
            "title": "Sex Education Guide",
            "categories": ["books", "health, family & personal development", "healthy living & wellness"],
            "raw_text_blob": "sex education guide for healthy living"
        },
        
        # 🔹 Sample Row 4: Religion (Ambiguous)
        {
            "book_id": "test-004",
            "title": "Islamic History",
            "categories": ["books", "religion & spirituality"],
            "raw_text_blob": "islamic history and teachings"
        },
        
        # 🔹 Sample Row 5: Sex Education (Ambiguous)
        {
            "book_id": "test-005",
            "title": "Family Relationships",
            "categories": ["books", "health, family & personal development", "family & relationships"],
            "raw_text_blob": "family relationships and personal development"
        },
        
        # 🚫 Hard-banned category
        {
            "book_id": "test-006",
            "title": "Romance Novel",
            "categories": ["books", "romance", "fiction"],
            "raw_text_blob": "romance novel love story"
        },
        
        # 🚫 LGBT category
        {
            "book_id": "test-007",
            "title": "LGBT Fiction",
            "categories": ["books", "lgbt fiction", "queer fiction"],
            "raw_text_blob": "lgbt fiction stories"
        },
        
        # ✅ All safe categories
        {
            "book_id": "test-008",
            "title": "Science Workbook",
            "categories": ["books", "science", "workbooks", "education"],
            "raw_text_blob": "science workbook for education"
        },
        
        # ⚠️ No categories
        {
            "book_id": "test-009",
            "title": "Unknown Book",
            "categories": [],
            "raw_text_blob": "unknown book content"
        }
    ]
    
    return test_books


def test_genre_filter():
    """
    Test the genre filter with all scenarios.
    """
    print("=== Phase 2 Genre Filter Test ===\n")
    
    # Create test scenarios
    test_books = create_test_scenarios()
    
    # Initialize genre filter
    genre_filter = GenreFilter()
    
    # Process books
    filtered_books = genre_filter.process_books(test_books)
    
    # Expected results based on specifications
    expected_results = {
        "test-001": ("CONTINUE", "safe genre pass"),  # All safe categories
        "test-002": ("CONTINUE", "safe genre pass"),  # All safe categories
        "test-003": ("CONTINUE", "ambiguous genre"),  # Health - ambiguous
        "test-004": ("CONTINUE", "ambiguous genre"),  # Religion - ambiguous
        "test-005": ("CONTINUE", "ambiguous genre"),  # Family - ambiguous
        "test-006": ("BANNED", "banned genre category"),  # Romance - banned
        "test-007": ("BANNED", "banned genre category"),  # LGBT - banned
        "test-008": ("CONTINUE", "safe genre pass"),  # All safe categories
        "test-009": ("CONTINUE", "no categories found")  # No categories
    }
    
    print("=== Test Results ===")
    all_passed = True
    
    for book in filtered_books:
        book_id = book['book_id']
        actual_result = book['genre_gate_result']
        actual_reason = book['genre_gate_reason']
        
        expected_result, expected_reason = expected_results[book_id]
        
        # Check result
        result_match = actual_result == expected_result
        reason_match = expected_reason in actual_reason  # Allow partial match for banned categories
        
        status = "✅" if (result_match and reason_match) else "❌"
        print(f"{status} {book_id}: {book['title'][:30]}...")
        print(f"   Categories: {book['categories']}")
        print(f"   Expected: {expected_result} - {expected_reason}")
        print(f"   Actual: {actual_result} - {actual_reason}")
        
        if not (result_match and reason_match):
            all_passed = False
        print()
    
    print(f"=== Overall Result: {'✅ ALL TESTS PASSED' if all_passed else '❌ SOME TESTS FAILED'} ===\n")
    
    # Safety Rules Validation
    print("=== Safety Rules Validation ===")
    
    # Rule 1: No approvals issued
    approvals_issued = any(book['genre_gate_result'] == 'APPROVED' for book in filtered_books)
    print(f"❌ No approvals issued: {not approvals_issued}")
    
    # Rule 2: Every decision has a reason
    all_have_reasons = all(book.get('genre_gate_reason') for book in filtered_books)
    print(f"✅ Every decision has reason: {all_have_reasons}")
    
    # Rule 3: Hard-banned categories blocked
    banned_books = [book for book in filtered_books if book['genre_gate_result'] == 'BANNED']
    banned_categories = []
    for book in banned_books:
        for cat in book['categories']:
            if cat.lower() in genre_filter.HARD_BANNED_CATEGORIES:
                banned_categories.append(cat)
    
    print(f"✅ Hard-banned categories blocked: {len(banned_categories) > 0}")
    for cat in set(banned_categories):
        print(f"   - {cat}")
    
    # Rule 4: Safe categories pass through
    safe_pass_books = [book for book in filtered_books if 'safe genre pass' in book.get('genre_gate_reason', '')]
    print(f"✅ Safe categories pass through: {len(safe_pass_books) > 0}")
    
    # Statistics
    stats = genre_filter.get_statistics(filtered_books)
    print(f"\n=== Statistics ===")
    print(f"Total: {stats['total']}")
    print(f"Banned: {stats['banned']}")
    print(f"Continue (Safe): {stats['continue_safe']}")
    print(f"Continue (Ambiguous): {stats['continue_ambiguous']}")
    
    return all_passed and not approvals_issued and all_have_reasons


if __name__ == "__main__":
    test_genre_filter()
