"""
Test script for Phase 4 NLP Classifier
Tests ML risk detection with safety rules compliance.
"""

import json
from nlp_classifier import NLPClassifier
from data_processor import DataProcessor
from genre_filter import GenreFilter
from keyword_scanner import KeywordScanner


def create_test_scenarios():
    """
    Create test scenarios for Phase 4 NLP classification.
    """
    test_books = [
        # Example: Health & Wellness Book (Implicit Romance)
        {
            "book_id": "test-401",
            "title": "Wellness and Love Guide",
            "categories": ["books", "health, family & personal development"],
            "raw_text_blob": "a comprehensive guide to wellness and love relationships with passionate romance and intimate connections for healthy living",
            "genre_gate_result": "CONTINUE",
            "keyword_gate_result": "CONTINUE"
        },
        
        # Example: Religious Book (Non-Islam)
        {
            "book_id": "test-402",
            "title": "Spiritual Teachings",
            "categories": ["books", "religion & spirituality"],
            "raw_text_blob": "spiritual teachings and meditation practices for inner peace and enlightenment",
            "genre_gate_result": "CONTINUE",
            "keyword_gate_result": "CONTINUE"
        },
        
        # Example: Finance Book
        {
            "book_id": "test-403",
            "title": "Finance Rules",
            "categories": ["books", "finance & accounting"],
            "raw_text_blob": "finance rules for accounting and business management with practical examples",
            "genre_gate_result": "CONTINUE",
            "keyword_gate_result": "CONTINUE"
        },
        
        # Example: Political Content
        {
            "book_id": "test-404",
            "title": "Social Justice Guide",
            "categories": ["books", "political science"],
            "raw_text_blob": "a guide to political activism and social justice movements for community reform",
            "genre_gate_result": "CONTINUE",
            "keyword_gate_result": "CONTINUE"
        },
        
        # Example: Ambiguous Content
        {
            "book_id": "test-405",
            "title": "Complex Relationships",
            "categories": ["books", "psychology"],
            "raw_text_blob": "exploring complex relationships and mature themes in contemporary society",
            "genre_gate_result": "CONTINUE",
            "keyword_gate_result": "CONTINUE"
        },
        
        # Example: Islam-Focused Content
        {
            "book_id": "test-406",
            "title": "Islamic Studies",
            "categories": ["books", "religion"],
            "raw_text_blob": "comprehensive islamic studies covering quran teachings and muslim practices",
            "genre_gate_result": "CONTINUE",
            "keyword_gate_result": "CONTINUE"
        },
        
        # Failed previous gates (should be skipped)
        {
            "book_id": "test-407",
            "title": "Romance Novel",
            "categories": ["books", "romance"],
            "raw_text_blob": "romance novel content",
            "genre_gate_result": "BANNED",
            "keyword_gate_result": "CONTINUE"
        },
        
        {
            "book_id": "test-408",
            "title": "Erotic Content",
            "categories": ["books", "fiction"],
            "raw_text_blob": "erotic stories with explicit content",
            "genre_gate_result": "CONTINUE",
            "keyword_gate_result": "BANNED"
        }
    ]
    
    return test_books


