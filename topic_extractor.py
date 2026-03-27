"""
============================================================
TOPIC EXTRACTOR UTILITY
============================================================
This module extracts important topics and keywords from the
raw text extracted from a syllabus file.

Algorithm:
  1. Split text into lines
  2. Remove noise (short lines, numbers, punctuation-only)
  3. Identify topic headers (lines that look like chapter/unit titles)
  4. Extract keywords using frequency analysis
  5. Return a structured list of topics with their keywords
============================================================
"""

import re
from collections import Counter


def extract_units_and_topics(raw_text):
    """
    Extract units and topics in hierarchical structure from syllabus.
    
    Returns:
        dict: {
            'units': [{unit: str, topics: [str], selected: bool}],
            'standalone_topics': [str]  # Fallback if no units found
        }
    """
    if not raw_text or len(raw_text.strip()) < 5:
        return {'units': [], 'standalone_topics': []}
    
    units_dict = {}
    current_unit = None
    current_topics = []
    
    # Patterns to detect unit/module/chapter headers
    unit_patterns = [
        r'(?i)^unit[\s\-:]*([ivxlcdm\d]+)[\s\-:]*(.*)$',
        r'(?i)^module[\s\-:]*([ivxlcdm\d]+)[\s\-:]*(.*)$',
        r'(?i)^chapter[\s\-:]*([ivxlcdm\d]+)[\s\-:]*(.*)$',
    ]
    
    lines = raw_text.split('\n')
    
    for line in lines:
        line = line.strip()
        if not line or len(line) < 3:
            continue
        
        # Check if this line is a unit header
        is_unit = False
        for pattern in unit_patterns:
            match = re.match(pattern, line)
            if match:
                # Save previous unit if exists
                if current_unit and current_topics:
                    units_dict[current_unit] = current_topics
                
                # Start new unit
                unit_num = match.group(1)
                unit_title = match.group(2).strip()
                current_unit = f"Unit {unit_num.upper()}" + (f": {unit_title}" if unit_title else "")
                current_topics = []
                is_unit = True
                break
        
        if not is_unit and current_unit:
            # Extract topic from this line
            topic = clean_topic_line(line)
            if topic and len(topic) > 3:
                current_topics.append(topic)
    
    # Save last unit
    if current_unit and current_topics:
        units_dict[current_unit] = current_topics
    
    # Convert to expected format
    if units_dict:
        units_list = []
        for unit_name, topics in units_dict.items():
            units_list.append({
                'unit': unit_name,
                'topics': topics,
                'selected': True  # All units selected by default
            })
        return {'units': units_list, 'standalone_topics': []}
    else:
        # No units found - use fallback
        simple_topics = extract_topics_and_keywords(raw_text)
        return {'units': [], 'standalone_topics': simple_topics}


def clean_topic_line(line):
    """Clean a topic line by removing bullets, numbers, and extra formatting."""
    # Remove bullet points and numbering
    line = re.sub(r'^[\s\d\.\)\(•\-–—\*►▪▫■□]+', '', line)
    line = line.strip()
    
    # Remove trailing punctuation
    line = line.rstrip('.,;:')
    
    return line


# -------------------------------------------------------
# STOP WORDS: Common words to ignore during keyword extraction
# -------------------------------------------------------
STOP_WORDS = {
    'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
    'of', 'with', 'by', 'from', 'is', 'are', 'was', 'were', 'be', 'been',
    'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would',
    'could', 'should', 'may', 'might', 'shall', 'can', 'need', 'dare',
    'this', 'that', 'these', 'those', 'it', 'its', 'i', 'you', 'he', 'she',
    'we', 'they', 'me', 'him', 'her', 'us', 'them', 'my', 'your', 'his',
    'our', 'their', 'what', 'which', 'who', 'whom', 'where', 'when', 'why',
    'how', 'not', 'no', 'nor', 'if', 'then', 'than', 'too', 'very', 'so',
    'just', 'about', 'above', 'after', 'again', 'all', 'also', 'am', 'any',
    'because', 'before', 'between', 'both', 'each', 'few', 'more', 'most',
    'other', 'some', 'such', 'only', 'own', 'same', 'over', 'under', 'up',
    'down', 'out', 'off', 'once', 'here', 'there', 'as', 'into', 'through',
    'during', 'without', 'within', 'along', 'among', 'unit', 'chapter',
    'section', 'part', 'module', 'topic', 'subject', 'course', 'class',
    'total', 'marks', 'exam', 'paper', 'question', 'answer', 'hours',
    'credits', 'prerequisite', 'syllabus', 'curriculum'
}


