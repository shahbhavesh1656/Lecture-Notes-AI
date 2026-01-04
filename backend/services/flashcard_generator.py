# PLACEHOLDER - Copy code from artifacts
"""
Flashcard Generation Service
Generates study flashcards from lecture content
"""

import logging
from typing import List, Dict
import spacy
from nltk.tokenize import sent_tokenize
import re

logger = logging.getLogger(__name__)


class FlashcardGenerator:
    """
    Generates flashcards in Term → Definition format
    """
    
    def __init__(self):
        """Initialize flashcard generator"""
        logger.info("Initializing Flashcard Generator...")
        
        # Load spaCy for linguistic analysis
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except:
            pass
        
        # Definition patterns
        self.definition_patterns = [
            r'(.+?)\s+is\s+(.+?)\.',
            r'(.+?)\s+are\s+(.+?)\.',
            r'(.+?)\s+refers to\s+(.+?)\.',
            r'(.+?)\s+means\s+(.+?)\.',
            r'(.+?)\s+can be defined as\s+(.+?)\.',
        ]
        
        logger.info("Flashcard Generator initialized")
    
    def generate_flashcards(self, text: str, keywords: List[str]) -> List[Dict[str, str]]:
        """
        Generate flashcards from lecture content
        
        Strategy:
        1. Extract definition-like sentences
        2. Extract key concepts from keywords
        3. Create term-definition pairs
        4. Ensure minimum 10 flashcards
        
        Args:
            text: Lecture transcript
            keywords: Key topics
            
        Returns:
            List of flashcard dictionaries
        """
        logger.info("Generating flashcards...")
        
        flashcards = []
        
        # Method 1: Extract definition sentences
        definition_cards = self._extract_definitions(text)
        flashcards.extend(definition_cards)
        
        # Method 2: Create keyword-based cards
        keyword_cards = self._create_keyword_cards(text, keywords)
        flashcards.extend(keyword_cards)
        
        # Method 3: Extract entity-based cards
        entity_cards = self._create_entity_cards(text)
        flashcards.extend(entity_cards)
        
        # Remove duplicates and ensure quality
        flashcards = self._deduplicate_flashcards(flashcards)
        
        # Ensure we have at least 10 flashcards
        if len(flashcards) < 10:
            additional_cards = self._create_sentence_cards(text, 10 - len(flashcards))
            flashcards.extend(additional_cards)
        
        logger.info(f"Generated {len(flashcards)} flashcards")
        return flashcards[:15]  # Return max 15 flashcards
    
    def _extract_definitions(self, text: str) -> List[Dict[str, str]]:
        """
        Extract explicit definitions from text using patterns
        """
        flashcards = []
        sentences = sent_tokenize(text)
        
        for sentence in sentences:
            for pattern in self.definition_patterns:
                match = re.search(pattern, sentence, re.IGNORECASE)
                if match:
                    term = match.group(1).strip().title()
                    definition = match.group(2).strip()
                    
                    # Validate quality
                    if 3 < len(term.split()) < 8 and len(definition.split()) > 5:
                        flashcards.append({
                            "term": term,
                            "definition": definition,
                            "type": "definition"
                        })
                        break
        
        return flashcards
    
    def _create_keyword_cards(self, text: str, keywords: List[str]) -> List[Dict[str, str]]:
        """
        Create flashcards for each keyword using context
        """
        flashcards = []
        sentences = sent_tokenize(text)
        
        for keyword in keywords[:10]:
            # Find sentences containing this keyword
            relevant_sentences = [
                s for s in sentences 
                if keyword.lower() in s.lower() and len(s.split()) > 8
            ]
            
            if relevant_sentences:
                # Use first relevant sentence as definition
                context = relevant_sentences[0]
                
                # Clean up the definition
                definition = context.replace(keyword, "").strip()
                if definition:
                    flashcards.append({
                        "term": keyword.title(),
                        "definition": context,
                        "type": "keyword"
                    })
        
        return flashcards
    
    def _create_entity_cards(self, text: str) -> List[Dict[str, str]]:
        """
        Create flashcards for named entities
        """
        flashcards = []
        doc = self.nlp(text)
        
        # Extract important entities with context
        for ent in doc.ents:
            if ent.label_ in ['PERSON', 'ORG', 'EVENT', 'PRODUCT', 'LAW']:
                # Get sentence containing the entity
                sent = ent.sent.text
                
                # Create flashcard
                flashcards.append({
                    "term": ent.text,
                    "definition": sent,
                    "type": f"entity_{ent.label_}"
                })
        
        return flashcards
    
    def _create_sentence_cards(self, text: str, count: int) -> List[Dict[str, str]]:
        """
        Create flashcards from important sentences
        Fallback method to ensure minimum count
        """
        flashcards = []
        sentences = sent_tokenize(text)
        
        # Filter for substantial sentences
        important_sentences = [
            s for s in sentences 
            if len(s.split()) > 10 and len(s.split()) < 30
        ]
        
        for i, sentence in enumerate(important_sentences[:count]):
            # Create a Q&A style card
            words = sentence.split()
            
            # Create question by replacing key noun
            doc = self.nlp(sentence)
            nouns = [token.text for token in doc if token.pos_ == 'NOUN']
            
            if nouns:
                key_noun = nouns[0]
                question = f"What is mentioned about {key_noun}?"
                
                flashcards.append({
                    "term": question,
                    "definition": sentence,
                    "type": "qa"
                })
        
        return flashcards
    
    def _deduplicate_flashcards(self, flashcards: List[Dict]) -> List[Dict]:
        """
        Remove duplicate flashcards based on term similarity
        """
        seen_terms = set()
        unique_flashcards = []
        
        for card in flashcards:
            term_lower = card["term"].lower()
            
            # Check if we've seen a similar term
            if term_lower not in seen_terms:
                seen_terms.add(term_lower)
                unique_flashcards.append(card)
        
        return unique_flashcards