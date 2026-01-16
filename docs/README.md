# Content Compliance Screening Engine

## Phase 0: System Foundation

### 🎯 System Role Definition

This system is a content compliance screening engine, not a recommender, not a reviewer, and not a moral judge.
It exists solely to enforce predefined acceptance rules for books sold near Masjid-Al-Haram.

**Core Purpose:**
- The system does NOT interpret intent
- The system does NOT weigh pros/cons
- The system does NOT debate morality
- It only answers: "Does this violate our rules?"
- If unclear → manual review

### 🔒 Non-Negotiable Hard Rules

These rules are frozen and cannot be bypassed:

1. **LGBT romantic or relational content is an absolute ban.**
   - No exceptions
   - No thresholds
   - No contextual allowances

2. **Romance as the primary focus is banned.**
   - Even if non-explicit
   - Even if marketed as "clean"

3. **Explicit sexual content is banned at any level.**

4. **Islam-focused books are NEVER auto-decided.**
   - Always manual review

5. **When uncertain, the system must choose MANUAL REVIEW,**
   not approval.

6. **ML models can only trigger:**
   - BANNED
   - MANUAL REVIEW
   They can NEVER trigger APPROVED.

7. **APPROVED is a default state reached only when**
   NO rule is triggered.

### 🤖 Allowed vs Forbidden Automation

#### ✅ Allowed Automation
- Genre filtering
- Keyword scanning
- Topic detection
- Risk flagging
- Confidence-based routing

#### ❌ Forbidden Automation
- Moral reasoning
- "Probably safe" judgments
- Cultural reinterpretation
- Overriding marketing language
- "Nothing found, so OK" logic

**Critical Principle:** Absence of evidence is NOT evidence of absence.

### 🎯 Final Decision States (Only 3)

The system must output only one of these:

**APPROVED**
→ No banned signal detected anywhere

**BANNED**
→ Any single ban rule triggered

**MANUAL_REVIEW**
→ Ambiguity, Islam-focused, or low confidence

**Constraints:**
- No other states allowed
- No "soft approve", "conditional approve", etc.

### 🧪 Auditability Requirements

Every decision must be explainable.

For every book, the system must store:
- decision
- triggered_rule(s)
- source (keyword / genre / classifier)
- exact phrase that caused the trigger

**Example:**
```
Decision: BANNED
Trigger: LGBT keyword
Phrase: "lesbian relationship"
Source: Goodreads description
```

If this cannot be shown → the decision is invalid.

### 🛑 Failure Philosophy

**The system is allowed to:**
- Over-ban
- Over-send to manual review

**The system is NOT allowed to:**
- Accidentally approve banned content

**Core Principle:**
- ✅ False positives are acceptable
- ❌ False negatives are NOT

### ✅ Phase 0 Completion Checklist

- [x] Written system role definition
- [x] Frozen non-negotiable rules
- [x] Locked 3 decision states
- [x] Defined ML limitations
- [x] Defined audit requirements
- [x] Accepted conservative bias

---

## System Architecture

This Phase 0 foundation serves as the immutable contract for all subsequent development. Any implementation that violates these principles is considered a system failure.

**Next Steps:** Proceed to Phase 1 only after confirming all Phase 0 requirements are fully understood and locked.