def extract_topics_and_keywords(raw_text):
    """
    Main function: Takes raw text and returns a structured list of topics.
    
    Parameters:
        raw_text (str): The full text extracted from the syllabus
    
    Returns:
        list: A list of topic strings, e.g.,
              ["Data Structures", "Linked Lists", "Binary Trees", ...]
    """
    if not raw_text or len(raw_text.strip()) < 5:
        return []

    # Step 1: Clean and split text into lines
    lines = clean_text(raw_text)

    # Step 2: Extract topic headers from the lines
    topics = extract_topic_headers(lines)

    # Step 3: Extract additional keywords from the full text
    keywords = extract_keywords(raw_text)

    # Step 4: Merge topics and keywords, removing duplicates
    all_topics = merge_topics(topics, keywords)

    # If we got very few topics, generate some from keywords
    if len(all_topics) < 5:
        all_topics = generate_topics_from_keywords(raw_text)

    return all_topics


def clean_text(raw_text):
    """
    Clean the raw text: remove extra whitespace, special characters,
    and split into meaningful lines.
    """
    # Replace tabs and multiple spaces with single space
    text = re.sub(r'\t+', ' ', raw_text)
    text = re.sub(r' +', ' ', text)

    # Split into lines
    lines = text.split('\n')

    # Clean each line
    cleaned = []
    for line in lines:
        line = line.strip()
        # Skip empty lines
        if not line:
            continue
        # Skip lines that are just numbers or punctuation
        if re.match(r'^[\d\s\.\-\,\:]+$', line):
            continue
        # Skip very short lines (likely noise)
        if len(line) < 3:
            continue
        cleaned.append(line)

    return cleaned


def extract_topic_headers(lines):
    """
    Identify lines that look like topic/chapter headers.
    Heuristics:
      - Lines starting with 'Unit', 'Chapter', 'Module', 'Part'
      - Lines that are short (< 60 chars) and have Title Case
      - Lines with Roman numerals at the start
    """
    topics = []

    # Patterns that indicate a topic header
    header_patterns = [
        r'^(?:unit|chapter|module|part|topic|section)\s*[-:\.]?\s*\d*\s*[-:\.]?\s*(.+)',
        r'^[IVX]+\s*[-:\.]?\s*(.+)',           # Roman numerals: I. Topic
        r'^\d+\s*[-:\.]?\s*([A-Z][A-Za-z\s]+)', # Numbered: 1. Topic Name
    ]

    for line in lines:
        line_lower = line.lower().strip()

        # Check against header patterns
        for pattern in header_patterns:
            match = re.match(pattern, line, re.IGNORECASE)
            if match:
                topic = match.group(1).strip()
                # Clean the topic: remove trailing punctuation
                topic = re.sub(r'[\.\:\-]+$', '', topic).strip()
                if len(topic) > 2 and len(topic) < 80:
                    topics.append(topic)
                break

        # Also check: short lines with Title Case (likely headers)
        if len(line) < 60 and len(line) > 5:
            # Check if it looks like a title (first letter of major words capitalized)
            words = line.split()
            if len(words) >= 2:
                title_case_count = sum(1 for w in words if w[0].isupper() and len(w) > 2)
                if title_case_count >= len(words) * 0.5:  # At least 50% title case
                    # Make sure it's not already in our topics
                    clean_line = re.sub(r'^[\d\.\-\s]+', '', line).strip()
                    if clean_line and clean_line not in topics and len(clean_line) > 3:
                        topics.append(clean_line)

    # Remove duplicates while preserving order
    seen = set()
    unique_topics = []
    for t in topics:
        t_lower = t.lower()
        if t_lower not in seen:
            seen.add(t_lower)
            unique_topics.append(t)

    return unique_topics


def extract_keywords(raw_text):
    """
    Extract important keywords using word frequency analysis.
    Returns the most frequent meaningful words/phrases.
    """
    # Convert to lowercase and extract words
    text_lower = raw_text.lower()

    # Extract words (only alphabetic words with 3+ characters)
    words = re.findall(r'\b[a-z]{3,}\b', text_lower)

    # Remove stop words
    filtered_words = [w for w in words if w not in STOP_WORDS]

    # Count word frequencies
    word_counts = Counter(filtered_words)

    # Get top 30 most frequent words as keywords
    top_keywords = [word for word, count in word_counts.most_common(30) if count >= 2]

    # Capitalize first letter of each keyword
    keywords = [kw.capitalize() for kw in top_keywords]

    return keywords