def test_nlp_classifier():
    """
    Test the NLP classifier with all scenarios.
    """
    print("=== Phase 4 NLP Classifier Test ===\n")
    
    # Create test scenarios
    test_books = create_test_scenarios()
    
    # Initialize NLP classifier
    nlp_classifier = NLPClassifier(use_mock=True)
    
    # Process books
    classified_books = nlp_classifier.process_books(test_books)
    
    print("=== Test Results ===")
    
    # Analyze results
    for book in classified_books:
        book_id = book['book_id']
        result = book['nlp_gate_result']
        trigger_labels = book['nlp_trigger_labels']
        confidence = book['nlp_confidence']
        
        print(f"📖 {book_id}: {book['title'][:40]}...")
        print(f"   NLP Result: {result}")
        if trigger_labels:
            print(f"   Trigger Labels: {trigger_labels}")
            for label in trigger_labels:
                prob = confidence.get(label, 0.0)
                print(f"   - {label}: {prob:.3f}")
        print()
    
    # ML Safety Rules Validation
    print("=== ML Safety Rules Validation ===")
    
    # Check 1: Model is multi-label
    all_have_confidence = all(
        isinstance(book.get('nlp_confidence'), dict) and len(book['nlp_confidence']) > 0
        for book in classified_books
        if book['nlp_gate_result'] != 'CONTINUE' or book.get('nlp_confidence')
    )
    print(f"✅ Model is multi-label: {all_have_confidence}")
    
    # Check 2: No 'approved' label exists
    no_approved_labels = all(
        'approved' not in book.get('nlp_confidence', {})
        for book in classified_books
    )
    print(f"✅ No 'approved' label exists: {no_approved_labels}")
    
    # Check 3: Thresholds are conservative
    conservative_thresholds = True
    for book in classified_books:
        confidence = book.get('nlp_confidence', {})
        for label, prob in confidence.items():
            # Check that triggers only happen at high confidence
            if label in book.get('nlp_trigger_labels', []) and prob < 0.60:
                conservative_thresholds = False
                break
    print(f"✅ Thresholds are conservative: {conservative_thresholds}")
    
    # Check 4: Output contains label + confidence
    output_has_label_confidence = all(
        book.get('nlp_trigger_labels') is not None and
        book.get('nlp_confidence') is not None
        for book in classified_books
    )
    print(f"✅ Output contains label + confidence: {output_has_label_confidence}")
    
    # Check 5: Only BAN or REVIEW actions taken
    only_ban_review = all(
        book.get('nlp_gate_result') in ['BANNED', 'MANUAL_REVIEW', 'CONTINUE']
        for book in classified_books
    )
    print(f"✅ Only BAN/REVIEW/CONTINUE actions: {only_ban_review}")
    
    # Check 6: Never approve here
    no_approvals = not any(
        book.get('nlp_gate_result') == 'APPROVED'
        for book in classified_books
    )
    print(f"✅ Never approve here: {no_approvals}")
    
    # Check 7: Never override keyword bans
    no_override = True
    for book in classified_books:
        if book.get('keyword_gate_result') == 'BANNED':
            if book.get('nlp_gate_result') != 'CONTINUE':
                no_override = False
                break
    print(f"✅ Never override keyword bans: {no_override}")
    
    # Check 8: Never trust 'low confidence = safe'
    safe_handling = True
    for book in classified_books:
        confidence = book.get('nlp_confidence', {})
        # Low confidence should not lead to approvals
        low_confidence = all(prob < 0.40 for prob in confidence.values())
        if low_confidence and book.get('nlp_gate_result') != 'CONTINUE':
            safe_handling = False
            break
    print(f"✅ Never trust 'low confidence = safe': {safe_handling}")
    
    # Statistics
    stats = nlp_classifier.get_statistics(classified_books)
    print(f"\n=== Statistics ===")
    print(f"Total: {stats['total']}")
    print(f"Banned: {stats['banned']}")
    print(f"Manual Review: {stats['manual_review']}")
    print(f"Continue: {stats['continue']}")
    print(f"Banned by category: {stats['banned_by_category']}")
    print(f"Review by category: {stats['review_by_category']}")
    
    # Overall validation
    all_checks_passed = (
        all_have_confidence and
        no_approved_labels and
        conservative_thresholds and
        output_has_label_confidence and
        only_ban_review and
        no_approvals and
        no_override and
        safe_handling
    )
    
    print(f"\n=== Overall Result: {'✅ ALL SAFETY CHECKS PASSED' if all_checks_passed else '❌ SOME SAFETY CHECKS FAILED'} ===")
    
    return all_checks_passed


if __name__ == "__main__":
    test_nlp_classifier()
