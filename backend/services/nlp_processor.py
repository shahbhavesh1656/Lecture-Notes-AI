# PLACEHOLDER - Copy code from artifacts
"""
NLP Processing Service
Handles text cleaning, summarization, keyword extraction, and analysis
"""

import re
import logging
from typing import List, Dict
import spacy
from transformers import pipeline
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import sent_tokenize, word_tokenize
import yake

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

logger = logging.getLogger(__name__)


class NLPProcessor:
    """
    Handles all NLP-related processing tasks
    """
    
    def __init__(self):
        """Initialize NLP models and tools"""
        logger.info("Initializing NLP Processor...")
        
        # Load spaCy model for NER and linguistic analysis
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            logger.warning("Downloading spaCy model...")
            import os
            os.system("python -m spacy download en_core_web_sm")
            self.nlp = spacy.load("en_core_web_sm")
        
        # Initialize summarization pipeline (using BART)
        logger.info("Loading summarization model...")
        self.summarizer = pipeline(
            "summarization",
            model="facebook/bart-large-cnn",
            device=-1  # Use CPU (-1) or 0 for GPU
        )
        
        # Initialize YAKE keyword extractor
        self.keyword_extractor = yake.KeywordExtractor(
            lan="en",
            n=3,  # Max n-gram size
            dedupLim=0.9,
            top=20,
            features=None
        )
        
        # Stop words for filtering
        self.stop_words = set(stopwords.words('english'))
        
        logger.info("NLP Processor initialized successfully")
    
    def clean_transcript(self, text: str) -> str:
        """
        Clean and format transcript
        
        Removes:
        - Filler words (uh, um, like)
        - Extra whitespace
        - Repeated punctuation
        
        Args:
            text: Raw transcript text
            
        Returns:
            Cleaned transcript
        """
        logger.info("Cleaning transcript...")
        
        # Remove common filler words
        fillers = [
            r'\buh+\b', r'\bum+\b', r'\ber+\b', r'\bah+\b',
            r'\byou know\b', r'\bI mean\b', r'\bbasically\b',
            r'\bactually\b', r'\bliterally\b', r'\blike\b(?=\s)'
        ]
        
        for filler in fillers:
            text = re.sub(filler, '', text, flags=re.IGNORECASE)
        
        # Fix spacing
        text = re.sub(r'\s+', ' ', text)
        
        # Fix punctuation
        text = re.sub(r'\.+', '.', text)
        text = re.sub(r'\?+', '?', text)
        text = re.sub(r'!+', '!', text)
        
        # Capitalize first letter of sentences
        sentences = sent_tokenize(text)
        sentences = [s.strip().capitalize() for s in sentences if s.strip()]
        
        cleaned = ' '.join(sentences)
        
        logger.info("Transcript cleaned successfully")
        return cleaned
    
    def generate_summary(self, text: str) -> str:
        """
        Generate AI-powered summary using BART
        
        Args:
            text: Input text to summarize
            
        Returns:
            Summary text
        """
        logger.info("Generating summary...")
        
        try:
            # Split long text into chunks (BART has token limit)
            max_chunk_length = 1024
            words = text.split()
            chunks = []
            
            for i in range(0, len(words), max_chunk_length):
                chunk = ' '.join(words[i:i + max_chunk_length])
                chunks.append(chunk)
            
            # Summarize each chunk
            summaries = []
            for chunk in chunks:
                if len(chunk.split()) > 50:  # Only summarize substantial chunks
                    summary = self.summarizer(
                        chunk,
                        max_length=150,
                        min_length=40,
                        do_sample=False
                    )
                    summaries.append(summary[0]['summary_text'])
            
            # Combine summaries
            final_summary = ' '.join(summaries)
            
            logger.info("Summary generated successfully")
            return final_summary
            
        except Exception as e:
            logger.error(f"Error generating summary: {str(e)}")
            # Fallback: return first few sentences
            sentences = sent_tokenize(text)
            return ' '.join(sentences[:5])
    
    def extract_keywords(self, text: str, top_n: int = 15) -> List[str]:
        """
        Extract key topics and keywords using YAKE
        
        Args:
            text: Input text
            top_n: Number of keywords to extract
            
        Returns:
            List of keywords
        """
        logger.info("Extracting keywords...")
        
        try:
            # Extract keywords using YAKE
            keywords = self.keyword_extractor.extract_keywords(text)
            
            # Get just the keyword strings (not scores)
            keyword_list = [kw[0] for kw in keywords[:top_n]]
            
            # Also extract named entities
            doc = self.nlp(text)
            entities = list(set([
                ent.text for ent in doc.ents 
                if ent.label_ in ['PERSON', 'ORG', 'GPE', 'EVENT', 'PRODUCT', 'LAW']
            ]))
            
            # Combine and deduplicate
            all_keywords = list(set(keyword_list + entities))[:top_n]
            
            logger.info(f"Extracted {len(all_keywords)} keywords")
            return all_keywords
            
        except Exception as e:
            logger.error(f"Error extracting keywords: {str(e)}")
            return []
    
    def structure_notes(self, text: str, keywords: List[str]) -> str:
        """
        Structure text into organized notes with headings
        
        Args:
            text: Input text
            keywords: List of key topics
            
        Returns:
            Structured notes in markdown format
        """
        logger.info("Structuring notes...")
        
        sentences = sent_tokenize(text)
        
        # Group sentences by topic
        notes = "# 📚 Lecture Notes\n\n"
        
        # Main content section
        notes += "## 📝 Main Content\n\n"
        
        # Split into logical paragraphs (every 3-4 sentences)
        for i in range(0, len(sentences), 3):
            paragraph = ' '.join(sentences[i:i+3])
            notes += f"{paragraph}\n\n"
        
        # Key topics section
        if keywords:
            notes += "## 🔑 Key Topics Covered\n\n"
            for keyword in keywords[:10]:
                notes += f"- **{keyword.title()}**\n"
            notes += "\n"
        
        return notes
    
    def analyze_difficulty(self, text: str) -> Dict[str, any]:
        """
        Analyze text difficulty level
        
        Based on:
        - Sentence complexity
        - Vocabulary sophistication
        - Technical term density
        
        Args:
            text: Input text
            
        Returns:
            Dictionary with difficulty analysis
        """
        logger.info("Analyzing difficulty level...")
        
        doc = self.nlp(text)
        sentences = list(doc.sents)
        
        # Calculate metrics
        avg_sentence_length = sum(len(sent) for sent in sentences) / len(sentences) if sentences else 0
        
        # Count technical/rare words
        words = [token.text.lower() for token in doc if token.is_alpha]
        technical_words = [
            w for w in words 
            if w not in self.stop_words and len(w) > 8
        ]
        
        technical_density = len(technical_words) / len(words) if words else 0
        
        # Determine difficulty level
        if avg_sentence_length > 20 or technical_density > 0.15:
            level = "Hard"
            color = "red"
        elif avg_sentence_length > 15 or technical_density > 0.10:
            level = "Medium"
            color = "orange"
        else:
            level = "Easy"
            color = "green"
        
        analysis = {
            "level": level,
            "color": color,
            "avg_sentence_length": round(avg_sentence_length, 1),
            "technical_density": round(technical_density * 100, 1),
            "total_words": len(words),
            "unique_words": len(set(words)),
            "technical_terms": technical_words[:10]
        }
        
        logger.info(f"Difficulty level: {level}")
        return analysis