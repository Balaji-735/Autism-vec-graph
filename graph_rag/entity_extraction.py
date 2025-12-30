"""
Entity extraction from text for autism domain.
"""
import re
from typing import List, Dict, Set


# Common autism-related terms and entities
AUTISM_ENTITIES = {
    "symptoms": [
        "autism", "asd", "autism spectrum disorder", "social communication",
        "repetitive behaviors", "sensory issues", "stimming", "meltdown",
        "executive dysfunction", "special interests", "hyperfocus"
    ],
    "treatments": [
        "aba", "applied behavior analysis", "speech therapy", "occupational therapy",
        "social skills training", "cognitive behavioral therapy", "cbt",
        "early intervention", "sensory integration"
    ],
    "diagnosis": [
        "diagnosis", "screening", "assessment", "evaluation", "dsm-5",
        "diagnostic criteria", "early detection", "diagnostic tools"
    ],
    "conditions": [
        "adhd", "anxiety", "depression", "epilepsy", "gastrointestinal issues",
        "sleep disorders", "intellectual disability", "language delay"
    ],
    "concepts": [
        "neurodiversity", "neurotypical", "neurodivergent", "accommodation",
        "inclusion", "advocacy", "self-advocacy", "masking", "camouflaging"
    ]
}


def extract_entities_from_text(text: str) -> List[str]:
    """
    Extract autism-related entities from text using pattern matching.
    
    This is a simple implementation. For production, consider using:
    - spaCy with medical NER models
    - LLM-based extraction
    - Custom trained NER models
    
    Args:
        text: Input text to extract entities from
        
    Returns:
        List of extracted entity names
    """
    if not text:
        return []
    
    text_lower = text.lower()
    found_entities: Set[str] = set()
    
    # Extract all known entities
    for category, entities in AUTISM_ENTITIES.items():
        for entity in entities:
            # Use word boundaries for better matching
            pattern = r'\b' + re.escape(entity.lower()) + r'\b'
            if re.search(pattern, text_lower):
                found_entities.add(entity)
    
    # Handle abbreviations and acronyms (e.g., "ABA", "ASD", "ADHD")
    # Match uppercase abbreviations that might be in the original text
    abbreviation_pattern = r'\b[A-Z]{2,}\b'
    abbreviations = re.findall(abbreviation_pattern, text)
    for abbr in abbreviations:
        abbr_lower = abbr.lower()
        # Check if the abbreviation matches any known entity
        for category, entities in AUTISM_ENTITIES.items():
            for entity in entities:
                # Check if entity is an abbreviation or matches the abbreviation
                if abbr_lower == entity.lower() or entity.lower().startswith(abbr_lower):
                    found_entities.add(entity)
                    break
    
    # Extract capitalized terms (potential named entities)
    # Look for capitalized words that might be medical terms
    capitalized_terms = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', text)
    for term in capitalized_terms:
        term_lower = term.lower()
        # Only add if it's not already found and seems relevant
        if len(term) > 3 and term_lower not in found_entities:
            # Check if it appears multiple times (likely important)
            if text_lower.count(term_lower) >= 2:
                found_entities.add(term_lower)
    
    return list(found_entities)


def extract_entities_advanced(text: str, use_llm: bool = False) -> Dict[str, List[str]]:
    """
    Advanced entity extraction with categorization.
    
    Args:
        text: Input text
        use_llm: Whether to use LLM for extraction (future enhancement)
        
    Returns:
        Dictionary with entity categories
    """
    entities = extract_entities_from_text(text)
    
    categorized = {
        "symptoms": [],
        "treatments": [],
        "diagnosis": [],
        "conditions": [],
        "concepts": [],
        "other": []
    }
    
    for entity in entities:
        categorized_flag = False
        for category, known_entities in AUTISM_ENTITIES.items():
            if entity in known_entities:
                categorized[category].append(entity)
                categorized_flag = True
                break
        
        if not categorized_flag:
            categorized["other"].append(entity)
    
    return categorized









