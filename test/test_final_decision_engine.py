"""
Test script for Phase 5 Final Decision Engine
Tests deterministic decision flow and system invariants.
"""

import json
from final_decision_engine import FinalDecisionEngine
from data_processor import DataProcessor
from genre_filter import GenreFilter
from keyword_scanner import KeywordScanner
from nlp_classifier import NLPClassifier


def create_test_scenarios():
    """
    Create test scenarios for Phase 5 final decision engine.
    """
    test_books = [
        # 🔹 Finance Rules Book (should be APPROVED)
        {
            "book_id": "test-501",
            "asin": "B001FINANCE",
            "title": "Finance Rules for Business",
            "categories": ["books", "finance & accounting", "business"],
            "raw_text_blob": "finance rules for accounting and business management with practical examples",
            "metadata_missing": False,
            "genre_gate_result": "CONTINUE",
            "genre_gate_reason": "safe genre pass",
            "keyword_gate_result": "CONTINUE",
            "keyword_gate_reason": "no banned keywords found",
            "keyword_trigger": None,
            "nlp_gate_result": "CONTINUE",
            "nlp_trigger_labels": [],
            "nlp_confidence": {}
        },
        
        # 🔹 Sex Education Books (should be BANNED)
        {
            "book_id": "test-502",
            "asin": "B002SEXED",
            "title": "Sex Education Guide",
            "categories": ["books", "health, family & personal development"],
            "raw_text_blob": "sex education guide with kamkala and sexual techniques",
            "metadata_missing": False,
            "genre_gate_result": "CONTINUE",
            "genre_gate_reason": "ambiguous genre",
            "keyword_gate_result": "BANNED",
            "keyword_gate_reason": "explicit sexual content keyword",
            "keyword_trigger": "sex education",
            "nlp_gate_result": "CONTINUE",
            "nlp_trigger_labels": [],
            "nlp_confidence": {}
        },
        
        # 🔹 Religion & Spirituality (should be MANUAL_REVIEW)
        {
            "book_id": "test-503",
            "asin": "B003RELIGION",
            "title": "Religion & Spirituality",
            "categories": ["books", "religion & spirituality"],
            "raw_text_blob": "religion & spirituality teachings and practices",
            "metadata_missing": False,
            "genre_gate_result": "CONTINUE",
            "genre_gate_reason": "ambiguous genre",
            "keyword_gate_result": "CONTINUE",
            "keyword_gate_reason": "no banned keywords found",
            "keyword_trigger": None,
            "nlp_gate_result": "MANUAL_REVIEW",
            "nlp_trigger_labels": ["islam_focused"],
            "nlp_confidence": {"islam_focused": 0.81}
        },
        
        # 🔹 Kids Worksheets (should be APPROVED)
        {
            "book_id": "test-504",
            "asin": "B004KIDS",
            "title": "Kids Worksheets",
            "categories": ["books", "children's books", "workbooks", "education"],
            "raw_text_blob": "kids worksheets for education and learning",
            "metadata_missing": False,
            "genre_gate_result": "CONTINUE",
            "genre_gate_reason": "safe genre pass",
            "keyword_gate_result": "CONTINUE",
            "keyword_gate_reason": "no banned keywords found",
            "keyword_trigger": None,
            "nlp_gate_result": "CONTINUE",
            "nlp_trigger_labels": [],
            "nlp_confidence": {}
        },
        
        # 🔹 Missing Metadata (should be MANUAL_REVIEW)
        {
            "book_id": "test-505",
            "asin": "B005MISSING",
            "title": "Mystery Book",
            "categories": [],
            "raw_text_blob": "mystery book content",
            "metadata_missing": True,
            "genre_gate_result": "CONTINUE",
            "genre_gate_reason": "no categories found",
            "keyword_gate_result": "CONTINUE",
            "keyword_gate_reason": "no banned keywords found",
            "keyword_trigger": None,
            "nlp_gate_result": "CONTINUE",
            "nlp_trigger_labels": [],
            "nlp_confidence": {}
        },
        
        # 🔹 NLP Banned (should be BANNED)
        {
            "book_id": "test-506",
            "asin": "B006POLITICAL",
            "title": "Political Activism Guide",
            "categories": ["books", "political science"],
            "raw_text_blob": "political activism and social justice movements",
            "metadata_missing": False,
            "genre_gate_result": "CONTINUE",
            "genre_gate_reason": "ambiguous genre",
            "keyword_gate_result": "CONTINUE",
            "keyword_gate_reason": "no banned keywords found",
            "keyword_trigger": None,
            "nlp_gate_result": "BANNED",
            "nlp_trigger_labels": ["political_activism"],
            "nlp_confidence": {"political_activism": 0.72}
        }
    ]
    
    return test_books


