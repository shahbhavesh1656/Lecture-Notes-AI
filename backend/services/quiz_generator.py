"""
Quiz Generation Service
Generates MCQ and short answer questions from lecture content
"""

import logging
import random
from typing import List, Dict
from nltk.tokenize import sent_tokenize

logger = logging.getLogger(__name__)

try:
    import spacy
    NLP_AVAILABLE = True
except:
    NLP_AVAILABLE = False


class QuizGenerator:
    """
    Generates quiz questions from lecture transcripts
    """

    def __init__(self):
        logger.info("Initializing Quiz Generator...")

        self.nlp = None
        if NLP_AVAILABLE:
            try:
                self.nlp = spacy.load("en_core_web_sm")
                logger.info("spaCy model loaded for quiz generation")
            except:
                logger.warning("spaCy model missing — continuing without NLP features")

        logger.info("Quiz Generator ready")

    def generate_quiz(self, text: str, keywords: List[str]) -> Dict[str, List]:
        """
        Generate complete quiz with MCQ and short answer questions
        """
        logger.info("Generating quiz questions...")

        if not text:
            return {"mcq": [], "short_answer": []}

        mcq_questions = self._generate_mcq(text, keywords)
        short_answer = self._generate_short_answer(text)

        quiz = {
            "mcq": mcq_questions,
            "short_answer": short_answer
        }

        logger.info(f"Generated {len(mcq_questions)} MCQs and {len(short_answer)} short answer questions")
        return quiz

    def _generate_mcq(self, text: str, keywords: List[str]) -> List[Dict]:

        sentences = sent_tokenize(text)
        mcq_questions = []

        # ---------- NLP Entity-Based MCQs ----------
        if self.nlp:
            doc = self.nlp(text)

            important_sentences = []
            for sent in doc.sents:
                has_entity = any(ent.label_ in ['PERSON', 'ORG', 'DATE', 'GPE', 'CARDINAL'] for ent in sent.ents)
                has_keyword = any(kw.lower() in sent.text.lower() for kw in keywords[:5])

                if (has_entity or has_keyword) and len(sent.text.split()) > 8:
                    important_sentences.append(sent)

            for sent in important_sentences[:5]:
                entities = [ent for ent in sent.ents if ent.label_ in
                            ['PERSON', 'ORG', 'DATE', 'GPE', 'CARDINAL', 'PRODUCT']]

                if not entities:
                    continue

                answer_entity = entities[0]
                question_text = sent.text.replace(answer_entity.text, "______")

                distractors = self._generate_distractors(answer_entity.text, answer_entity.label_)

                options = [answer_entity.text] + distractors
                random.shuffle(options)

                mcq_questions.append({
                    "question": f"Fill in the blank: {question_text}",
                    "options": options,
                    "answer": answer_entity.text
                })

        # ---------- Concept MCQs ----------
        for keyword in keywords[:3]:
            concept = self._generate_concept_mcq(text, keyword)
            if concept:
                mcq_questions.append(concept)

        return mcq_questions[:5]

    def _generate_distractors(self, answer: str, entity_type: str) -> List[str]:

        distractors_map = {
            'PERSON': ['John Smith', 'Jane Doe', 'Robert Johnson'],
            'ORG': ['Tech Corp', 'Global Industries', 'Innovation Labs'],
            'DATE': ['1995', '2010', '2015'],
            'GPE': ['New York', 'California', 'London'],
            'CARDINAL': ['50', '100', '250'],
            'PRODUCT': ['System X', 'Model Y', 'Version Z']
        }

        base = distractors_map.get(entity_type, ['Option A', 'Option B', 'Option C'])

        return [d for d in base if d.lower() != answer.lower()][:3]

    def _generate_concept_mcq(self, text: str, keyword: str) -> Dict:

        sentences = sent_tokenize(text)
        matches = [s for s in sentences if keyword.lower() in s.lower()]

        if not matches:
            return None

        context = matches[0]

        questions = [
            f"What best describes {keyword}?",
            f"In the lecture, {keyword} refers to:",
            f"What is {keyword}?"
        ]

        correct = context[:120] + "..." if len(context) > 120 else context

        distractors = [
            "A concept unrelated to the lecture",
            "A different topic not discussed",
            "An incorrect interpretation"
        ]

        options = [correct] + distractors
        random.shuffle(options)

        return {
            "question": random.choice(questions),
            "options": options,
            "answer": correct
        }

    def _generate_short_answer(self, text: str) -> List[Dict]:

        sentences = sent_tokenize(text)
        questions = []

        for s in sentences[:5]:
            questions.append({
                "question": f"Explain briefly: {s}",
                "answer": "Answers may vary"
            })

        return questions
