"""
Phase 5: Final Decision Engine (Deterministic Brain)
Content Compliance Screening Engine

This phase combines outputs from all previous phases to produce
ONE final decision per book. Pure rules, no ML, no interpretation.
"""

import pandas as pd
from typing import List, Dict, Any, Tuple
import json


class FinalDecisionEngine:
    """
    Deterministic final decision engine that combines all phase outputs.
    Zero-tolerance enforcement with full auditability.
    """
    
    def __init__(self):
        # Define the strict decision flow order
        self.DECISION_PRIORITY = [
            'keyword_gate_result',  # Priority 1: Keyword bans
            'nlp_gate_result',      # Priority 2: NLP bans
            'keyword_gate_result',  # Priority 3: Keyword manual review
            'nlp_gate_result',      # Priority 4: NLP manual review
            'metadata_missing'      # Priority 5: Missing metadata
        ]
    
    def make_final_decision(self, book: Dict[str, Any]) -> Dict[str, Any]:
        """
        Apply strict final decision flow.
        
        Decision Logic:
        1. If keyword_gate_result == BANNED → FINAL = BANNED
        2. Else if nlp_gate_result == BANNED → FINAL = BANNED
        3. Else if keyword_gate_result == MANUAL_REVIEW → FINAL = MANUAL_REVIEW
        4. Else if nlp_gate_result == MANUAL_REVIEW → FINAL = MANUAL_REVIEW
        5. Else if metadata_missing == true → FINAL = MANUAL_REVIEW
        6. Else → FINAL = APPROVED
        """
        keyword_result = book.get('keyword_gate_result', 'CONTINUE')
        nlp_result = book.get('nlp_gate_result', 'CONTINUE')
        metadata_missing = book.get('metadata_missing', False)
        
        # Apply strict decision flow
        if keyword_result == 'BANNED':
            decision = 'BANNED'
            reason = f"banned by keyword scan: {book.get('keyword_gate_reason', 'unknown')}"
            sources = ['keyword_scan']
            
        elif nlp_result == 'BANNED':
            decision = 'BANNED'
            reason = f"banned by nlp classifier: {book.get('nlp_trigger_labels', [])}"
            sources = ['nlp_classifier']
            
        elif keyword_result == 'MANUAL_REVIEW':
            decision = 'MANUAL_REVIEW'
            reason = f"manual review required by keyword scan: {book.get('keyword_gate_reason', 'unknown')}"
            sources = ['keyword_scan']
            
        elif nlp_result == 'MANUAL_REVIEW':
            decision = 'MANUAL_REVIEW'
            reason = f"manual review required by nlp classifier: {book.get('nlp_trigger_labels', [])}"
            sources = ['nlp_classifier']
            
        elif metadata_missing:
            decision = 'MANUAL_REVIEW'
            reason = "manual review required: missing metadata"
            sources = ['metadata_check']
            
        else:
            decision = 'APPROVED'
            reason = "no banned or ambiguous signals detected"
            sources = ['genre_filter', 'keyword_scan', 'nlp_classifier']
        
        return {
            'final_decision': decision,
            'final_reason': reason,
            'final_sources': sources
        }
    
    def process_books(self, books: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Process all books through final decision engine.
        """
        processed_books = []
        
        for book in books:
            # Make final decision
            final_result = self.make_final_decision(book)
            
            # Add final decision fields to book
            book['final_decision'] = final_result['final_decision']
            book['final_reason'] = final_result['final_reason']
            book['final_sources'] = final_result['final_sources']
            
            processed_books.append(book)
        
        return processed_books
    
    def split_results(self, books: List[Dict[str, Any]]) -> Tuple[List[Dict], List[Dict], List[Dict]]:
        """
        Split books into three categories based on final decision.
        Returns (approved, banned, manual_review).
        """
        approved = []
        banned = []
        manual_review = []
        
        for book in books:
            decision = book.get('final_decision', 'UNKNOWN')
            
            if decision == 'APPROVED':
                approved.append(book)
            elif decision == 'BANNED':
                banned.append(book)
            elif decision == 'MANUAL_REVIEW':
                manual_review.append(book)
            else:
                # Unknown decision - send to manual review for safety
                manual_review.append(book)
        
        return approved, banned, manual_review
    
    def create_output_dataframe(self, books: List[Dict[str, Any]]) -> pd.DataFrame:
        """
        Create output DataFrame with required fields.
        """
        output_data = []
        
        for book in books:
            output_data.append({
                'book_id': book.get('book_id', ''),
                'asin': book.get('asin', ''),
                'title': book.get('title', ''),
                'final_decision': book.get('final_decision', ''),
                'final_reason': book.get('final_reason', ''),
                'final_sources': ', '.join(book.get('final_sources', []))
            })
        
        return pd.DataFrame(output_data)
    
    def save_results(self, books: List[Dict[str, Any]], output_prefix: str = '../output/final_results'):
        """
        Save results to three separate CSV files.
        """
        # Split results
        approved, banned, manual_review = self.split_results(books)
        
        # Create DataFrames
        approved_df = self.create_output_dataframe(approved)
        banned_df = self.create_output_dataframe(banned)
        manual_review_df = self.create_output_dataframe(manual_review)
        
        # Save to CSV files
        approved_df.to_csv(f'{output_prefix}_approved_books.csv', index=False)
        banned_df.to_csv(f'{output_prefix}_banned_books.csv', index=False)
        manual_review_df.to_csv(f'{output_prefix}_manual_review_queue.csv', index=False)
        
        # Save detailed results to JSON
        detailed_results = {
            'approved': approved,
            'banned': banned,
            'manual_review': manual_review,
            'statistics': self.get_statistics(books)
        }
        
        with open(f'{output_prefix}_detailed_results.json', 'w', encoding='utf-8') as f:
            json.dump(detailed_results, f, ensure_ascii=False, indent=2)
        
        return {
            'approved_count': len(approved),
            'banned_count': len(banned),
            'manual_review_count': len(manual_review),
            'files_created': [
                f'{output_prefix}_approved_books.csv',
                f'{output_prefix}_banned_books.csv',
                f'{output_prefix}_manual_review_queue.csv',
                f'{output_prefix}_detailed_results.json'
            ]
        }
    
    def get_statistics(self, books: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Get comprehensive statistics about final decisions.
        """
        stats = {
            'total': len(books),
            'approved': 0,
            'banned': 0,
            'manual_review': 0,
            'banned_by_source': {
                'keyword_scan': 0,
                'nlp_classifier': 0
            },
            'manual_review_by_source': {
                'keyword_scan': 0,
                'nlp_classifier': 0,
                'metadata_check': 0
            }
        }
        
        for book in books:
            decision = book.get('final_decision', 'UNKNOWN')
            sources = book.get('final_sources', [])
            
            if decision == 'APPROVED':
                stats['approved'] += 1
            elif decision == 'BANNED':
                stats['banned'] += 1
                for source in sources:
                    if source in stats['banned_by_source']:
                        stats['banned_by_source'][source] += 1
            elif decision == 'MANUAL_REVIEW':
                stats['manual_review'] += 1
                for source in sources:
                    if source in stats['manual_review_by_source']:
                        stats['manual_review_by_source'][source] += 1
        
        return stats
    
    def validate_system_invariants(self, books: List[Dict[str, Any]]) -> Dict[str, bool]:
        """
        Validate system-wide invariants to ensure safety.
        """
        invariants = {
            'no_conditional_approvals': True,
            'no_probably_safe': True,
            'all_decisions_have_reasons': True,
            'all_decisions_have_sources': True,
            'approved_passed_all_phases': True,
            'no_banned_overrides': True
        }
        
        for book in books:
            decision = book.get('final_decision', '')
            reason = book.get('final_reason', '')
            sources = book.get('final_sources', [])
            
            # Check 1: No conditional approvals
            if decision in ['CONDITIONAL_APPROVED', 'PROBABLY_SAFE']:
                invariants['no_conditional_approvals'] = False
            
            # Check 2: No probably safe decisions
            if 'PROBABLY' in decision or 'LIKELY' in decision:
                invariants['no_probably_safe'] = False
            
            # Check 3: All decisions have reasons
            if not reason or reason.strip() == '':
                invariants['all_decisions_have_reasons'] = False
            
            # Check 4: All decisions have sources
            if not sources:
                invariants['all_decisions_have_sources'] = False
            
            # Check 5: Approved books passed all phases
            if decision == 'APPROVED':
                genre_result = book.get('genre_gate_result', '')
                keyword_result = book.get('keyword_gate_result', '')
                nlp_result = book.get('nlp_gate_result', '')
                metadata_missing = book.get('metadata_missing', True)
                
                if (genre_result != 'CONTINUE' or 
                    keyword_result != 'CONTINUE' or 
                    nlp_result != 'CONTINUE' or 
                    metadata_missing):
                    invariants['approved_passed_all_phases'] = False
            
            # Check 6: No banned overrides
            if decision == 'BANNED':
                keyword_result = book.get('keyword_gate_result', '')
                nlp_result = book.get('nlp_gate_result', '')
                
                if keyword_result != 'BANNED' and nlp_result != 'BANNED':
                    invariants['no_banned_overrides'] = False
        
        return invariants


if __name__ == "__main__":
    # Example usage - full pipeline
    from data_processor import DataProcessor
    from genre_filter import GenreFilter
    from keyword_scanner import KeywordScanner
    from nlp_classifier import NLPClassifier
    
    print("=== Full Pipeline Test ===")
    
    # Phase 1: Data Processing
    processor = DataProcessor()
    books = processor.process_file('../data/sample_books.csv')
    print(f"Phase 1: Processed {len(books)} books")
    
    # Phase 2: Genre Filter
    genre_filter = GenreFilter()
    filtered_books = genre_filter.process_books(books)
    print(f"Phase 2: Genre filtered {len(filtered_books)} books")
    
    # Phase 3: Keyword Scanner
    keyword_scanner = KeywordScanner()
    scanned_books = keyword_scanner.process_books(filtered_books)
    print(f"Phase 3: Keyword scanned {len(scanned_books)} books")
    
    # Phase 4: NLP Classifier
    nlp_classifier = NLPClassifier(use_mock=True)
    classified_books = nlp_classifier.process_books(scanned_books)
    print(f"Phase 4: NLP classified {len(classified_books)} books")
    
    # Phase 5: Final Decision Engine
    final_engine = FinalDecisionEngine()
    final_books = final_engine.process_books(classified_books)
    print(f"Phase 5: Final decisions for {len(final_books)} books")
    
    # Save results
    save_results = final_engine.save_results(final_books)
    print(f"\n=== Results Saved ===")
    print(f"Approved: {save_results['approved_count']}")
    print(f"Banned: {save_results['banned_count']}")
    print(f"Manual Review: {save_results['manual_review_count']}")
    print(f"Files created: {save_results['files_created']}")
    
    # Validate invariants
    invariants = final_engine.validate_system_invariants(final_books)
    print(f"\n=== System Invariants ===")
    for invariant, passed in invariants.items():
        status = "✅" if passed else "❌"
        print(f"{status} {invariant}: {passed}")
    
    # Statistics
    stats = final_engine.get_statistics(final_books)
    print(f"\n=== Final Statistics ===")
    print(f"Total: {stats['total']}")
    print(f"Approved: {stats['approved']}")
    print(f"Banned: {stats['banned']}")
    print(f"Manual Review: {stats['manual_review']}")
    print(f"Banned by source: {stats['banned_by_source']}")
    print(f"Manual review by source: {stats['manual_review_by_source']}")
