# Requirements Verification Questions - Module 2

## Questions

### Q1: How should split_into_rules() handle edge cases?
When splitting the handbook, should the function:
- **A) Skip any heading that doesn't match the pattern exactly** (Recommended)
- B) Include any ### heading, even without a rule ID
- C) Raise an error if a heading doesn't match
- D) Other (please describe)

**Why A:** The pattern is given (`RULE_ID_PATTERN`), and the tests expect exactly 12 rules. Any non-matching heading is likely a section header, not a rule.

[Answer]:  A 

---

### Q2: What if the handbook has trailing content after the last rule?
Should trailing text after AUTO-001 (like a footer or notes):
- **A) Be ignored - only text between rules matters** (Recommended)
- B) Be included in the last rule's text
- C) Cause an error
- D) Other (please describe)

**Why A:** A rule's text should be only its own content. The test checks that FIN-001's text doesn't include FIN-003, so the same logic applies to trailing content.

[Answer]: A

---

### Q3: How should search() handle Chroma's distance when calculating score?
Chroma returns cosine distance (0 to 2, where 0 is identical). The score should be:
- **A) score = max(0.0, min(1.0, 1 - distance))** (Recommended)
- B) score = 1 - distance (allow negative or > 1)
- C) score = 1 / (1 + distance)
- D) Other (please describe)

**Why A:** The requirement says "score from 0 to 1" and "1 minus the cosine distance", and we should clamp it to stay in bounds even if Chroma returns unexpected values.

[Answer]: A

---

### Q4: What order should found_rule_ids() return IDs when a reply mentions the same ID multiple times?
If a reply says "Per FIN-001, see FIN-003. Also FIN-001 again":
- **A) Return each ID once, in order of first mention: ["FIN-001", "FIN-003"]** (Recommended)
- B) Return duplicates: ["FIN-001", "FIN-003", "FIN-001"]
- C) Return in alphabetical order: ["FIN-001", "FIN-003"]
- D) Other (please describe)

**Why A:** The requirement says "in the order the reply first names them", and duplicates would clutter the citations list.

[Answer]: A

---

### Q5: Should search() return fewer than TOP_K results if the index has fewer rules?
If the index has only 4 rules but TOP_K is 5:
- **A) Return all 4 rules available** (Recommended)
- B) Raise an error
- C) Pad with empty results
- D) Other (please describe)

**Why A:** Chroma's query will return what's available. The test says "len(passages) <= handbook_search.TOP_K", confirming this is allowed.

[Answer]: A

---

## Assumptions

1. **Rule heading format**: Every rule heading in the handbook matches `### **RULE-ID Title**` exactly, cleaned by `clean_markdown()` to `### RULE-ID Title`.

2. **No nested headings**: Rules don't contain their own ### subheadings. Each ### marks a new rule.

3. **Whitespace handling**: Leading/trailing whitespace in a rule's text should be stripped, but internal whitespace (paragraphs, lists) is preserved.

4. **Rule ID format**: All rule IDs in the handbook match `[A-Z]+-\d{3}` (letters, hyphen, three digits), and the same pattern detects them in Gemini's reply.

5. **Case sensitivity**: Rule IDs are case-sensitive (FIN-001 ≠ fin-001), and found_rule_ids() uses exact matching.

6. **Chroma metadata**: The passages Chroma returns have metadata with keys: rule_id, title, text, source (as build_index.py stores them).
