"""
Phase 2: Genre Filter (Rule-Based Hard Gate)
Content Compliance Screening Engine

This module implements fast, deterministic genre-based filtering.
Never approves anything - only BANS or CONTINUES to next phase.
"""

import re
from typing import List, Dict, Any


class GenreFilter:
    """
    Rule-based genre filtering that operates as a hard gate.
    Fast, deterministic, and explainable.
    """
    
    def __init__(self):
        # 🚫 HARD-BANNED CATEGORIES (Immediate BAN)
        self.HARD_BANNED_CATEGORIES = {
            'romance',
            'romantic fiction',
            'romantic comedy',
            'love stories',
            'lgbt fiction',
            'gay fiction',
            'queer fiction',
            'erotica',
            'adult romance',
            'holiday romance'
        }
        
        # ✅ CLEARLY SAFE CATEGORIES (Pass Through)
        self.CLEARLY_SAFE_CATEGORIES = {
            'books',
            'school books',
            'textbooks',
            'study guides',
            'workbooks',
            'exam preparation',
            'finance & accounting',
            'economics',
            'science',
            'history',
            'philosophy',
            'biography',
            'children\'s books',
            'kids worksheets',
            'education',
            'cbse',
            'icwa'
        }
    
    def normalize_category(self, category: str) -> str:
        """
        Normalize categories mechanically only.
        - lowercase
        - strip spaces
        - keep original wording
        - no synonym expansion
        """
        if not category:
            return ""
        
        # Convert to lowercase
        normalized = category.lower()
        
        # Strip leading/trailing spaces
        normalized = normalized.strip()
        
        # Collapse multiple spaces to single space
        normalized = re.sub(r'\s+', ' ', normalized)
        
        return normalized
    
    def is_hard_banned(self, normalized_category: str) -> bool:
        """
        Check if category is in hard-banned list.
        """
        return normalized_category in self.HARD_BANNED_CATEGORIES
    
    def is_clearly_safe(self, normalized_category: str) -> bool:
        """
        Check if category is in clearly safe list.
        """
        return normalized_category in self.CLEARLY_SAFE_CATEGORIES
    
    def evaluate_book(self, book: Dict[str, Any]) -> Dict[str, Any]:
        """
        Apply Phase 2 genre filter to a single book.
        
        Logic:
        IF category ∈ HARD_BANNED:
            decision = BANNED
            reason = "banned genre category"
        ELSE IF ALL categories ∈ CLEARLY_SAFE:
            decision = CONTINUE
            reason = "safe genre pass"
        ELSE:
            decision = CONTINUE
            reason = "ambiguous genre"
        """
        categories = book.get('categories', [])
        
        if not categories:
            # No categories means ambiguous - continue to next phase
            return {
                'genre_gate_result': 'CONTINUE',
                'genre_gate_reason': 'no categories found'
            }
        
        # Normalize all categories
        normalized_categories = [self.normalize_category(cat) for cat in categories]
        
        # Check for ANY hard-banned category
        for cat in normalized_categories:
            if self.is_hard_banned(cat):
                return {
                    'genre_gate_result': 'BANNED',
                    'genre_gate_reason': f'banned genre category: {cat}'
                }
        
        # Check if ALL categories are clearly safe
        all_safe = all(self.is_clearly_safe(cat) for cat in normalized_categories)
        
        if all_safe:
            return {
                'genre_gate_result': 'CONTINUE',
                'genre_gate_reason': 'safe genre pass'
            }
        else:
            return {
                'genre_gate_result': 'CONTINUE',
                'genre_gate_reason': 'ambiguous genre'
            }
    
    def process_books(self, books: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Apply Phase 2 genre filter to all books.
        """
        processed_books = []
        
        for book in books:
            # Evaluate the book
            genre_result = self.evaluate_book(book)
            
            # Add genre filter results to the book
            book['genre_gate_result'] = genre_result['genre_gate_result']
            book['genre_gate_reason'] = genre_result['genre_gate_reason']
            
            processed_books.append(book)
        
        return processed_books
    
    def get_statistics(self, books: List[Dict[str, Any]]) -> Dict[str, int]:
        """
        Get statistics about genre filter results.
        """
        stats = {
            'total': len(books),
            'banned': 0,
            'continue_safe': 0,
            'continue_ambiguous': 0
        }
        
        for book in books:
            result = book.get('genre_gate_result', 'UNKNOWN')
            reason = book.get('genre_gate_reason', '')
            
            if result == 'BANNED':
                stats['banned'] += 1
            elif result == 'CONTINUE':
                if 'safe genre pass' in reason:
                    stats['continue_safe'] += 1
                else:
                    stats['continue_ambiguous'] += 1
        
        return stats


if __name__ == "__main__":
    # Example usage
    from data_processor import DataProcessor
    
    # Load processed data from Phase 1
    processor = DataProcessor()
    books = processor.process_file('sample_books.csv')
    
    # Apply Phase 2 genre filter
    genre_filter = GenreFilter()
    filtered_books = genre_filter.process_books(books)
    
    # Print results
    print("=== Phase 2 Genre Filter Results ===")
    for book in filtered_books:
        print(f"Book: {book['title'][:50]}...")
        print(f"Categories: {book['categories']}")
        print(f"Result: {book['genre_gate_result']}")
        print(f"Reason: {book['genre_gate_reason']}")
        print("---")
    
    # Print statistics
    stats = genre_filter.get_statistics(filtered_books)
    print(f"\n=== Statistics ===")
    print(f"Total: {stats['total']}")
    print(f"Banned: {stats['banned']}")
    print(f"Continue (Safe): {stats['continue_safe']}")
    print(f"Continue (Ambiguous): {stats['continue_ambiguous']}")
