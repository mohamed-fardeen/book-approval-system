# 🕌 Content Compliance Screening System

**Masjid-Al-Haram Vicinity Book Compliance Checker**

A comprehensive content compliance screening system that enforces strict moral and technical boundaries for books sold near Masjid-Al-Haram.

## 📁 Project Structure

```
📦 book-compliance-system/
├── 🚀 run_system.py              # Main runner script
├── 📁 src/                        # Source code
│   ├── data_processor.py          # Phase 1: Data processing
│   ├── genre_filter.py            # Phase 2: Genre filtering
│   ├── keyword_scanner.py         # Phase 3: Keyword scanning
│   ├── nlp_classifier.py          # Phase 4: NLP classification
│   └── final_decision_engine.py   # Phase 5: Final decisions
├── 📁 data/                       # Input data
│   └── sample_books.csv           # Sample book data (21 books)
├── 📁 output/                     # Results and outputs
│   ├── final_results_approved_books.csv      # ✅ Approved books
│   ├── final_results_banned_books.csv        # ❌ Banned books
│   ├── final_results_manual_review_queue.csv # 🔍 Manual review
│   └── final_results_detailed_results.json   # 📋 Complete audit trail
├── 📁 docs/                       # Documentation
│   ├── README.md                  # System documentation
│   └── requirements.txt           # Python dependencies
└── 📁 test/                       # Test files (development)
    ├── test_*.py                  # Unit tests for each phase
    └── integration_test_*.csv      # Test outputs
```

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r docs/requirements.txt
```

### 2. Run the System
```bash
python run_system.py
```

### 3. Check Results
All results are saved in the `output/` folder:
- `final_results_approved_books.csv` - Books that passed all checks
- `final_results_banned_books.csv` - Books that were banned
- `final_results_manual_review_queue.csv` - Books needing human review
- `final_results_detailed_results.json` - Complete audit trail

## 📊 System Performance

**Current Accuracy:** ~81% agreement with expert analysis
**Processing Speed:** ~5-10 seconds for 21 books
**Zero-Tolerance Enforcement:** LGBT, romance-primary, explicit sexual content

## 🎯 Decision Rules

### ❌ ABSOLUTE BANS (Zero Tolerance)
- **LGBT Content:** gay, lesbian, bisexual, transgender, queer, lgbtqia+, sapphic
- **Romance-Primary:** romance, romantasy, love story, rom-com, enemies to lovers
- **Explicit Sexual:** explicit sex, erotica, steamy, pleasure, orgasms
- **Haram Topics:** astrology, gambling, alcohol, political content

### 🔍 MANUAL REVIEW
- **Islam-Focused:** quran, hadith, prophet muhammad, uyghur persecution
- **Ambiguous Content:** mature themes, complex relationships

### ✅ APPROVED
- **Safe Content:** Children's books, educational materials, general fiction
- **No Violations:** Must pass ALL 5 phases without triggering any rules

## 🔄 Pipeline Flow

1. **Phase 1:** Load and normalize CSV data
2. **Phase 2:** Filter by genre categories  
3. **Phase 3:** Scan for banned keywords
4. **Phase 4:** Apply NLP classification
5. **Phase 5:** Make final deterministic decisions

## 📋 System Invariants

✅ No conditional approvals  
✅ No probably_safe decisions  
✅ All decisions have reasons and sources  
✅ Approved books passed all phases  
✅ No banned overrides  

## 🛠️ Development

### Running Tests
```bash
cd src
python ../test/test_*.py
```

### Adding New Keywords
Edit the keyword lists in `src/keyword_scanner.py`:
- `LGBT_KEYWORDS` - LGBT content bans
- `ROMANCE_PRIMARY_KEYWORDS` - Romance content bans  
- `EXPLICIT_SEXUAL_KEYWORDS` - Sexual content bans
- `HARAM_TOPICS_KEYWORDS` - Haram topic bans

### System Architecture
- **Deterministic:** Same inputs always produce same outputs
- **Conservative:** When uncertain, choose manual review over approval
- **Audit-Ready:** Every decision has complete reason and source tracking
- **Phase-Based:** Clear separation of concerns across 5 phases

## 📞 Support

This system implements non-negotiable content boundaries for Masjid-Al-Haram vicinity compliance. All decisions are final and fully auditable.

**System Status:** ✅ Production Ready  
**Last Updated:** January 2026  
**Compliance:** Phase 0-5 Complete Implementation
