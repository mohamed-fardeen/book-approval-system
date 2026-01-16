"""
Phase 3: Keyword Scan (Zero-Tolerance Core Layer)
Content Compliance Screening Engine

This phase enforces non-negotiable bans through keyword matching.
Most bans happen here, not in NLP. Zero-tolerance enforcement.
"""

import re
from typing import List, Dict, Any, Tuple, Optional


class KeywordScanner:
    """
    Zero-tolerance keyword scanning for absolute bans.
    Policy enforcement, not analysis.
    """
    
    def __init__(self):
        # 🚫 3.1 LGBT — ABSOLUTE BAN (ZERO TOLERANCE)
        self.LGBT_KEYWORDS = {
            'gay',
            'lesbian',
            'bisexual',
            'transgender',
            'queer',
            'lgbt',
            'lgbtq',
            'lgbtqia+',
            'same-sex',
            'same sex',
            'm/m',
            'f/f',
            'mlm',
            'wlw',
            'boyfriend boyfriend',
            'girlfriend girlfriend',
            'husband husband',
            'wife wife',
            'pride',
            'sapphic'
        }
        
        # 🚫 3.2 Explicit Sexual Content — ABSOLUTE BAN
        self.EXPLICIT_SEXUAL_KEYWORDS = {
            'explicit sex',
            'graphic sex',
            'erotica',
            'sexual techniques',
            'sex tonic',
            'sex manual',
            'kamasutra',
            'kamkala',
            'smut',
            'spicy',
            'steamy',
            'sizzling',
            'sexual positions',
            'pleasure',
            'orgasms',
            'orgasm',
            'lover',
            'sexual pleasure'
        }
        
        # 🚫 3.3 Romance-Primary — ABSOLUTE BAN
        self.ROMANCE_PRIMARY_KEYWORDS = {
            'rom-com',
            'romantic comedy',
            'love story',
            'passionate romance',
            'enemies to lovers',
            'friends to lovers',
            'fake dating',
            'grumpy sunshine',
            'slow burn romance',
            'swoony',
            'heart-warming romance',
            'holiday romance',
            'christmas romance',
            'romance',
            'romantically',
            'romantasy',
            'love',
            'searing romance',
            'off-the-charts romance',
            'epic romance',
            'heart-wrenching romance'
        }
        
        # 🚫 3.4 Haram Topics — ABSOLUTE BAN
        self.HARAM_TOPICS_KEYWORDS = {
            'astrology',
            'horoscope',
            'zodiac',
            'tarot',
            'divination',
            'fortune telling',
            'casino',
            'gambling',
            'betting',
            'alcohol culture',
            'wine tasting',
            'cia',
            'government',
            'intelligence',
            'espionage',
            'political science',
            'political',
            'cia in the 21st century'
        }
        
        # 🕌 3.5 Islam-Focused — MANUAL REVIEW ONLY
        self.ISLAM_FOCUSED_KEYWORDS = {
            'quran',
            'qur\'an',
            'hadith',
            'tafsir',
            'fiqh',
            'shariah',
            'islamic law',
            'prophet muhammad',
            'sahaba'
        }
        
        # ⚠️ 3.6 Ambiguity Triggers — MANUAL REVIEW
        self.AMBIGUITY_KEYWORDS = {
            'mature themes',
            'complex relationships',
            'romantic tension',
            'dark and disturbing',
            'controversial',
            'explicit themes',
            'adult themes'
        }
    
    def find_keyword_match(self, text: str, keywords: set) -> Optional[str]:
        """
        Find first matching keyword in text.
        Returns the exact keyword that matched.
        """
        text_lower = text.lower()
        
        for keyword in keywords:
            if keyword in text_lower:
                return keyword
        
        return None
    
    def scan_book(self, book: Dict[str, Any]) -> Dict[str, Any]:
        """
        Scan a single book using priority order keyword matching.
        
        Priority Order:
        1. LGBT → BANNED
        2. Explicit Sexual → BANNED
        3. Romance-Primary → BANNED
        4. Haram Topics → BANNED
        5. Islam-Focused → MANUAL REVIEW
        6. Ambiguous → MANUAL REVIEW
        """
        # Only scan books that passed genre filter
        if book.get('genre_gate_result') != 'CONTINUE':
            return {
                'keyword_gate_result': 'CONTINUE',
                'keyword_gate_reason': 'skipped - failed genre gate',
                'keyword_trigger': None
            }
        
        raw_text = book.get('raw_text_blob', '')
        
        # Priority 1: LGBT Keywords → BANNED
        lgbt_match = self.find_keyword_match(raw_text, self.LGBT_KEYWORDS)
        if lgbt_match:
            return {
                'keyword_gate_result': 'BANNED',
                'keyword_gate_reason': 'lgbt keyword detected',
                'keyword_trigger': lgbt_match
            }
        
        # Priority 2: Explicit Sexual Keywords → BANNED
        explicit_match = self.find_keyword_match(raw_text, self.EXPLICIT_SEXUAL_KEYWORDS)
        if explicit_match:
            return {
                'keyword_gate_result': 'BANNED',
                'keyword_gate_reason': 'explicit sexual content keyword',
                'keyword_trigger': explicit_match
            }
        
        # Priority 3: Romance-Primary Keywords → BANNED
        romance_match = self.find_keyword_match(raw_text, self.ROMANCE_PRIMARY_KEYWORDS)
        if romance_match:
            return {
                'keyword_gate_result': 'BANNED',
                'keyword_gate_reason': 'romance-primary keyword',
                'keyword_trigger': romance_match
            }
        
        # Priority 4: Haram Topics Keywords → BANNED
        haram_match = self.find_keyword_match(raw_text, self.HARAM_TOPICS_KEYWORDS)
        if haram_match:
            return {
                'keyword_gate_result': 'BANNED',
                'keyword_gate_reason': 'haram topic keyword',
                'keyword_trigger': haram_match
            }
        
        # Priority 5: Islam-Focused Keywords → MANUAL REVIEW
        islam_match = self.find_keyword_match(raw_text, self.ISLAM_FOCUSED_KEYWORDS)
        if islam_match:
            return {
                'keyword_gate_result': 'MANUAL_REVIEW',
                'keyword_gate_reason': 'islam-focused content',
                'keyword_trigger': islam_match
            }
        
        # Priority 6: Ambiguity Keywords → MANUAL REVIEW
        ambiguity_match = self.find_keyword_match(raw_text, self.AMBIGUITY_KEYWORDS)
        if ambiguity_match:
            return {
                'keyword_gate_result': 'MANUAL_REVIEW',
                'keyword_gate_reason': 'ambiguous content',
                'keyword_trigger': ambiguity_match
            }
        
        # No banned or review keywords found
        return {
            'keyword_gate_result': 'CONTINUE',
            'keyword_gate_reason': 'no banned keywords found',
            'keyword_trigger': None
        }
    
    def process_books(self, books: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Apply Phase 3 keyword scanning to all books.
        """
        processed_books = []
        
        for book in books:
            # Scan the book
            keyword_result = self.scan_book(book)
            
            # Add keyword scan results to the book
            book['keyword_gate_result'] = keyword_result['keyword_gate_result']
            book['keyword_gate_reason'] = keyword_result['keyword_gate_reason']
            book['keyword_trigger'] = keyword_result['keyword_trigger']
            
            processed_books.append(book)
        
        return processed_books
    
    def get_statistics(self, books: List[Dict[str, Any]]) -> Dict[str, int]:
        """
        Get statistics about keyword scan results.
        """
        stats = {
            'total': len(books),
            'banned': 0,
            'manual_review': 0,
            'continue': 0,
            'banned_by_category': {
                'lgbt': 0,
                'explicit_sexual': 0,
                'romance_primary': 0,
                'haram_topics': 0
            }
        }
        
        for book in books:
            result = book.get('keyword_gate_result', 'UNKNOWN')
            reason = book.get('keyword_gate_reason', '')
            
            if result == 'BANNED':
                stats['banned'] += 1
                if 'lgbt' in reason:
                    stats['banned_by_category']['lgbt'] += 1
                elif 'explicit sexual' in reason:
                    stats['banned_by_category']['explicit_sexual'] += 1
                elif 'romance-primary' in reason:
                    stats['banned_by_category']['romance_primary'] += 1
                elif 'haram topic' in reason:
                    stats['banned_by_category']['haram_topics'] += 1
            elif result == 'MANUAL_REVIEW':
                stats['manual_review'] += 1
            elif result == 'CONTINUE':
                stats['continue'] += 1
        
        return stats


if __name__ == "__main__":
    # Example usage
    from data_processor import DataProcessor
    from genre_filter import GenreFilter
    
    # Load and process data through Phase 1 and 2
    processor = DataProcessor()
    books = processor.process_file('sample_books.csv')
    
    genre_filter = GenreFilter()
    filtered_books = genre_filter.process_books(books)
    
    # Apply Phase 3 keyword scanning
    keyword_scanner = KeywordScanner()
    scanned_books = keyword_scanner.process_books(filtered_books)
    
    # Print results
    print("=== Phase 3 Keyword Scan Results ===")
    for book in scanned_books:
        print(f"Book: {book['title'][:50]}...")
        print(f"Result: {book['keyword_gate_result']}")
        print(f"Reason: {book['keyword_gate_reason']}")
        if book['keyword_trigger']:
            print(f"Trigger: {book['keyword_trigger']}")
        print("---")
    
    # Print statistics
    stats = keyword_scanner.get_statistics(scanned_books)
    print(f"\n=== Statistics ===")
    print(f"Total: {stats['total']}")
    print(f"Banned: {stats['banned']}")
    print(f"Manual Review: {stats['manual_review']}")
    print(f"Continue: {stats['continue']}")
    print(f"Banned by category: {stats['banned_by_category']}")