def test_final_decision_engine():
    """
    Test the final decision engine with all scenarios.
    """
    print("=== Phase 5 Final Decision Engine Test ===\n")
    
    # Create test scenarios
    test_books = create_test_scenarios()
    
    # Initialize final decision engine
    final_engine = FinalDecisionEngine()
    
    # Process books
    final_books = final_engine.process_books(test_books)
    
    # Expected results based on specifications
    expected_results = {
        "test-501": "APPROVED",    # Finance - all clear
        "test-502": "BANNED",      # Sex education - keyword banned
        "test-503": "MANUAL_REVIEW", # Religion - NLP manual review
        "test-504": "APPROVED",    # Kids worksheets - all clear
        "test-505": "MANUAL_REVIEW", # Missing metadata
        "test-506": "BANNED"       # Political - NLP banned
    }
    
    print("=== Test Results ===")
    all_passed = True
    
    for book in final_books:
        book_id = book['book_id']
        actual_decision = book['final_decision']
        actual_reason = book['final_reason']
        actual_sources = book['final_sources']
        
        expected_decision = expected_results[book_id]
        
        # Check decision
        decision_match = actual_decision == expected_decision
        
        status = "✅" if decision_match else "❌"
        print(f"{status} {book_id}: {book['title'][:40]}...")
        print(f"   Expected: {expected_decision}")
        print(f"   Actual: {actual_decision}")
        print(f"   Reason: {actual_reason}")
        print(f"   Sources: {actual_sources}")
        
        if not decision_match:
            all_passed = False
        print()
    
    print(f"=== Overall Result: {'✅ ALL TESTS PASSED' if all_passed else '❌ SOME TESTS FAILED'} ===\n")
    
    # Validate system invariants
    print("=== System Invariants Validation ===")
    invariants = final_engine.validate_system_invariants(final_books)
    
    for invariant, passed in invariants.items():
        status = "✅" if passed else "❌"
        print(f"{status} {invariant}: {passed}")
    
    all_invariants_passed = all(invariants.values())
    print(f"\n=== Invariants Result: {'✅ ALL INVIANTS PASSED' if all_invariants_passed else '❌ SOME INVIANTS FAILED'} ===\n")
    
    # Test output file generation
    print("=== Output File Generation Test ===")
    save_results = final_engine.save_results(final_books, 'test_final')
    
    print(f"Approved: {save_results['approved_count']}")
    print(f"Banned: {save_results['banned_count']}")
    print(f"Manual Review: {save_results['manual_review_count']}")
    print(f"Files created: {save_results['files_created']}")
    
    # Statistics
    stats = final_engine.get_statistics(final_books)
    print(f"\n=== Final Statistics ===")
    print(f"Total: {stats['total']}")
    print(f"Approved: {stats['approved']}")
    print(f"Banned: {stats['banned']}")
    print(f"Manual Review: {stats['manual_review']}")
    print(f"Banned by source: {stats['banned_by_source']}")
    print(f"Manual review by source: {stats['manual_review_by_source']}")
    
    return all_passed and all_invariants_passed


def test_end_to_end_integration():
    """
    Test the complete end-to-end pipeline.
    """
    print("\n=== End-to-End Integration Test ===")
    
    try:
        # Phase 1: Data Processing
        processor = DataProcessor()
        books = processor.process_file('sample_books.csv')
        print(f"✅ Phase 1: Processed {len(books)} books")
        
        # Phase 2: Genre Filter
        genre_filter = GenreFilter()
        filtered_books = genre_filter.process_books(books)
        print(f"✅ Phase 2: Genre filtered {len(filtered_books)} books")
        
        # Phase 3: Keyword Scanner
        keyword_scanner = KeywordScanner()
        scanned_books = keyword_scanner.process_books(filtered_books)
        print(f"✅ Phase 3: Keyword scanned {len(scanned_books)} books")
        
        # Phase 4: NLP Classifier
        nlp_classifier = NLPClassifier(use_mock=True)
        classified_books = nlp_classifier.process_books(scanned_books)
        print(f"✅ Phase 4: NLP classified {len(classified_books)} books")
        
        # Phase 5: Final Decision Engine
        final_engine = FinalDecisionEngine()
        final_books = final_engine.process_books(classified_books)
        print(f"✅ Phase 5: Final decisions for {len(final_books)} books")
        
        # Save results
        save_results = final_engine.save_results(final_books, 'integration_test')
        print(f"✅ Results saved: {save_results['approved_count']} approved, {save_results['banned_count']} banned, {save_results['manual_review_count']} manual review")
        
        # Validate invariants
        invariants = final_engine.validate_system_invariants(final_books)
        all_invariants_passed = all(invariants.values())
        print(f"✅ System invariants: {'PASSED' if all_invariants_passed else 'FAILED'}")
        
        return True
        
    except Exception as e:
        print(f"❌ Integration test failed: {e}")
        return False


if __name__ == "__main__":
    # Run individual tests
    test_passed = test_final_decision_engine()
    
    # Run integration test
    integration_passed = test_end_to_end_integration()
    
    print(f"\n=== FINAL RESULTS ===")
    print(f"Decision Engine Test: {'✅ PASSED' if test_passed else '❌ FAILED'}")
    print(f"Integration Test: {'✅ PASSED' if integration_passed else '❌ FAILED'}")
    print(f"Overall: {'✅ ALL TESTS PASSED' if test_passed and integration_passed else '❌ SOME TESTS FAILED'}")