def merge_topics(topics, keywords):
    """
    Merge extracted topics and keywords into a single list.
    Topics come first (they are more meaningful), then unique keywords.
    """
    all_items = list(topics)  # Start with topics
    existing_lower = {t.lower() for t in all_items}

    # Add keywords that are not already in topics
    for kw in keywords:
        if kw.lower() not in existing_lower:
            all_items.append(kw)
            existing_lower.add(kw.lower())

    return all_items


def generate_topics_from_keywords(raw_text):
    """
    Fallback function: If we couldn't extract enough topics,
    generate topic names from the most important keywords and phrases.
    """
    # Extract multi-word phrases (2-4 words together that appear multiple times)
    text_lower = raw_text.lower()

    # Find 2-word phrases
    two_word_phrases = re.findall(r'\b([a-z]{3,}\s+[a-z]{3,})\b', text_lower)
    phrase_counts = Counter(two_word_phrases)

    # Get phrases that appear more than once
    common_phrases = [
        phrase.title()
        for phrase, count in phrase_counts.most_common(20)
        if count >= 2 and not any(sw in phrase.split() for sw in STOP_WORDS)
    ]

    # Also get single keywords
    single_keywords = extract_keywords(raw_text)

    # Combine: phrases first, then keywords
    all_topics = common_phrases + single_keywords

    # Remove duplicates
    seen = set()
    unique = []
    for t in all_topics:
        if t.lower() not in seen and len(t) > 2:
            seen.add(t.lower())
            unique.append(t)

    # Return at least 8 topics
    return unique[:max(len(unique), 8)]


# ============================================================
# UNIT-WISE TOPIC EXTRACTION (NEW)
# ============================================================

def extract_units_and_topics(raw_text):
    """
    Extract topics organized by units from syllabus text.
    
    Returns:
        dict: {
            'units': [
                {
                    'unit_id': 'unit_1',
                    'unit_name': 'Unit I',
                    'unit_title': 'Introduction',
                    'topics': ['Topic1', 'Topic2', ...]
                },
                ...
            ],
            'standalone_topics': []
        }
    """
    if not raw_text or len(raw_text.strip()) < 10:
        return {'units': [], 'standalone_topics': []}
    
    text = raw_text.replace('\n', ' ').replace('\r', ' ')
    text = re.sub(r'\s+', ' ', text)
    
    # Match unit headers
    unit_pattern = r'(?:Unit|UNIT|Module|MODULE|Chapter|CHAPTER)\s*[-:\s]*([IVXivx\d]+)[\s:.-]*([^.]+?)(?=(?:Unit|UNIT|Module|MODULE|Chapter|CHAPTER)\s*[-:\s]*[IVXivx\d]+|$)'
    
    unit_matches = list(re.finditer(unit_pattern, text, re.IGNORECASE))
    
    if unit_matches:
        units_data = []
        for i, match in enumerate(unit_matches):
            unit_number = match.group(1).strip()
            unit_title = match.group(2).strip()[:80]
            
            start_pos = match.end()
            end_pos = unit_matches[i + 1].start() if i < len(unit_matches) - 1 else len(text)
            
            unit_content = text[start_pos:end_pos]
            topics = _extract_topics_from_content(unit_content)
            
            units_data.append({
                'unit_id': f"unit_{i + 1}",
                'unit_name': f"Unit {unit_number.upper()}",
                'unit_title': unit_title,
                'topics': topics[:12]
            })
        
        return {'units': units_data, 'standalone_topics': []}
    else:
        standalone = _extract_topics_from_content(text)
        return {'units': [], 'standalone_topics': standalone[:25]}


def _extract_topics_from_content(text):
    """Extract topics from text content."""
    topics = []
    
    # Comma-separated items
    comma_items = re.findall(r'([A-Z][A-Za-z\s-]{2,50})(?:,|and|&)', text)
    topics.extend([t.strip() for t in comma_items if len(t.strip()) > 3])
    
    # Bullet/numbered items
    bullet_pattern = r'(?:•|\*|\d+\.|\-)\s*([A-Z][A-Za-z\s-]{3,50})(?:\.|,|;|\n|$)'
    bullet_topics = re.findall(bullet_pattern, text)
    topics.extend([t.strip() for t in bullet_topics])
    
    # Capitalized phrases
    cap_phrases = re.findall(r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,3})\b', text)
    topics.extend([t.strip() for t in cap_phrases if len(t) > 5])
    
    # Remove duplicates
    seen = set()
    unique = []
    for t in topics:
        if t.lower() not in seen and len(t) > 3:
            seen.add(t.lower())
            unique.append(t)
    
    # Filter stop phrases
    stop = ['introduction', 'overview', 'conclusion', 'references', 'objectives']
    return [t for t in unique if not any(s in t.lower() for s in stop)]