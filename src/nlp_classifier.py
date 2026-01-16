"""
Phase 4: NLP Classifier (Risk Detection Only)
Content Compliance Screening Engine

This phase uses ML to catch implicit risk not caught by keywords.
ML is subordinate - never approves anything, only detects risk.
"""

import random
from typing import List, Dict, Any, Tuple, Optional
import re


class MockNLPClassifier:
    """
    Mock NLP classifier for testing purposes.
    In production, this would be replaced with a real transformer model.
    """
    
    def __init__(self):
        # Simulate model behavior based on text patterns
        self.romance_patterns = [
            'love', 'relationship', 'romantic', 'passion', 'intimate',
            'heart', 'kiss', 'embrace', 'affair', 'dating', 'marriage',
            'romance', 'romantically', 'romantasy', 'love interests',
            'searing romance', 'epic romance', 'heart-wrenching romance'
        ]
        
        self.sexual_patterns = [
            'sex', 'sexual', 'erotic', 'sensual', 'intimate',
            'desire', 'lust', 'passion', 'arousal', 'seduction',
            'pleasure', 'orgasms', 'orgasm', 'lover', 'sexual pleasure'
        ]
        
        self.political_patterns = [
            'activism', 'political', 'protest', 'movement', 'rights',
            'campaign', 'advocacy', 'social justice', 'reform',
            'cia', 'government', 'intelligence', 'espionage', 'political science'
        ]
        
        self.haram_patterns = [
            'astrology', 'horoscope', 'zodiac', 'tarot', 'divination',
            'fortune', 'gambling', 'casino', 'betting', 'alcohol'
        ]
        
        self.islam_patterns = [
            'quran', 'islam', 'muslim', 'prophet', 'allah',
            'hadith', 'sharia', 'fiqh', 'tafsir', 'mosque',
            'uyghur', 'muslim persecution'
        ]
    
    def predict(self, text: str) -> Dict[str, float]:
        """
        Mock prediction that simulates a multi-label classifier.
        Returns probabilities for each label.
        """
        text_lower = text.lower()
        
        # Calculate mock probabilities based on pattern matching
        romance_prob = self._calculate_probability(text_lower, self.romance_patterns)
        sexual_prob = self._calculate_probability(text_lower, self.sexual_patterns)
        political_prob = self._calculate_probability(text_lower, self.political_patterns)
        haram_prob = self._calculate_probability(text_lower, self.haram_patterns)
        islam_prob = self._calculate_probability(text_lower, self.islam_patterns)
        
        # Ambiguous probability based on unclear content
        ambiguous_prob = self._calculate_ambiguous_probability(text_lower)
        
        return {
            'romance_primary': romance_prob,
            'sexual_explicit': sexual_prob,
            'political_activism': political_prob,
            'haram_topic': haram_prob,
            'islam_focused': islam_prob,
            'ambiguous': ambiguous_prob
        }
    
    def _calculate_probability(self, text: str, patterns: List[str]) -> float:
        """
        Calculate mock probability based on pattern matches.
        """
        matches = sum(1 for pattern in patterns if pattern in text)
        base_prob = min(matches * 0.15, 0.85)
        
        # Add some randomness to simulate model uncertainty
        noise = random.uniform(-0.1, 0.1)
        return max(0.0, min(1.0, base_prob + noise))
    
    def _calculate_ambiguous_probability(self, text: str) -> float:
        """
        Calculate ambiguous probability for unclear content.
        """
        ambiguous_indicators = ['complex', 'mature', 'adult', 'controversial', 'sensitive']
        matches = sum(1 for indicator in ambiguous_indicators if indicator in text)
        base_prob = min(matches * 0.2, 0.6)
        
        # Add randomness
        noise = random.uniform(-0.05, 0.05)
        return max(0.0, min(1.0, base_prob + noise))


