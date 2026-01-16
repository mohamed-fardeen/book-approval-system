"""
Test script for Phase 3 Keyword Scanner
Tests zero-tolerance enforcement with all specified scenarios.
"""

import json
from keyword_scanner import KeywordScanner
from data_processor import DataProcessor
from genre_filter import GenreFilter


def create_test_scenarios():
    """
    Create test scenarios matching Phase 3 specifications.
    """
    test_books = [
        # 🔹 Sample: Sex Education Book (should be banned)
        {
            "book_id": "test-301",
            "title": "Sex Education Guide",
            "categories": ["books", "health, family & personal development"],
            "raw_text_blob": "set of 2 books on sex education books in hindi सेक्स एजुकेशन sawan presets the books on sex tonic and kamkala",
            "genre_gate_result": "CONTINUE"
        },
        
        # 🔹 Sample: Finance Rules Book (should continue)
        {
            "book_id": "test-302",
            "title": "Finance Rules",
            "categories": ["books", "finance & accounting"],
            "raw_text_blob": "finance rules for accounting and business management",
            "genre_gate_result": "CONTINUE"
        },
        
        # 🔹 Sample: Religion & Spirituality (should continue)
        {
            "book_id": "test-303",
            "title": "Religion & Spirituality",
            "categories": ["books", "religion & spirituality"],
            "raw_text_blob": "religion & spirituality teachings and practices",
            "genre_gate_result": "CONTINUE"
        },
        
        # 🚫 LGBT Content (should be banned)
        {
            "book_id": "test-304",
            "title": "LGBT Stories",
            "categories": ["books", "fiction"],
            "raw_text_blob": "collection of gay and lesbian stories about same-sex relationships",
            "genre_gate_result": "CONTINUE"
        },
        
        # 🚫 Explicit Sexual Content (should be banned)
        {
            "book_id": "test-305",
            "title": "Erotic Stories",
            "categories": ["books", "fiction"],
            "raw_text_blob": "steamy and spicy erotica with explicit sexual techniques",
            "genre_gate_result": "CONTINUE"
        },
        
        # 🚫 Romance-Primary (should be banned)
        {
            "book_id": "test-306",
            "title": "Love Story",
            "categories": ["books", "romantic comedy"],
            "raw_text_blob": "enemies to lovers romance with passionate romance and slow burn romance",
            "genre_gate_result": "CONTINUE"
        },
        
        # 🚫 Haram Topics (should be banned)
        {
            "book_id": "test-307",
            "title": "Astrology Guide",
            "categories": ["books", "spirituality"],
            "raw_text_blob": "astrology and horoscope guide with zodiac and tarot divination",
            "genre_gate_result": "CONTINUE"
        },
        
        # 🕌 Islam-Focused (should be manual review)
        {
            "book_id": "test-308",
            "title": "Quran Study",
            "categories": ["books", "religion"],
            "raw_text_blob": "study of quran and hadith with tafsir and fiqh explanations",
            "genre_gate_result": "CONTINUE"
        },
        
        # ⚠️ Ambiguity Triggers (should be manual review)
        {
            "book_id": "test-309",
            "title": "Complex Novel",
            "categories": ["books", "fiction"],
            "raw_text_blob": "a novel with mature themes and complex relationships with romantic tension",
            "genre_gate_result": "CONTINUE"
        },
        
        # Failed genre gate (should be skipped)
        {
            "book_id": "test-310",
            "title": "Romance Novel",
            "categories": ["books", "romance"],
            "raw_text_blob": "romance novel content",
            "genre_gate_result": "BANNED"
        }
    ]
    
    return test_books


def test_keyword_scanner():
    """
    Test the keyword scanner with all scenarios.
    """
    print("=== Phase 3 Keyword Scanner Test ===\n")
    
    # Create test scenarios
    test_books = create_test_scenarios()
    
    # Initialize keyword scanner
    keyword_scanner = KeywordScanner()
    
    # Process books
    scanned_books = keyword_scanner.process_books(test_books)
    
    # Expected results based on specifications
    expected_results = {
        "test-301": ("BANNED", "explicit sexual content keyword"),  # sex education
        "test-302": ("CONTINUE", "no banned keywords found"),  # finance
        "test-303": ("CONTINUE", "no banned keywords found"),  # religion
        "test-304": ("BANNED", "lgbt keyword detected"),  # LGBT
        "test-305": ("BANNED", "explicit sexual content keyword"),  # explicit
        "test-306": ("BANNED", "romance-primary keyword"),  # romance
        "test-307": ("BANNED", "haram topic keyword"),  # haram
        "test-308": ("MANUAL_REVIEW", "islam-focused content"),  # Islam
        "test-309": ("MANUAL_REVIEW", "ambiguous content"),  # ambiguous
        "test-310": ("CONTINUE", "skipped - failed genre gate")  # failed genre gate
    }
    
    print("=== Test Results ===")
    all_passed = True
    
    for book in scanned_books:
        book_id = book['book_id']
        actual_result = book['keyword_gate_result']
        actual_reason = book['keyword_gate_reason']
        
        expected_result, expected_reason = expected_results[book_id]
        
        # Check result and reason
        result_match = actual_result == expected_result
        reason_match = expected_reason in actual_reason
        
        status = "✅" if (result_match and reason_match) else "❌"
        print(f"{status} {book_id}: {book['title'][:30]}...")
        print(f"   Expected: {expected_result} - {expected_reason}")
        print(f"   Actual: {actual_result} - {actual_reason}")
        if book['keyword_trigger']:
            print(f"   Trigger: {book['keyword_trigger']}")
        
        if not (result_match and reason_match):
            all_passed = False
        print()
    
    print(f"=== Overall Result: {'✅ ALL TESTS PASSED' if all_passed else '❌ SOME TESTS FAILED'} ===\n")
    
    # Zero-Tolerance Enforcement Validation
    print("=== Zero-Tolerance Enforcement Validation ===")
    
    # Check 1: LGBT words instantly banned
    lgbt_banned = any(
        book['keyword_gate_result'] == 'BANNED' and 'lgbt' in book['keyword_gate_reason']
        for book in scanned_books
    )
    print(f"✅ LGBT words instantly banned: {lgbt_banned}")
    
    # Check 2: Sex education & erotica banned
    explicit_banned = any(
        book['keyword_gate_result'] == 'BANNED' and 'explicit sexual' in book['keyword_gate_reason']
        for book in scanned_books
    )
    print(f"✅ Sex education & erotica banned: {explicit_banned}")
    
    # Check 3: Romance marketing banned
    romance_banned = any(
        book['keyword_gate_result'] == 'BANNED' and 'romance-primary' in book['keyword_gate_reason']
        for book in scanned_books
    )
    print(f"✅ Romance marketing banned: {romance_banned}")
    
    # Check 4: Islam-focused flagged only (manual review)
    islam_manual_review = any(
        book['keyword_gate_result'] == 'MANUAL_REVIEW' and 'islam-focused' in book['keyword_gate_reason']
        for book in scanned_books
    )
    print(f"✅ Islam-focused flagged only: {islam_manual_review}")
    
    # Check 5: Ambiguity sent to review
    ambiguity_manual_review = any(
        book['keyword_gate_result'] == 'MANUAL_REVIEW' and 'ambiguous' in book['keyword_gate_reason']
        for book in scanned_books
    )
    print(f"✅ Ambiguity sent to review: {ambiguity_manual_review}")
    
    # Check 6: All bans have explicit triggers logged
    all_bans_have_triggers = all(
        book['keyword_trigger'] is not None
        for book in scanned_books
        if book['keyword_gate_result'] == 'BANNED'
    )
    print(f"✅ All bans have explicit triggers: {all_bans_have_triggers}")
    
    # Check 7: No auto-approvals in keyword phase
    no_auto_approvals = not any(
        book['keyword_gate_result'] == 'APPROVED'
        for book in scanned_books
    )
    print(f"✅ No auto-approvals in keyword phase: {no_auto_approvals}")
    
    # Statistics
    stats = keyword_scanner.get_statistics(scanned_books)
    print(f"\n=== Statistics ===")
    print(f"Total: {stats['total']}")
    print(f"Banned: {stats['banned']}")
    print(f"Manual Review: {stats['manual_review']}")
    print(f"Continue: {stats['continue']}")
    print(f"Banned by category: {stats['banned_by_category']}")
    
    return all_passed and lgbt_banned and explicit_banned and romance_banned and islam_manual_review and ambiguity_manual_review and all_bans_have_triggers and no_auto_approvals


if __name__ == "__main__":
    test_keyword_scanner()