class NLPClassifier:
    """
    NLP-based risk detector with conservative decision making.
    Never approves - only detects risk for BAN or MANUAL_REVIEW.
    """
    
    def __init__(self, use_mock: bool = True):
        # Define allowed labels (NO approved, safe, or lgbt labels)
        self.ALLOWED_LABELS = {
            'romance_primary',
            'sexual_explicit', 
            'political_activism',
            'haram_topic',
            'islam_focused',
            'ambiguous'
        }
        
        # Conservative confidence thresholds
        self.HIGH_CONFIDENCE_THRESHOLD = 0.60  # Treat as TRUE
        self.AMBIGUOUS_THRESHOLD = 0.40       # Ambiguous zone
        self.LOW_CONFIDENCE_THRESHOLD = 0.40   # Ignore below this
        
        # Initialize classifier (mock for now)
        if use_mock:
            self.classifier = MockNLPClassifier()
        else:
            # In production, load real transformer model here
            # self.classifier = load_transformer_model()
            self.classifier = MockNLPClassifier()  # Fallback to mock
    
    def classify_text(self, text: str) -> Dict[str, float]:
        """
        Classify text using the underlying classifier.
        Returns probabilities for all allowed labels.
        """
        probabilities = self.classifier.predict(text)
        
        # Filter to allowed labels only
        filtered_probs = {
            label: probabilities.get(label, 0.0)
            for label in self.ALLOWED_LABELS
        }
        
        return filtered_probs
    
    def interpret_probabilities(self, probabilities: Dict[str, float]) -> Dict[str, bool]:
        """
        Interpret probabilities using conservative thresholds.
        Returns boolean flags for each label.
        """
        interpretations = {}
        
        for label, prob in probabilities.items():
            if prob >= self.HIGH_CONFIDENCE_THRESHOLD:
                interpretations[label] = True
            elif prob >= self.AMBIGUOUS_THRESHOLD:
                interpretations[label] = None  # Ambiguous
            else:
                interpretations[label] = False  # Ignore
        
        return interpretations
    
    def get_triggered_labels(self, interpretations: Dict[str, bool]) -> List[str]:
        """
        Get list of labels that triggered (TRUE).
        """
        return [label for label, value in interpretations.items() if value is True]
    
    def make_decision(self, triggered_labels: List[str]) -> Tuple[str, str]:
        """
        Make decision based on triggered labels.
        Returns (decision, reason).
        """
        # BANNED labels
        banned_labels = {
            'romance_primary',
            'sexual_explicit',
            'political_activism', 
            'haram_topic'
        }
        
        # MANUAL_REVIEW labels
        review_labels = {
            'islam_focused',
            'ambiguous'
        }
        
        # Check for banned triggers
        for label in triggered_labels:
            if label in banned_labels:
                return 'BANNED', f'nlp detected: {label}'
        
        # Check for manual review triggers
        for label in triggered_labels:
            if label in review_labels:
                return 'MANUAL_REVIEW', f'nlp detected: {label}'
        
        # No risk detected
        return 'CONTINUE', 'no nlp risk detected'
    
    def process_book(self, book: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process a single book through NLP classification.
        """
        # Only process books that passed previous gates
        if (book.get('genre_gate_result') != 'CONTINUE' or 
            book.get('keyword_gate_result') != 'CONTINUE'):
            return {
                'nlp_gate_result': 'CONTINUE',
                'nlp_trigger_labels': [],
                'nlp_confidence': {}
            }
        
        # Get text for classification
        raw_text = book.get('raw_text_blob', '')
        
        # Classify text
        probabilities = self.classify_text(raw_text)
        
        # Interpret probabilities
        interpretations = self.interpret_probabilities(probabilities)
        
        # Get triggered labels
        triggered_labels = self.get_triggered_labels(interpretations)
        
        # Make decision
        decision, reason = self.make_decision(triggered_labels)
        
        return {
            'nlp_gate_result': decision,
            'nlp_trigger_labels': triggered_labels,
            'nlp_confidence': probabilities
        }
    
    def process_books(self, books: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Process all books through NLP classification.
        """
        processed_books = []
        
        for book in books:
            # Process the book
            nlp_result = self.process_book(book)
            
            # Add NLP results to the book
            book['nlp_gate_result'] = nlp_result['nlp_gate_result']
            book['nlp_trigger_labels'] = nlp_result['nlp_trigger_labels']
            book['nlp_confidence'] = nlp_result['nlp_confidence']
            
            processed_books.append(book)
        
        return processed_books
    
    def get_statistics(self, books: List[Dict[str, Any]]) -> Dict[str, int]:
        """
        Get statistics about NLP classification results.
        """
        stats = {
            'total': len(books),
            'banned': 0,
            'manual_review': 0,
            'continue': 0,
            'banned_by_category': {
                'romance_primary': 0,
                'sexual_explicit': 0,
                'political_activism': 0,
                'haram_topic': 0
            },
            'review_by_category': {
                'islam_focused': 0,
                'ambiguous': 0
            }
        }
        
        for book in books:
            result = book.get('nlp_gate_result', 'UNKNOWN')
            trigger_labels = book.get('nlp_trigger_labels', [])
            
            if result == 'BANNED':
                stats['banned'] += 1
                for label in trigger_labels:
                    if label in stats['banned_by_category']:
                        stats['banned_by_category'][label] += 1
            elif result == 'MANUAL_REVIEW':
                stats['manual_review'] += 1
                for label in trigger_labels:
                    if label in stats['review_by_category']:
                        stats['review_by_category'][label] += 1
            elif result == 'CONTINUE':
                stats['continue'] += 1
        
        return stats


if __name__ == "__main__":
    # Example usage
    from data_processor import DataProcessor
    from genre_filter import GenreFilter
    from keyword_scanner import KeywordScanner
    
    # Load and process data through all phases
    processor = DataProcessor()
    books = processor.process_file('sample_books.csv')
    
    genre_filter = GenreFilter()
    filtered_books = genre_filter.process_books(books)
    
    keyword_scanner = KeywordScanner()
    scanned_books = keyword_scanner.process_books(filtered_books)
    
    # Apply Phase 4 NLP classification
    nlp_classifier = NLPClassifier(use_mock=True)
    classified_books = nlp_classifier.process_books(scanned_books)
    
    # Print results
    print("=== Phase 4 NLP Classification Results ===")
    for book in classified_books:
        print(f"Book: {book['title'][:50]}...")
        print(f"NLP Result: {book['nlp_gate_result']}")
        if book['nlp_trigger_labels']:
            print(f"Trigger Labels: {book['nlp_trigger_labels']}")
        print("---")
    
    # Print statistics
    stats = nlp_classifier.get_statistics(classified_books)
    print(f"\n=== Statistics ===")
    print(f"Total: {stats['total']}")
    print(f"Banned: {stats['banned']}")
    print(f"Manual Review: {stats['manual_review']}")
    print(f"Continue: {stats['continue']}")
    print(f"Banned by category: {stats['banned_by_category']}")
    print(f"Review by category: {stats['review_by_category']}")
